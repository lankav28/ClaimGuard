# ClaimGuard – Supabase + Role-Based Login

## Included
- Flask application connected to Supabase PostgreSQL using environment variables.
- SQLAlchemy `users` table created automatically when the app starts.
- One shared login page for customers and insurance officers.
- Customer self-registration with password hashing.
- Automatic role-based redirection after login.
- Protected customer and officer routes.
- Officer accounts created from the local terminal (not through public registration).
- Logout and session handling.

## 1. Configure `.env`
Open `.env` and replace `PASTE_YOUR_NEW_DATABASE_PASSWORD_HERE` with your NEW Supabase database password. Keep the host, port, database and username as supplied by Supabase. Do not upload `.env` to GitHub.

The password is passed safely through SQLAlchemy's URL builder, so leave special characters as they are; do not manually URL-encode it.

## 2. Install packages
```powershell
python -m pip install -r requirements.txt
```

## 3. Start the website
```powershell
python app.py
```
Open http://127.0.0.1:5000

Test the database at http://127.0.0.1:5000/db-test. On startup, SQLAlchemy creates the `users` table if it does not already exist.

## 4. Create an insurance officer account
Officer accounts must not be selectable during public registration. Create each officer account from the project terminal:

1. Stop the running Flask server with `Ctrl + C`.
2. Run:
```powershell
python app.py create-officer
```
3. Enter the officer's full name, email and password when prompted. Password input is hidden.
4. Start the app again with `python app.py`.

## 5. Test both roles
- Register a customer using **Create account**.
- Log in using the same `/login` page. The customer is redirected to `/customer/dashboard`.
- Create an officer using the terminal command above.
- Log in using the same `/login` page with the officer credentials. The officer is redirected to `/officer/dashboard`.
- Try opening the other role's dashboard directly. Access should be denied and redirected.

## Security notes
- Passwords are stored as Werkzeug password hashes, never as plain text.
- Public registration always creates a `customer`; it cannot grant officer privileges.
- Officer accounts are provisioned locally by the project administrator.
- `.env` is excluded from Git by `.gitignore`. Do not share it or commit it.
- Change `FLASK_SECRET_KEY` to a long random secret. Keep `FLASK_DEBUG=true` only for local development; turn it off before deployment.

## Current scope
Authentication and role-based route protection are implemented. Claim submission, evidence storage, AI analysis, and officer claim decisions remain demo placeholders and will be connected in later development.
