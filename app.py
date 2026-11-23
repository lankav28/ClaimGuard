import os
import sys
from functools import wraps

from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import URL, text
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "change-this-development-secret-before-sharing")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Read Supabase credentials from .env. URL.create safely handles special characters
# in the password, so do not manually URL-encode the password in .env.
_db_host = os.getenv("SUPABASE_DB_HOST")
_db_user = os.getenv("SUPABASE_DB_USER")
_db_password = os.getenv("SUPABASE_DB_PASSWORD")
_db_name = os.getenv("SUPABASE_DB_NAME", "postgres")
_db_port = int(os.getenv("SUPABASE_DB_PORT", "5432"))

if _db_host and _db_user and _db_password and "PASTE_" not in _db_password and "YOUR_" not in _db_password:
    app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
        drivername="postgresql+psycopg", username=_db_user, password=_db_password,
        host=_db_host, port=_db_port, database=_db_name,
    )
    DATABASE_PROVIDER = "Supabase PostgreSQL"
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///claimguard_dev.db"
    DATABASE_PROVIDER = "local SQLite (Supabase credentials not configured)"

db = SQLAlchemy(app)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="customer")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), server_default=db.func.now(), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


with app.app_context():
    db.create_all()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to access your workspace.", "info")
            return redirect(url_for("login", next=request.path))
        user = db.session.get(User, session["user_id"])
        if not user or not user.is_active:
            session.clear()
            flash("Your session is no longer valid. Please log in again.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def role_required(required_role):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            user = db.session.get(User, session["user_id"])
            if user.role != required_role:
                flash("You don't have permission to access that page.", "danger")
                return redirect(url_for("dashboard_redirect"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


@app.context_processor
def inject_user():
    user = db.session.get(User, session.get("user_id")) if session.get("user_id") else None
    return {"logged_in_user": user}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/db-test")
def db_test():
    try:
        db.session.execute(text("SELECT 1"))
        return f"Database connection successful! Connected to: {DATABASE_PROVIDER}"
    except Exception:
        db.session.rollback()
        app.logger.exception("Database connection test failed")
        return "Database connection failed. Check your .env settings and terminal logs.", 500


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard_redirect"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if not user or not user.is_active or not user.check_password(password):
            flash("Invalid email or password. Please try again.", "danger")
            return render_template("auth/login.html"), 401
        session.clear()
        session["user_id"] = user.id
        session["user_role"] = user.role
        flash(f"Welcome back, {user.full_name.split()[0]}!", "success")
        return redirect(url_for("dashboard_redirect"))
    return render_template("auth/login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("dashboard_redirect"))
    if request.method == "POST":
        full_name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not full_name or not email or not password:
            flash("Please complete all required fields.", "danger")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
        elif password != confirm_password:
            flash("Passwords do not match.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("An account with this email already exists. Please log in.", "warning")
        else:
            user = User(full_name=full_name, email=email, role="customer")
            user.set_password(password)
            db.session.add(user)
            try:
                db.session.commit()
                flash("Your customer account has been created. You can now log in.", "success")
                return redirect(url_for("login"))
            except IntegrityError:
                db.session.rollback()
                flash("That email is already registered. Please log in.", "warning")
    return render_template("auth/register.html")


@app.route("/dashboard")
@login_required
def dashboard_redirect():
    user = db.session.get(User, session["user_id"])
    if user.role == "officer":
        return redirect(url_for("officer_dashboard"))
    return redirect(url_for("customer_dashboard"))


@app.post("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/customer/dashboard")
@role_required("customer")
def customer_dashboard():
    return render_template("customer/dashboard.html")


@app.route("/customer/submit-claim", methods=["GET", "POST"])
@role_required("customer")
def submit_claim():
    if request.method == "POST":
        flash("Claim submission is still in demo mode. Claim database storage will be added next.", "info")
        return redirect(url_for("customer_claims"))
    return render_template("customer/submit_claim.html")


@app.route("/customer/claims")
@role_required("customer")
def customer_claims():
    return render_template("customer/claims.html")


@app.route("/officer/dashboard")
@role_required("officer")
def officer_dashboard():
    return render_template("officer/dashboard.html")


@app.route("/officer/claims")
@role_required("officer")
def officer_claims():
    return render_template("officer/claims.html")


@app.route("/officer/claims/<claim_id>")
@role_required("officer")
def officer_claim_detail(claim_id):
    return render_template("officer/claim_detail.html", claim_id=claim_id)


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


def create_officer_from_terminal():
    """Create an officer account securely from the local terminal."""
    with app.app_context():
        db.create_all()
        print("\nCreate ClaimGuard insurance officer account")
        full_name = input("Officer full name: ").strip()
        email = input("Officer email: ").strip().lower()
        import getpass
        password = getpass.getpass("Officer password (minimum 8 characters): ")
        confirm = getpass.getpass("Confirm password: ")
        if not full_name or not email or len(password) < 8 or password != confirm:
            print("Account not created. Check the name, email and password requirements.")
            return
        if User.query.filter_by(email=email).first():
            print("An account with that email already exists.")
            return
        officer = User(full_name=full_name, email=email, role="officer")
        officer.set_password(password)
        db.session.add(officer)
        try:
            db.session.commit()
            print(f"Officer account created for {email}. Use the same login page to sign in.")
        except IntegrityError:
            db.session.rollback()
            print("Could not create account: that email may already be registered.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "create-officer":
        create_officer_from_terminal()
    else:
        app.run(debug=os.getenv("FLASK_DEBUG", "true").lower() == "true")
