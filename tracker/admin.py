"""Pages for the placement officer: post drives and review applicants."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from . import forms
from .auth import role_required
from .db import execute, fetch_all, fetch_one
from .rules import BRANCHES, NEXT_STATUSES, can_change_status

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/drives", methods=["GET", "POST"])
@role_required("admin")
def drives():
    if request.method == "POST":
        try:
            execute(
                "INSERT INTO drives (company, job_role, ctc_lpa, min_cgpa, max_backlogs,"
                " branches, deadline) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                forms.read_drive(request.form),
            )
            flash("Drive posted.")
            return redirect(url_for("admin.drives"))
        except ValueError as error:
            flash(str(error), "error")
    rows = fetch_all(
        "SELECT d.*, COUNT(a.id) AS applicants, COALESCE(SUM(a.status = 'selected'), 0) AS selected"
        " FROM drives d LEFT JOIN applications a ON a.drive_id = d.id"
        " GROUP BY d.id ORDER BY d.deadline DESC"
    )
    totals = fetch_one(
        "SELECT (SELECT COUNT(*) FROM users WHERE role = 'student') AS students,"
        " (SELECT COUNT(DISTINCT student_id) FROM applications WHERE status = 'selected') AS placed"
    )
    return render_template("admin_drives.html", drives=rows, totals=totals, branches=BRANCHES)


@bp.get("/drives/<int:drive_id>")
@role_required("admin")
def applicants(drive_id):
    drive = fetch_one("SELECT * FROM drives WHERE id = %s", (drive_id,))
    if drive is None:
        abort(404)
    rows = fetch_all(
        "SELECT a.id, a.status, u.name, u.email, u.branch, u.cgpa, u.backlogs"
        " FROM applications a JOIN users u ON u.id = a.student_id"
        " WHERE a.drive_id = %s ORDER BY u.cgpa DESC, u.name",
        (drive_id,),
    )
    return render_template("admin_applicants.html", drive=drive, applicants=rows,
                           next_statuses=NEXT_STATUSES)


@bp.post("/applications/<int:application_id>/status")
@role_required("admin")
def change_status(application_id):
    application = fetch_one("SELECT * FROM applications WHERE id = %s", (application_id,))
    if application is None:
        abort(404)
    new_status = request.form.get("status", "")
    if not can_change_status(application["status"], new_status):
        abort(400, "That status change is not allowed.")
    # Matching the old status stops two admins overwriting each other
    changed = execute(
        "UPDATE applications SET status = %s WHERE id = %s AND status = %s",
        (new_status, application_id, application["status"]),
    )
    flash("Status updated." if changed else "Someone else already changed this status.")
    return redirect(url_for("admin.applicants", drive_id=application["drive_id"]))
