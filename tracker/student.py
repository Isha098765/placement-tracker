"""Pages for students: browse drives, apply and follow applications."""
from datetime import datetime

import pymysql
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from . import forms
from .auth import role_required
from .db import execute, fetch_all, fetch_one
from .rules import BRANCHES, ineligibility_reasons

bp = Blueprint("student", __name__, url_prefix="/student")


def current_student():
    return fetch_one("SELECT * FROM users WHERE id = %s", (session["user_id"],))


@bp.get("/drives")
@role_required("student")
def drives():
    student = current_student()
    rows = fetch_all(
        "SELECT d.*, a.status FROM drives d"
        " LEFT JOIN applications a ON a.drive_id = d.id AND a.student_id = %s"
        " WHERE d.deadline >= %s ORDER BY d.deadline",
        (student["id"], datetime.now()),
    )
    for drive in rows:
        drive["reasons"] = ineligibility_reasons(student, drive, datetime.now())
    return render_template("student_drives.html", drives=rows)


@bp.post("/drives/<int:drive_id>/apply")
@role_required("student")
def apply(drive_id):
    drive = fetch_one("SELECT * FROM drives WHERE id = %s", (drive_id,))
    if drive is None:
        abort(404)
    # Check again here, because a request can be sent without using our page
    reasons = ineligibility_reasons(current_student(), drive, datetime.now())
    if reasons:
        flash("You can't apply: " + "; ".join(reasons) + ".", "error")
        return redirect(url_for("student.drives"))
    try:
        execute(
            "INSERT INTO applications (student_id, drive_id) VALUES (%s, %s)",
            (session["user_id"], drive_id),
        )
        flash(f"Applied to {drive['company']}.")
    except pymysql.err.IntegrityError:
        flash("You have already applied to this drive.", "error")
    return redirect(url_for("student.applications"))


@bp.get("/applications")
@role_required("student")
def applications():
    rows = fetch_all(
        "SELECT d.company, d.job_role, d.ctc_lpa, a.status, a.applied_at"
        " FROM applications a JOIN drives d ON d.id = a.drive_id"
        " WHERE a.student_id = %s ORDER BY a.applied_at DESC, a.id DESC",
        (session["user_id"],),
    )
    return render_template("student_applications.html", applications=rows)


@bp.route("/profile", methods=["GET", "POST"])
@role_required("student")
def profile():
    if request.method == "POST":
        try:
            execute(
                "UPDATE users SET branch = %s, cgpa = %s, backlogs = %s WHERE id = %s",
                (
                    forms.branch(request.form),
                    forms.decimal(request.form, "cgpa", "CGPA", 0, 10),
                    forms.whole_number(request.form, "backlogs", "Active backlogs", 0, 50),
                    session["user_id"],
                ),
            )
            flash("Profile updated.")
            return redirect(url_for("student.profile"))
        except ValueError as error:
            flash(str(error), "error")
    return render_template("profile.html", student=current_student(), branches=BRANCHES)
