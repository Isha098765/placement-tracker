import os
import re

import pymysql
import pytest

from tracker import create_app
from tracker.db import connect, init_db


@pytest.fixture
def app():
    # A separate database, so running the tests never touches real data
    app = create_app({"TESTING": True, "DB_NAME": os.environ.get("TEST_DB_NAME", "placement_tracker_test")})
    if not app.config["DB_NAME"].endswith("_test"):
        pytest.exit("TEST_DB_NAME must end with _test")
    with app.app_context():
        try:
            init_db()
        except pymysql.err.OperationalError as error:
            pytest.skip(f"MySQL is not available: {error}")
        connection = connect()
        with connection.cursor() as cursor:
            for table in ("applications", "drives", "users"):
                cursor.execute(f"DELETE FROM {table}")
        connection.close()
    return app


class Browser:
    """A small wrapper that submits forms with the CSRF token, like a browser."""

    def __init__(self, app):
        self.client = app.test_client()

    def get(self, url):
        return self.client.get(url, follow_redirects=True)

    def post(self, url, data=None):
        page = self.client.get("/login").get_data(as_text=True)
        token = re.search(r'name="csrf_token" value="(\w+)"', page).group(1)
        return self.client.post(url, data={**(data or {}), "csrf_token": token}, follow_redirects=True)

    def login(self, email, password="password123"):
        return self.post("/login", {"email": email, "password": password})


@pytest.fixture
def browser(app):
    return lambda: Browser(app)
