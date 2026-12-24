"""Placement rules, kept separate from the web and database code."""

BRANCHES = ["CSE", "IT", "ECE", "EE", "ME", "CE"]

# The statuses an application may move to from its current status
NEXT_STATUSES = {
    "applied": ["shortlisted", "rejected"],
    "shortlisted": ["selected", "rejected"],
    "selected": [],
    "rejected": [],
}


def ineligibility_reasons(student, drive, now):
    """Return every reason a student cannot apply. An empty list means eligible."""
    reasons = []
    if now > drive["deadline"]:
        reasons.append("Registration has closed")
    if student["branch"] not in drive["branches"].split(","):
        reasons.append(f"Not open to {student['branch']}")
    if student["cgpa"] < drive["min_cgpa"]:
        reasons.append(f"Needs a CGPA of {drive['min_cgpa']}")
    if student["backlogs"] > drive["max_backlogs"]:
        reasons.append(f"Allows at most {drive['max_backlogs']} active backlogs")
    return reasons


def can_change_status(current, new):
    return new in NEXT_STATUSES.get(current, [])
