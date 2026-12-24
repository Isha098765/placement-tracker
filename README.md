# Placement Tracker

A web app for a college placement cell. The placement officer posts company drives, and students see which ones they are eligible for, apply, and follow their status.

![Drives a student can see](docs/drives.png)

*Screenshots use sample data.*

## Features

**Students**
- Register with branch, CGPA and active backlogs
- See open drives, with the exact reason when they are not eligible
- Apply once per drive and follow the status: applied, shortlisted, selected or rejected

**Placement officer**
- Post drives with eligibility rules and a deadline
- Review applicants and move them through each stage
- See applicant counts per drive and how many students are placed

![Applicants for a drive](docs/applicants.png)

## Tech stack

Python, Flask, MySQL, HTML, CSS, pytest, GitHub Actions

## Run it locally

You need Python 3.10 or newer and a running MySQL server.

1. Install the packages:

   ```bash
   python -m venv venv
   venv\Scripts\activate          # Mac or Linux: source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and add your MySQL user name and password.

3. Create the tables and the placement officer's account, then start the app:

   ```bash
   flask --app run init-db
   flask --app run create-admin
   python run.py
   ```

4. Open http://localhost:5000.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests use a separate database, `placement_tracker_test`.

## How it is organised

| File | What it does |
|---|---|
| `tracker/rules.py` | Eligibility rules and allowed status changes |
| `tracker/schema.sql` | The three tables: users, drives and applications |
| `tracker/db.py` | Connects to MySQL and runs queries |
| `tracker/forms.py` | Checks form input |
| `tracker/auth.py` | Registration, login and roles |
| `tracker/student.py` | Student pages |
| `tracker/admin.py` | Placement officer pages |

## Limitations

- Students enter their own CGPA and backlogs, so a real placement cell would need to verify them.
- There are no email notifications, password reset or limit on login attempts yet.
