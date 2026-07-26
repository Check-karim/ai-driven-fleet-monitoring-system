from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models.user import User
from app.utils.decorators import log_activity
from app.utils.validators import (
    validate_email,
    validate_full_name,
    validate_password,
    validate_phone,
    validate_username,
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username, is_active=True).first()

        if user and user.check_password(password):
            login_user(user)
            log_activity("login", "user", user.id)
            next_page = request.args.get("next")
            flash(f"Welcome back, {user.full_name}!", "success")
            return redirect(next_page or url_for("dashboard.index"))

        flash("Invalid username or password.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        email = request.form.get("email", "").strip().lower()
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip() or None
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        errors = []
        for err in (
            validate_username(username),
            validate_full_name(full_name),
            validate_email(email),
            validate_phone(phone),
            validate_password(password, confirm_password),
        ):
            if err:
                errors.append(err)

        if not errors and User.query.filter_by(username=username).first():
            errors.append("Username is already taken.")
        if not errors and User.query.filter_by(email=email).first():
            errors.append("Email is already registered.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "auth/register.html",
                username=username,
                email=email,
                full_name=full_name,
                phone=phone or "",
            )

        user = User(
            username=username,
            email=email,
            full_name=full_name,
            phone=phone,
            role="user",
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        log_activity("register", "user", user.id)
        flash("Account created successfully. Please sign in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/logout")
@login_required
def logout():
    log_activity("logout", "user", current_user.id)
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("public.index"))
