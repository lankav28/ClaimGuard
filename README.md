# ClaimGuard – Vehicle Insurance Claim Management System

## Project Description

ClaimGuard is a web-based vehicle insurance claim management system developed using Flask and Supabase PostgreSQL. It provides a role-based login system for customers and insurance officers. Customers can register and access their accounts, while insurance officers use a separate dashboard to manage claim-related activities.

The application aims to simplify the vehicle insurance claim process by providing secure authentication, role-based access control, and a centralized platform for future claim management features.

## Project Objectives

- To develop a web-based vehicle insurance claim management system.
- To provide secure login and registration for customers.
- To implement role-based authentication for customers and insurance officers.
- To protect application routes based on user roles.
- To store user information securely in a Supabase PostgreSQL database.
- To simplify the management and review of vehicle insurance claims.
- To provide a foundation for future features such as claim submission, evidence storage, AI analysis, and claim review.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| Supabase PostgreSQL | Database |
| SQLAlchemy | Database connection and ORM |
| HTML | Web page structure |
| CSS | Web page styling |
| Werkzeug | Password hashing and security |
| Git | Version control |
| GitHub | Source code hosting and collaboration |
| Jira | Project and task management |
| VS Code | Development environment |

## Team Member Contributions

| Team Member | Contribution |
|---|---|
| [MB Kaveramma] | [Full Stack Development] |
| [Jenat Joseph] | [Computer Vision] |
| [Parvanendu Praveen] | [CyberSecurity] |


## Included Features

- Flask application connected to Supabase PostgreSQL using environment variables.
- SQLAlchemy `users` table created automatically when the app starts.
- One shared login page for customers and insurance officers.
- Customer self-registration with password hashing.
- Automatic role-based redirection after login.
- Protected customer and officer routes.
- Officer accounts created from the local terminal (not through public registration).
- Logout and session handling.

## GitHub Repository

**Repository URL:**  
https://github.com/lankav28/ClaimGuard.git

The project source code is hosted on GitHub for version control, collaboration, and pull request reviews.

## Repository Branches

The following branches are used for project development:

| Branch Name | Purpose |
|---|---|
| `main` | Main project branch containing merged code |
| `feature/CLAIM-10-claim-review-notes` | Development of claim review notes and review history |
| `docs/CLAIM-10-readme-evidence` | README documentation and project evidence |

*Add or remove branch names according to the branches that actually exist in your GitHub repository.*

## 1. Configure `.env`

Open `.env` and replace `PASTE_YOUR_NEW_DATABASE_PASSWORD_HERE` with your NEW Supabase database password. Keep the host, port, database and username as supplied by Supabase. Do not upload `.env` to GitHub.

The password is passed safely through SQLAlchemy's URL builder, so leave special characters as they are; do not manually URL-encode it.

## 2. Install Packages

Open the project folder in VS Code and run:

```powershell
python -m pip install -r requirements.txt
```

## 3. Start the Website

Run:

```powershell
python app.py
```

Open the following URL in your browser:

http://127.0.0.1:5000

Test the database at:

http://127.0.0.1:5000/db-test

On startup, SQLAlchemy creates the `users` table if it does not already exist.

## 4. Create an Insurance Officer Account

Officer accounts must not be selectable during public registration. Create each officer account from the project terminal:

1. Stop the running Flask server with `Ctrl + C`.
2. Run:

```powershell
python app.py create-officer
```

3. Enter the officer's full name, email and password when prompted. Password input is hidden.
4. Start the application again:

```powershell
python app.py
```

## 5. Test Both Roles

- Register a customer using **Create account**.
- Log in using the same `/login` page. The customer is redirected to `/customer/dashboard`.
- Create an officer using the terminal command above.
- Log in using the same `/login` page with the officer credentials. The officer is redirected to `/officer/dashboard`.
- Try opening the other role's dashboard directly. Access should be denied and redirected.

## Security Notes

- Passwords are stored as Werkzeug password hashes, never as plain text.
- Public registration always creates a `customer`; it cannot grant officer privileges.
- Officer accounts are provisioned locally by the project administrator.
- `.env` is excluded from Git by `.gitignore`. Do not share it or commit it.
- Change `FLASK_SECRET_KEY` to a long random secret.
- Keep `FLASK_DEBUG=true` only for local development; turn it off before deployment.

## Current Scope

Authentication and role-based route protection are implemented. Claim submission, evidence storage, AI analysis, and officer claim decisions remain demo placeholders and will be connected in later development.

## Version Control and Collaboration

Git and GitHub are used to maintain the project source code and track changes.

The team uses feature branches to develop individual features. Pull Requests are created to review changes before merging them into the `main` branch.

Jira is used to track development tasks and connect project activities with GitHub using issue IDs such as `CLAIM-10`.

## Future Enhancements

- Customer vehicle insurance claim submission.
- Uploading and storing claim evidence.
- AI-based claim analysis.
- Insurance officer claim review and decision management.
- Claim status tracking for customers.
