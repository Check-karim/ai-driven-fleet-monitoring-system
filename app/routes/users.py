from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from app.extensions import db
from app.models.user import User
from app.utils.decorators import admin_required, log_activity

users_bp = Blueprint("users", __name__)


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
        username = request.form["username"].strip()
        if User.query.filter_by(username=username).first():
            flash("Username already exists.", "danger")
            return render_template("users/form.html", user=None)

        user = User(
            username=username,
            email=request.form["email"].strip(),
            full_name=request.form["full_name"].strip(),
            role=request.form.get("role", "user"),
            phone=request.form.get("phone"),
        )
        user.set_password(request.form["password"])
        db.session.add(user)
        db.session.commit()
        log_activity("create_user", "user", user.id)
        flash("User created successfully.", "success")
        return redirect(url_for("users.index"))
    return render_template("users/form.html", user=None)


@users_bp.route("/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit(user_id):
    user = User.query.get_or_404(user_id)
    if user.username == "admin" and request.method == "POST":
        flash("Admin account cannot be modified via this form.", "warning")
        return redirect(url_for("users.index"))

    if request.method == "POST":
        user.email = request.form["email"].strip()
        user.full_name = request.form["full_name"].strip()
        user.role = request.form["role"]
        user.phone = request.form.get("phone")
        user.is_active = "is_active" in request.form
        if request.form.get("password"):
            user.set_password(request.form["password"])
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
    if user.username == "admin":
        flash("Cannot deactivate admin account.", "danger")
        return redirect(url_for("users.index"))
    user.is_active = not user.is_active
    db.session.commit()
    log_activity("toggle_user", "user", user.id)
    flash(f"User {'activated' if user.is_active else 'deactivated'}.", "info")
    return redirect(url_for("users.index"))
