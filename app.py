
import os
import sys
import re
import secrets
from datetime import datetime, date
from functools import wraps

from dotenv import load_dotenv
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session
)
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import URL, text, or_
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv(
    "FLASK_SECRET_KEY",
    "change-this-development-secret"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024

# SUPABASE DATABASE CONNECTION
_db_host = os.getenv("SUPABASE_DB_HOST")
_db_user = os.getenv("SUPABASE_DB_USER")
_db_password = os.getenv("SUPABASE_DB_PASSWORD")
_db_name = os.getenv("SUPABASE_DB_NAME", "postgres")
_db_port = int(os.getenv("SUPABASE_DB_PORT", "5432"))

if (
    _db_host and _db_user and _db_password
    and "PASTE_" not in _db_password
    and "YOUR_" not in _db_password
):
    app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
        drivername="postgresql+psycopg",
        username=_db_user,
        password=_db_password,
        host=_db_host,
        port=_db_port,
        database=_db_name
    )
    DATABASE_PROVIDER = "Supabase PostgreSQL"
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///claimguard_dev.db"
    DATABASE_PROVIDER = "local SQLite (Supabase credentials not configured)"

db = SQLAlchemy(app)

# UPLOAD CONFIGURATION
UPLOAD_FOLDER = os.path.join(
    app.root_path, "static", "uploads", "claims"
)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "pdf"}
IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_FILES = 5


# =========================================================
# DATABASE MODELS
# =========================================================

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="customer")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        nullable=False
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Claim(db.Model):
    __tablename__ = "claims"

    id = db.Column(db.Integer, primary_key=True)

    claim_reference = db.Column(
        db.String(30), unique=True, nullable=False, index=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    vehicle = db.Column(db.String(120), nullable=False)
    registration = db.Column(db.String(20), nullable=False)
    policy_number = db.Column(db.String(100), nullable=False)

    accident_date = db.Column(db.Date, nullable=False)
    location = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)

    status = db.Column(
        db.String(30), nullable=False, default="Pending"
    )

    submitted_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        nullable=False
    )

    customer = db.relationship("User", backref="claims")

    evidence = db.relationship(
        "Evidence",
        backref="claim",
        cascade="all, delete-orphan"
    )


class Evidence(db.Model):
    __tablename__ = "evidence"

    id = db.Column(db.Integer, primary_key=True)

    claim_id = db.Column(
        db.Integer,
        db.ForeignKey("claims.id"),
        nullable=False
    )

    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_type = db.Column(db.String(30), nullable=False)

    uploaded_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        nullable=False
    )


class ClaimReview(db.Model):
    """A dated review note recorded by an insurance officer for a claim."""

    __tablename__ = "claim_reviews"

    id = db.Column(db.Integer, primary_key=True)
    claim_id = db.Column(
        db.Integer,
        db.ForeignKey("claims.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    officer_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    review_note = db.Column(db.Text, nullable=False)
    reviewed_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        nullable=False
    )

    claim = db.relationship(
        "Claim",
        backref=db.backref("review_notes", lazy=True)
    )
    officer = db.relationship("User")


with app.app_context():
    db.create_all()


# =========================================================
# AUTHENTICATION AND ROLE PROTECTION
# =========================================================

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):

        if not session.get("user_id"):
            flash("Please log in to access your workspace.", "info")
            return redirect(url_for("login", next=request.path))

        user = db.session.get(User, session["user_id"])

        if not user or not user.is_active:
            session.clear()
            flash(
                "Your session is no longer valid. Please log in again.",
                "warning"
            )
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
                flash(
                    "You don't have permission to access that page.",
                    "danger"
                )
                return redirect(url_for("dashboard_redirect"))

            return view(*args, **kwargs)

        return wrapped

    return decorator


@app.context_processor
def inject_user():

    user = (
        db.session.get(User, session.get("user_id"))
        if session.get("user_id") else None
    )

    officer_claim_count = (
        Claim.query.count()
        if user and user.role == "officer"
        else 0
    )

    return {
        "logged_in_user": user,
        "officer_claim_count": officer_claim_count
    }


# =========================================================
# VALIDATION HELPERS
# =========================================================

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def generate_claim_reference():

    while True:
        reference = (
            "CG-"
            + datetime.now().strftime("%Y%m%d")
            + "-"
            + secrets.token_hex(3).upper()
        )

        if not Claim.query.filter_by(
            claim_reference=reference
        ).first():
            return reference


# =========================================================
# PUBLIC ROUTES
# =========================================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/db-test")
def db_test():

    try:
        db.session.execute(text("SELECT 1"))

        return (
            "Database connection successful! Connected to: "
            + DATABASE_PROVIDER
        )

    except Exception:
        db.session.rollback()
        app.logger.exception("Database connection test failed")

        return (
            "Database connection failed. Check your .env settings.",
            500
        )


# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if session.get("user_id"):
        return redirect(url_for("dashboard_redirect"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if (
            not user
            or not user.is_active
            or not user.check_password(password)
        ):
            flash(
                "Invalid email or password. Please try again.",
                "danger"
            )
            return render_template("auth/login.html"), 401

        session.clear()
        session["user_id"] = user.id
        session["user_role"] = user.role

        flash(
            f"Welcome back, {user.full_name.split()[0]}!",
            "success"
        )

        return redirect(url_for("dashboard_redirect"))

    return render_template("auth/login.html")


# =========================================================
# CUSTOMER REGISTRATION
# =========================================================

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

        elif len(full_name) > 120:
            flash("Name must be 120 characters or fewer.", "danger")

        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")

        elif password != confirm_password:
            flash("Passwords do not match.", "danger")

        elif User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "warning")

        else:

            user = User(
                full_name=full_name,
                email=email,
                role="customer"
            )

            user.set_password(password)
            db.session.add(user)

            try:
                db.session.commit()

                flash(
                    "Your customer account has been created. You can now log in.",
                    "success"
                )

                return redirect(url_for("login"))

            except IntegrityError:
                db.session.rollback()
                flash("That email is already registered.", "warning")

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


# =========================================================
# CUSTOMER DASHBOARD
# =========================================================

@app.route("/customer/dashboard")
@role_required("customer")
def customer_dashboard():

    user_id = session["user_id"]

    claims = (
        Claim.query
        .filter_by(user_id=user_id)
        .order_by(Claim.submitted_at.desc())
        .limit(5)
        .all()
    )

    total_claims = Claim.query.filter_by(
        user_id=user_id
    ).count()

    pending_claims = Claim.query.filter(
        Claim.user_id == user_id,
        Claim.status.in_([
            "Pending",
            "Under Review",
            "In Progress"
        ])
    ).count()

    approved_claims = Claim.query.filter_by(
        user_id=user_id,
        status="Approved"
    ).count()

    attention_claims = Claim.query.filter_by(
        user_id=user_id,
        status="Action Required"
    ).count()

    return render_template(
        "customer/dashboard.html",
        claims=claims,
        total_claims=total_claims,
        pending_claims=pending_claims,
        approved_claims=approved_claims,
        attention_claims=attention_claims
    )


# =========================================================
# CUSTOMER CLAIM SUBMISSION
# =========================================================

@app.route("/customer/submit-claim", methods=["GET", "POST"])
@role_required("customer")
def submit_claim():

    if request.method == "POST":

        vehicle = request.form.get("vehicle", "").strip()
        registration = request.form.get(
            "registration", ""
        ).strip().upper()

        policy = request.form.get("policy", "").strip()

        accident_date_text = request.form.get(
            "accident_date", ""
        ).strip()

        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()

        uploaded_files = [
            file for file in request.files.getlist("evidence")
            if file and file.filename
        ]

        if not all([
            vehicle,
            registration,
            policy,
            accident_date_text,
            location,
            description
        ]):
            flash("Please complete all required fields.", "danger")
            return redirect(url_for("submit_claim"))

        if len(vehicle) > 120 or len(registration) > 20:
            flash("Vehicle details exceed the allowed length.", "danger")
            return redirect(url_for("submit_claim"))

        if len(policy) > 100 or len(location) > 255:
            flash("Policy number or location is too long.", "danger")
            return redirect(url_for("submit_claim"))

        if len(description) < 20:
            flash(
                "Please provide an incident description of at least 20 characters.",
                "danger"
            )
            return redirect(url_for("submit_claim"))

        if len(description) > 5000:
            flash(
                "Incident description cannot exceed 5000 characters.",
                "danger"
            )
            return redirect(url_for("submit_claim"))

        registration_compact = re.sub(
            r"[\s-]", "", registration
        )

        registration_pattern = (
            r"^[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{1,4}$"
        )

        if not re.fullmatch(
            registration_pattern,
            registration_compact
        ):
            flash(
                "Enter a valid vehicle registration number, e.g. KA01AB1234.",
                "danger"
            )
            return redirect(url_for("submit_claim"))

        try:
            accident_date = datetime.strptime(
                accident_date_text,
                "%Y-%m-%d"
            ).date()

        except ValueError:
            flash("Please enter a valid accident date.", "danger")
            return redirect(url_for("submit_claim"))

        if accident_date > date.today():
            flash("Accident date cannot be in the future.", "danger")
            return redirect(url_for("submit_claim"))

        if not uploaded_files:
            flash(
                "Please upload at least one vehicle damage photograph.",
                "danger"
            )
            return redirect(url_for("submit_claim"))

        if len(uploaded_files) > MAX_FILES:
            flash(
                f"You can upload a maximum of {MAX_FILES} files.",
                "danger"
            )
            return redirect(url_for("submit_claim"))

        image_count = 0

        for file in uploaded_files:

            if not allowed_file(file.filename):
                flash(
                    "Only JPG, JPEG, PNG, WEBP and PDF files are allowed.",
                    "danger"
                )
                return redirect(url_for("submit_claim"))

            file.stream.seek(0, os.SEEK_END)
            file_size = file.stream.tell()
            file.stream.seek(0)

            if file_size == 0:
                flash("Empty files cannot be uploaded.", "danger")
                return redirect(url_for("submit_claim"))

            if file_size > MAX_FILE_SIZE:
                flash(
                    "Each uploaded file must be 10 MB or smaller.",
                    "danger"
                )
                return redirect(url_for("submit_claim"))

            extension = file.filename.rsplit(".", 1)[1].lower()

            if extension in IMAGE_EXTENSIONS:
                image_count += 1

        if image_count == 0:
            flash(
                "At least one damage photograph is required.",
                "danger"
            )
            return redirect(url_for("submit_claim"))

        claim = Claim(
            claim_reference=generate_claim_reference(),
            user_id=session["user_id"],
            vehicle=vehicle,
            registration=registration_compact,
            policy_number=policy,
            accident_date=accident_date,
            location=location,
            description=description,
            status="Pending"
        )

        saved_paths = []

        try:
            db.session.add(claim)
            db.session.flush()

            for file in uploaded_files:

                original_name = secure_filename(file.filename)
                extension = original_name.rsplit(".", 1)[1].lower()

                stored_name = (
                    secrets.token_hex(16) + "." + extension
                )

                absolute_path = os.path.join(
                    UPLOAD_FOLDER,
                    stored_name
                )

                file.save(absolute_path)
                saved_paths.append(absolute_path)

                evidence = Evidence(
                    claim_id=claim.id,
                    original_filename=original_name,
                    stored_filename=stored_name,
                    file_path=f"uploads/claims/{stored_name}",
                    file_type=extension
                )

                db.session.add(evidence)

            db.session.commit()

            flash(
                f"Claim {claim.claim_reference} submitted successfully!",
                "success"
            )

            return redirect(url_for("customer_claims"))

        except Exception:

            db.session.rollback()

            for path in saved_paths:
                if os.path.exists(path):
                    os.remove(path)

            app.logger.exception("Claim submission failed")

            flash(
                "Your claim could not be submitted. Please try again.",
                "danger"
            )

            return redirect(url_for("submit_claim"))

    return render_template("customer/submit_claim.html")


# =========================================================
# CUSTOMER CLAIM HISTORY
# =========================================================

@app.route("/customer/claims")
@role_required("customer")
def customer_claims():

    claims = (
        Claim.query
        .filter_by(user_id=session["user_id"])
        .order_by(Claim.submitted_at.desc())
        .all()
    )

    return render_template(
        "customer/claims.html",
        claims=claims
    )


# =========================================================
# ADMIN / OFFICER DASHBOARD
# =========================================================

@app.route("/officer/dashboard")
@role_required("officer")
def officer_dashboard():

    total_claims = Claim.query.count()

    pending_claims = Claim.query.filter_by(
        status="Pending"
    ).count()

    in_review_claims = Claim.query.filter_by(
        status="Under Review"
    ).count()

    approved_claims = Claim.query.filter_by(
        status="Approved"
    ).count()

    action_required_claims = Claim.query.filter_by(
        status="Action Required"
    ).count()

    recent_claims = (
        Claim.query
        .order_by(Claim.submitted_at.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "officer/dashboard.html",
        total_claims=total_claims,
        pending_claims=pending_claims,
        in_review_claims=in_review_claims,
        approved_claims=approved_claims,
        action_required_claims=action_required_claims,
        recent_claims=recent_claims,
        officer_claim_count=total_claims
    )


# =========================================================
# ADMIN ALL CLAIMS
# =========================================================

@app.route("/officer/claims")
@role_required("officer")
def officer_claims():

    search = request.args.get("q", "").strip()

    query = Claim.query

    if search:

        pattern = f"%{search}%"

        query = query.join(
            User,
            Claim.user_id == User.id
        ).filter(
            or_(
                Claim.claim_reference.ilike(pattern),
                Claim.vehicle.ilike(pattern),
                Claim.registration.ilike(pattern),
                User.full_name.ilike(pattern),
                User.email.ilike(pattern)
            )
        )

    claims = (
        query
        .order_by(Claim.submitted_at.desc())
        .all()
    )

    return render_template(
        "officer/claims.html",
        claims=claims,
        search=search,
        officer_claim_count=Claim.query.count()
    )


# =========================================================
# ADMIN CLAIM DETAILS AND STATUS UPDATE
# =========================================================

@app.route(
    "/officer/claims/<claim_id>",
    methods=["GET", "POST"]
)
@role_required("officer")
def officer_claim_detail(claim_id):

    claim = Claim.query.filter_by(
        claim_reference=claim_id
    ).first_or_404()

    allowed_statuses = {
        "Pending",
        "Under Review",
        "Approved",
        "Rejected",
        "Action Required"
    }

    if request.method == "POST":

        new_status = request.form.get("status", "").strip()
        review_note = request.form.get("review_note", "").strip()

        if new_status not in allowed_statuses:
            flash("Please select a valid claim status.", "danger")

        elif not review_note:
            flash("Please enter a review note before saving.", "danger")

        elif len(review_note) > 2000:
            flash("Review notes cannot exceed 2000 characters.", "danger")

        else:
            try:
                review = ClaimReview(
                    claim_id=claim.id,
                    officer_id=session["user_id"],
                    review_note=review_note
                )

                claim.status = new_status
                db.session.add(review)
                db.session.commit()

                flash(
                    f"Review saved and status for {claim.claim_reference} "
                    f"updated to {new_status}.",
                    "success"
                )

            except Exception:
                db.session.rollback()
                app.logger.exception("Could not save claim review")
                flash(
                    "The claim review could not be saved. Please try again.",
                    "danger"
                )

        return redirect(
            url_for(
                "officer_claim_detail",
                claim_id=claim.claim_reference
            )
        )

    review_notes = (
        ClaimReview.query
        .filter_by(claim_id=claim.id)
        .order_by(ClaimReview.reviewed_at.desc(), ClaimReview.id.desc())
        .all()
    )

    return render_template(
        "officer/claim_detail.html",
        claim=claim,
        review_notes=review_notes,
        officer_claim_count=Claim.query.count()
    )

# =========================================================
# ERROR HANDLERS
# =========================================================

@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


@app.errorhandler(413)
def file_too_large(_error):

    flash(
        "The total upload size cannot exceed 30 MB.",
        "danger"
    )

    return redirect(url_for("submit_claim"))


# =========================================================
# CREATE OFFICER ACCOUNT FROM TERMINAL
# =========================================================

def create_officer_from_terminal():

    with app.app_context():

        db.create_all()

        print("\nCreate ClaimGuard insurance officer account")

        full_name = input("Officer full name: ").strip()
        email = input("Officer email: ").strip().lower()

        import getpass

        password = getpass.getpass(
            "Officer password (minimum 8 characters): "
        )

        confirm = getpass.getpass(
            "Confirm password: "
        )

        if (
            not full_name
            or not email
            or len(password) < 8
            or password != confirm
        ):
            print(
                "Account not created. Check the name, email and password requirements."
            )
            return

        if User.query.filter_by(email=email).first():
            print("An account with that email already exists.")
            return

        officer = User(
            full_name=full_name,
            email=email,
            role="officer"
        )

        officer.set_password(password)
        db.session.add(officer)

        try:
            db.session.commit()
            print(f"Officer account created for {email}.")

        except IntegrityError:
            db.session.rollback()
            print("Could not create officer account.")


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    if len(sys.argv) > 1 and sys.argv[1] == "create-officer":

        create_officer_from_terminal()

    else:

        app.run(
            debug=os.getenv(
                "FLASK_DEBUG", "true"
            ).lower() == "true"
        )
