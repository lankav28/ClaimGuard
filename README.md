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
| Pillow | Image processing and metadata extraction |
| hashlib | SHA-256 cryptographic hashing |
| JSON | Structured evidence report generation |
| unittest | Unit testing |
| Git | Version control |
| GitHub | Source code hosting and collaboration |
| Jira | Project and task management |
| VS Code | Development environment |

## Team Member Contributions

| Team Member | Contribution |
|---|---|
| MB Kaveramma | Full Stack Development |
| Jenat Joseph | Computer Vision |
| Parvanendu Praveen | Cybersecurity – Image metadata analysis, SHA-256 integrity hashing, metadata warnings, unit testing, and JSON evidence report generation |

## Included Features

- Flask application connected to Supabase PostgreSQL using environment variables.
- SQLAlchemy `users` table created automatically when the app starts.
- One shared login page for customers and insurance officers.
- Customer self-registration with password hashing.
- Automatic role-based redirection after login.
- Protected customer and officer routes.
- Officer accounts created from the local terminal rather than through public registration.
- Logout and session handling.

## Cybersecurity Module – Parvanendu Praveen

The cybersecurity module focuses on analysing uploaded insurance claim evidence and identifying potential inconsistencies in image files.

### Implemented Features

- **Image Metadata Extraction:** Extracts image format, dimensions, file size, and available EXIF metadata using Python and Pillow.
- **Metadata Analysis:** Identifies missing EXIF information, unavailable original capture dates, and incomplete camera device information.
- **SHA-256 Hash Generation:** Generates a cryptographic hash to support evidence integrity verification.
- **Evidence Report Generation:** Produces a structured JSON report containing image information, integrity hash, extracted metadata, warnings, and verification status.

### Technologies Used

- Python
- Pillow
- hashlib
- JSON
- unittest

### Testing and Validation

The cybersecurity module was tested using Python's built-in `unittest` framework.

A total of 8 unit tests were executed successfully, covering:

- Image metadata extraction.
- SHA-256 hash generation.
- Detection of missing EXIF metadata.
- File size extraction.
- Evidence report generation.
- Inclusion of integrity information and metadata warnings in reports.
- JSON report validity.

**Test Result:** All 8 unit tests passed successfully.

**Note:** Missing or inconsistent metadata indicates that evidence may require further review. It does not independently establish that an image has been manipulated or that a claim is fraudulent.

## GitHub Repository

**Original Repository URL:**

https://github.com/lankav28/ClaimGuard

**Personal Fork URL:**

https://github.com/Parvanendu1227/ClaimGuard

The project source code is hosted on GitHub for version control, collaboration, and pull request reviews.

## Repository Branches

The following branches were used for project development:

| Branch Name | Purpose |
|---|---|
| `main` | Main project branch containing the merged project code |
| `feature/KAN-10-metadata-analysis` | Development of the cybersecurity metadata analysis and evidence reporting functionality |
| `docs/KAN-10-readme-documentation` | Documentation updates for the project README |

## Installation and Execution

### 1. Configure Environment Variables

Create or configure the `.env` file with the required database credentials and application settings.

Replace the database password placeholder with the appropriate Supabase database password. Keep the host, port, database, and username as supplied by Supabase.

Do not upload the `.env` file to GitHub or share its credentials.

### 2. Install Dependencies

Open the project folder in VS Code or a terminal and execute:

```bash
python -m pip install -r requirements.txt
```

### 3. Start the Application

Run the following command:

```bash
python app.py
```

Open the application in a browser:

http://127.0.0.1:5000

The database connection can be tested using:

http://127.0.0.1:5000/db-test

On startup, SQLAlchemy creates the `users` table if it does not already exist.

### 4. Create an Insurance Officer Account

Officer accounts must not be selectable during public registration. They are created through the project terminal.

1. Stop the running Flask server using `Ctrl + C`.
2. Execute:

```bash
python app.py create-officer
```

3. Enter the officer's full name, email, and password when prompted.
4. Restart the application:

```bash
python app.py
```

### 5. Test Both Roles

- Register a customer using the **Create account** option.
- Log in using the shared login page. The customer is redirected to `/customer/dashboard`.
- Create an officer account using the terminal command.
- Log in using the officer credentials. The officer is redirected to `/officer/dashboard`.
- Attempt to access the other role's dashboard directly to verify role-based access restrictions.

## Security Notes

- Passwords are stored as Werkzeug password hashes rather than plain text.
- Public registration always creates a customer account and cannot grant officer privileges.
- Officer accounts are provisioned locally by the project administrator.
- `.env` is excluded from Git using `.gitignore`.
- `FLASK_SECRET_KEY` should be configured with a strong random secret.
- `FLASK_DEBUG=true` should only be used during local development and disabled before deployment.

## Current Scope

The application includes authentication and role-based route protection.

The cybersecurity module includes standalone image metadata analysis, SHA-256 hash generation, metadata warnings, and JSON evidence report generation.

Claim submission, complete evidence workflow integration, computer vision analysis, and officer claim decisions are planned for further development.

## Version Control and Collaboration

Git and GitHub are used to maintain the project source code and track changes.

The team uses feature branches to develop individual features. Pull Requests are created to review changes before merging them into the `main` branch.

Jira is used to plan and track development activities. Jira issue IDs are included in Git branch names and commit messages to maintain traceability between project tasks and code changes.

### Cybersecurity Development – Git History

The cybersecurity implementation was developed using a dedicated feature branch linked to Jira issue **KAN-10 – Image Metadata Extraction and Analysis**.

**Feature Branch:** `feature/KAN-10-metadata-analysis`

### Commit History

| Commit ID | Commit Message |
|---|---|
| `d65b7cb` | KAN-10: Add image metadata analysis module |
| `5a66e6c` | KAN-10: Add metadata analyzer unit tests |
| `9060156` | KAN-10: Add cybersecurity evidence report generator |

### Pull Request

**Pull Request Title:** KAN-10: Implement Image Metadata Analysis and Evidence Reporting

The cybersecurity feature branch was pushed to GitHub through a personal fork. A Pull Request was created from the feature branch to the original ClaimGuard repository and successfully merged into the `main` branch.

**Original Repository:** https://github.com/lankav28/ClaimGuard

**Personal Fork:** https://github.com/Parvanendu1227/ClaimGuard

## Future Enhancements

- Customer vehicle insurance claim submission.
- Uploading and storing claim evidence.
- Integration of cybersecurity analysis with the claim submission workflow.
- AI-based image damage and claim analysis.
- Duplicate evidence detection using perceptual hashing.
- Image manipulation analysis using Error Level Analysis (ELA).
- Insurance officer claim review and decision management.
- Claim status tracking for customers.