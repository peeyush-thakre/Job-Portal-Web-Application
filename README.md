

# JobBoard — Job Portal & Application Tracker

A beginner-friendly full-stack project built with **HTML, CSS, JavaScript, Python Flask and MySQL**.

## Features
- Register and log in securely (passwords are hashed).
- Browse seeded job listings.
- Search by role/company/description, location and category.
- View job details.
- Save/apply to a job and prevent duplicate applications.
- Dashboard showing application history and status summaries.
- Responsive layout for desktop and mobile.

## 1. Requirements
- Python 3.10+
- MySQL Server 8+
- A terminal / VS Code

## 2. Create the database
Open MySQL Workbench, open `schema.sql`, and execute the full script.
It creates the `job_portal` database, tables and sample job listings.

## 3. Configure the project
Create and activate a virtual environment:

### Windows PowerShell
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

Install packages:
```powershell
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then set your MySQL password and a private `SECRET_KEY`.

The project loads `.env` automatically using `python-dotenv`.

Alternatively, set environment variables in PowerShell for the current terminal:
```powershell
$env:DB_HOST="localhost"
$env:DB_USER="root"
$env:DB_PASSWORD="your_mysql_password"
$env:DB_NAME="job_portal"
$env:SECRET_KEY="use-a-long-random-secret"
```

## 4. Run
```powershell
python app.py
```
Open http://127.0.0.1:5000

## 5. Suggested demo flow
1. Register a new account.
2. Return to the jobs page.
3. Search for “Python” or choose a category.
4. Open a job and click Apply.
5. Visit “My Dashboard” to see the application.

## Project structure
```text
job_portal_web_app/
├── app.py
├── schema.sql
├── requirements.txt
├── .env.example
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── job_detail.html
└── static/
    ├── css/style.css
    └── js/main.js
```

## Notes
- Sample company names and job listings are fictional demo data.
- This is a portfolio/learning project, not a production recruitment platform.
- Before production use, add CSRF protection, rate limiting, email verification, secure deployment settings, migrations, logging and stronger validation. Do not deploy with Flask debug mode enabled.
