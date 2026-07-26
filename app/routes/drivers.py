from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from datetime import datetime
from sqlalchemy import desc
from app.extensions import db
from app.models.driver import Driver
from app.models.user import User
from app.utils.access import sync_linked_user_role
from app.utils.decorators import admin_required, manager_required, log_activity

drivers_bp = Blueprint("drivers", __name__)


def _linkable_users(current_driver=None):
    """Users that can be linked to a driver profile (drivers or unlinked managers)."""
    q = User.query.filter(
        User.is_active.is_(True),
        User.role.in_(["driver", "user"]),
        User.username != "admin",
    )
    users = q.order_by(User.full_name).all()
    # Exclude users already linked to another driver
    available = []
    for u in users:
        linked = Driver.query.filter_by(user_id=u.id).first()
        if linked and (not current_driver or linked.id != current_driver.id):
            continue
        available.append(u)
    return available


@drivers_bp.route("/")
@login_required
@manager_required
def index():
    status_filter = request.args.get("status", "")
    q = Driver.query
    if status_filter:
        q = q.filter_by(status=status_filter)
    drivers = q.order_by(Driver.id).all()
    return render_template("drivers/index.html", drivers=drivers, status_filter=status_filter)


@drivers_bp.route("/<int:driver_id>")
@login_required
@manager_required
def detail(driver_id):
    driver = Driver.query.get_or_404(driver_id)
    trips = driver.trips.order_by(desc("created_at")).limit(10).all()
    return render_template("drivers/detail.html", driver=driver, trips=trips)


@drivers_bp.route("/create", methods=["GET", "POST"])
@login_required
@admin_required
def create():
    users = _linkable_users()
    if request.method == "POST":
        user_id = request.form.get("user_id") or None
        driver = Driver(
            user_id=user_id,
            license_number=request.form["license_number"].strip().upper(),
            license_expiry=datetime.strptime(request.form["license_expiry"], "%Y-%m-%d").date(),
            license_category=request.form["license_category"],
            status=request.form.get("status", "available"),
            emergency_contact=request.form.get("emergency_contact"),
            emergency_phone=request.form.get("emergency_phone"),
        )
        db.session.add(driver)
        db.session.flush()
        sync_linked_user_role(user_id)
        db.session.commit()
        log_activity("create_driver", "driver", driver.id)
        flash("Driver added successfully.", "success")
        return redirect(url_for("drivers.detail", driver_id=driver.id))
    return render_template("drivers/form.html", driver=None, users=users)


@drivers_bp.route("/<int:driver_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit(driver_id):
    driver = Driver.query.get_or_404(driver_id)
    users = _linkable_users(driver)
    if request.method == "POST":
        previous_user_id = driver.user_id
        user_id = request.form.get("user_id") or None
        driver.user_id = user_id
        driver.license_number = request.form["license_number"].strip().upper()
        driver.license_expiry = datetime.strptime(request.form["license_expiry"], "%Y-%m-%d").date()
        driver.license_category = request.form["license_category"]
        driver.status = request.form["status"]
        driver.emergency_contact = request.form.get("emergency_contact")
        driver.emergency_phone = request.form.get("emergency_phone")
        sync_linked_user_role(user_id, previous_user_id)
        db.session.commit()
        log_activity("update_driver", "driver", driver.id)
        flash("Driver updated successfully.", "success")
        return redirect(url_for("drivers.detail", driver_id=driver.id))
    return render_template("drivers/form.html", driver=driver, users=users)
