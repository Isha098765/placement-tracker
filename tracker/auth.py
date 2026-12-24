"""Registration, login and logout."""
import functools

import click
import pymysql
from flask import (Blueprint, abort, flash, redirect, render_template, request, session, url_for)
from flask.cli import with_appcontext
from werkzeug.security import check_password_hash, generate_password_hash

from . import forms
from .db import execute, fetch_one
from .rules import BRANCHES

bp = Blueprint("auth", __name__)


def role_required(role):
    """Allow a page only for logged-in users who have the given role."""
    def decorator(view):
        @functools.wraps(view)
        def wrapped(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("auth.login"))
            if session["role"] != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def check_password_rules(password):
    if len(password) < 8:
        raise ValueError("Password must have at least 8 characters.")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            email = forms.text(request.form, "email", "Email", 190).lower()
            if "@" not in email:
                raise ValueError("Enter a valid email address.")
            password = request.form.get("password", "")
            check_password_rules(password)
            execute(
                "INSERT INTO users (name, email, password_hash, branch, cgpa, backlogs)"
                " VALUES (%s, %s, %s, %s, %s, %s)",
                (
                    forms.text(request.form, "name", "Name"),
                    email,
                    generate_password_hash(password),
                    forms.branch(request.form),
                    forms.decimal(request.form, "cgpa", "CGPA", 0, 10),
                    forms.whole_number(request.form, "backlogs", "Active backlogs", 0, 50),
                ),
            )
            flash("Account created. Please log in.")
            return redirect(url_for("auth.login"))
        except ValueError as error:
            flash(str(error), "error")
        except pymysql.err.IntegrityError:
            flash("An account with this email already exists.", "error")
    return render_template("register.html", branches=BRANCHES)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = fetch_one("SELECT * FROM users WHERE email = %s", (email,))
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session.clear()
            session.update(user_id=user["id"], name=user["name"], role=user["role"])
            return redirect(url_for("home"))
        flash("Wrong email or password.", "error")
    return render_template("login.html")


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@click.command("create-admin")
@click.option("--name", prompt=True)
@click.option("--email", prompt=True)
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
@with_appcontext
def create_admin_command(name, email, password):
    """Create a placement officer account."""
    try:
        check_password_rules(password)
        execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (%s, %s, %s, 'admin')",
            (name, email.strip().lower(), generate_password_hash(password)),
        )
    except ValueError as error:
        raise click.ClickException(str(error)) from None
    except pymysql.err.IntegrityError:
        raise click.ClickException("An account with this email already exists.") from None
    click.echo("Admin account created.")
