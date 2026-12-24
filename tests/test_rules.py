from datetime import datetime
from decimal import Decimal

import pytest

from tracker.rules import can_change_status, ineligibility_reasons

NOW = datetime(2027, 1, 10, 12, 0)
STUDENT = {"branch": "CSE", "cgpa": Decimal("7.50"), "backlogs": 0}
DRIVE = {"branches": "CSE,IT", "min_cgpa": Decimal("7.50"), "max_backlogs": 0,
         "deadline": datetime(2027, 1, 10, 12, 0)}


def test_student_exactly_at_the_limits_is_eligible():
    assert ineligibility_reasons(STUDENT, DRIVE, NOW) == []


@pytest.mark.parametrize("change,expected", [
    ({"branch": "ME"}, "Not open to ME"),
    ({"cgpa": Decimal("7.49")}, "Needs a CGPA of 7.50"),
    ({"backlogs": 1}, "Allows at most 0 active backlogs"),
])
def test_each_rule_gives_its_reason(change, expected):
    assert ineligibility_reasons({**STUDENT, **change}, DRIVE, NOW) == [expected]


def test_closed_drive():
    assert ineligibility_reasons(STUDENT, DRIVE, datetime(2027, 1, 10, 12, 1)) == ["Registration has closed"]


@pytest.mark.parametrize("current,new,allowed", [
    ("applied", "shortlisted", True), ("applied", "selected", False),
    ("shortlisted", "selected", True), ("rejected", "selected", False), ("applied", "hired", False),
])
def test_status_changes(current, new, allowed):
    assert can_change_status(current, new) is allowed
