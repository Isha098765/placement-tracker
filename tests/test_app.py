from datetime import datetime, timedelta

import pytest

from tracker.db import fetch_all

STUDENT = {"name": "Asha Test", "email": "asha@example.com", "password": "password123",
           "branch": "CSE", "cgpa": "8.2", "backlogs": "0"}


def drive_form(**changes):
    form = {"company": "Acme", "job_role": "Developer", "ctc_lpa": "6.5", "min_cgpa": "7",
            "max_backlogs": "0", "branches": ["CSE", "IT"],
            "deadline": (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%dT%H:%M")}
    return {**form, **changes}


def query(app, sql, params=()):
    with app.app_context():
        return fetch_all(sql, params)


@pytest.fixture
def admin(app, browser):
    result = app.test_cli_runner().invoke(args=[
        "create-admin", "--name", "Officer", "--email", "tpo@example.com", "--password", "password123"])
    assert result.exit_code == 0, result.output
    user = browser()
    user.login("tpo@example.com")
    return user


@pytest.fixture
def student(browser):
    user = browser()
    user.post("/register", STUDENT)
    user.login(STUDENT["email"])
    return user


def test_full_placement_flow(app, admin, student):
    assert b"Drive posted" in admin.post("/admin/drives", drive_form()).data
    drive_id = query(app, "SELECT id FROM drives")[0]["id"]
    assert b"Applied to Acme" in student.post(f"/student/drives/{drive_id}/apply").data
    application_id = query(app, "SELECT id FROM applications")[0]["id"]
    for status in ("shortlisted", "selected"):
        admin.post(f"/admin/applications/{application_id}/status", {"status": status})
    assert b"Selected" in student.get("/student/applications").data
    assert b"1 of 1 registered students placed" in admin.get("/admin/drives").data


def test_applying_twice_creates_one_application(app, admin, student):
    admin.post("/admin/drives", drive_form())
    drive_id = query(app, "SELECT id FROM drives")[0]["id"]
    student.post(f"/student/drives/{drive_id}/apply")
    assert b"already applied" in student.post(f"/student/drives/{drive_id}/apply").data
    assert len(query(app, "SELECT id FROM applications")) == 1


def test_ineligible_student_cannot_apply_with_a_direct_request(app, admin, student):
    admin.post("/admin/drives", drive_form(min_cgpa="9"))
    drive_id = query(app, "SELECT id FROM drives")[0]["id"]
    assert b"Needs a CGPA of 9.00" in student.post(f"/student/drives/{drive_id}/apply").data
    assert query(app, "SELECT id FROM applications") == ()


def test_status_steps_cannot_be_skipped(app, admin, student):
    admin.post("/admin/drives", drive_form())
    drive_id = query(app, "SELECT id FROM drives")[0]["id"]
    student.post(f"/student/drives/{drive_id}/apply")
    application_id = query(app, "SELECT id FROM applications")[0]["id"]
    response = admin.post(f"/admin/applications/{application_id}/status", {"status": "selected"})
    assert response.status_code == 400


def test_student_cannot_open_admin_pages(student):
    assert student.get("/admin/drives").status_code == 403


def test_login_is_required(browser):
    assert b"Log in" in browser().get("/student/drives").data


def test_form_without_csrf_token_is_rejected(app):
    assert app.test_client().post("/login", data={"email": "a", "password": "b"}).status_code == 400


def test_registering_cannot_create_an_admin(app, browser):
    browser().post("/register", {**STUDENT, "role": "admin"})
    assert query(app, "SELECT role FROM users")[0]["role"] == "student"


@pytest.mark.parametrize("change", [
    {"cgpa": "11"}, {"cgpa": "abc"}, {"cgpa": "nan"}, {"backlogs": "-1"},
    {"branch": "XYZ"}, {"password": "short"}, {"name": " "}])
def test_bad_registration_is_rejected(app, browser, change):
    browser().post("/register", {**STUDENT, **change})
    assert query(app, "SELECT id FROM users") == ()


@pytest.mark.parametrize("change", [{"branches": []}, {"deadline": "2020-01-01T10:00"}, {"ctc_lpa": "0"}])
def test_bad_drive_is_rejected(app, admin, change):
    admin.post("/admin/drives", drive_form(**change))
    assert query(app, "SELECT id FROM drives") == ()


def test_wrong_password_and_duplicate_email(browser, student):
    assert b"Wrong email or password" in browser().login(STUDENT["email"], "wrong-password").data
    assert b"already exists" in browser().post("/register", STUDENT).data


def test_user_text_is_escaped(admin):
    page = admin.post("/admin/drives", drive_form(company="<script>x</script>")).data
    assert b"<script>x" not in page
