"""Turns form text into checked Python values."""
from datetime import datetime
from decimal import Decimal, InvalidOperation

from .rules import BRANCHES


def text(form, field, label, max_length=100):
    value = form.get(field, "").strip()
    if not value:
        raise ValueError(f"{label} is required.")
    if len(value) > max_length:
        raise ValueError(f"{label} must be at most {max_length} characters.")
    return value


def decimal(form, field, label, low, high):
    try:
        value = Decimal(form.get(field, "").strip())
    except InvalidOperation:
        raise ValueError(f"{label} must be a number.") from None
    if not value.is_finite() or not low <= value <= high:
        raise ValueError(f"{label} must be between {low} and {high}.")
    return round(value, 2)


def whole_number(form, field, label, low, high):
    try:
        value = int(form.get(field, "").strip())
    except ValueError:
        raise ValueError(f"{label} must be a whole number.") from None
    if not low <= value <= high:
        raise ValueError(f"{label} must be between {low} and {high}.")
    return value


def branch(form):
    value = form.get("branch", "")
    if value not in BRANCHES:
        raise ValueError("Choose a branch from the list.")
    return value


def read_drive(form):
    branches = [b for b in BRANCHES if b in form.getlist("branches")]
    if not branches:
        raise ValueError("Choose at least one branch.")
    try:
        deadline = datetime.strptime(form.get("deadline", ""), "%Y-%m-%dT%H:%M")
    except ValueError:
        raise ValueError("Enter a valid deadline.") from None
    if deadline <= datetime.now():
        raise ValueError("The deadline must be in the future.")
    return (
        text(form, "company", "Company"),
        text(form, "job_role", "Job role"),
        decimal(form, "ctc_lpa", "CTC", Decimal("0.1"), 200),
        decimal(form, "min_cgpa", "Minimum CGPA", 0, 10),
        whole_number(form, "max_backlogs", "Maximum backlogs", 0, 50),
        ",".join(branches),
        deadline,
    )
