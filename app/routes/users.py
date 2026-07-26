from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.user import User
from app.utils.decorators import admin_required, log_activity
from app.utils.validators import (
    validate_email,
    validate_full_name,
    validate_password,
    validate_phone,
    validate_username,
)

users_bp = Blueprint("users", __name__)


@users_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """Allow any signed-in user to update their own account information."""
    user = current_user

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip() or None
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        current_password = request.form.get("current_password", "")

        errors = []
        for err in (
            validate_full_name(full_name),
            validate_email(email),
            validate_phone(phone),
            validate_password(password, confirm_password, required=False),
        ):
            if err:
                errors.append(err)

        if not errors and User.query.filter(User.email == email, User.id != user.id).first():
            errors.append("Email is already registered.")

        if password:
            if not current_password:
                errors.append("Enter your current password to set a new one.")
            elif not user.check_password(current_password):
                errors.append("Current password is incorrect.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("users/profile.html", user=user)

        user.email = email
        user.full_name = full_name
        user.phone = phone
        if password:
            user.set_password(password)
        db.session.commit()
        log_activity("update_profile", "user", user.id)
        flash("Your information has been updated.", "success")
        return redirect(url_for("users.profile"))

    return render_template("users/profile.html", user=user)


@users_bp.route("/")
@login_required
@admin_required
def index():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template("users/index.html", users=users)


@users_bp.route("/create", methods=["GET", "POST"])
@login_required
@admin_required
def create():
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        email = request.form.get("email", "").strip().lower()
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip() or None
        password = request.form.get("password", "")

        errors = []
        for err in (
            validate_username(username),
            validate_full_name(full_name),
            validate_email(email),
            validate_phone(phone),
            validate_password(password),
        ):
            if err:
                errors.append(err)

        if not errors and User.query.filter_by(username=username).first():
            errors.append("Username already exists.")
        if not errors and User.query.filter_by(email=email).first():
            errors.append("Email is already registered.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("users/form.html", user=None)

        user = User(
            username=username,
            email=email,
            full_name=full_name,
            role=request.form.get("role", "user"),
            phone=phone,
        )
        if user.role not in ("admin", "user", "driver"):
            user.role = "user"
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        log_activity("create_user", "user", user.id)
        flash("User created successfully.", "success")
        return redirect(url_for("users.index"))
    return render_template("users/form.html", user=None)


def _is_protected_user(user):
    """Predefined system admin cannot be edited or removed via user management."""
    return user.username == "admin"


@users_bp.route("/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit(user_id):
    user = User.query.get_or_404(user_id)
    if _is_protected_user(user):
        flash("The predefined admin account cannot be modified here. Use Edit Profile instead.", "warning")
        return redirect(url_for("users.index"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip() or None
        password = request.form.get("password", "")

        errors = []
        for err in (
            validate_full_name(full_name),
            validate_email(email),
            validate_phone(phone),
            validate_password(password, required=False),
        ):
            if err:
                errors.append(err)

        if not errors and User.query.filter(User.email == email, User.id != user.id).first():
            errors.append("Email is already registered.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("users/form.html", user=user)

        role = request.form.get("role", "user")
        if role not in ("admin", "user", "driver"):
            role = "user"
        user.email = email
        user.full_name = full_name
        user.role = role
        user.phone = phone
        user.is_active = "is_active" in request.form
        if password:
            user.set_password(password)
        db.session.commit()
        log_activity("update_user", "user", user.id)
        flash("User updated successfully.", "success")
        return redirect(url_for("users.index"))
    return render_template("users/form.html", user=user)


@users_bp.route("/<int:user_id>/toggle", methods=["POST"])
@login_required
@admin_required
def toggle_active(user_id):
    user = User.query.get_or_404(user_id)
    if _is_protected_user(user):
        flash("Cannot deactivate the predefined admin account.", "danger")
        return redirect(url_for("users.index"))
    if user.id == current_user.id:
        flash("You cannot deactivate your own account.", "danger")
        return redirect(url_for("users.index"))
    user.is_active = not user.is_active
    db.session.commit()
    log_activity("toggle_user", "user", user.id)
    flash(f"User {'activated' if user.is_active else 'deactivated'}.", "info")
    return redirect(url_for("users.index"))


@users_bp.route("/<int:user_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete(user_id):
    """Remove another user account. Predefined admin and self are protected."""
    user = User.query.get_or_404(user_id)

    if _is_protected_user(user):
        flash("The predefined admin account cannot be removed.", "danger")
        return redirect(url_for("users.index"))
    if user.id == current_user.id:
        flash("You cannot remove your own account.", "danger")
        return redirect(url_for("users.index"))

    from app.models.driver import Driver
    from app.models.vehicle import Vehicle

    # Clear optional links before delete (FK columns use ON DELETE SET NULL)
    Driver.query.filter_by(user_id=user.id).update({"user_id": None})
    Vehicle.query.filter_by(assigned_user_id=user.id).update({"assigned_user_id": None})

    username = user.username
    db.session.delete(user)
    db.session.commit()
    log_activity("delete_user", "user", user_id, details=f"Removed user {username}")
    flash(f"User '{username}' has been removed.", "success")
    return redirect(url_for("users.index"))
