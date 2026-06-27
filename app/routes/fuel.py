from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.fuel import FuelLog
from app.models.vehicle import Vehicle
from app.models.driver import Driver
from app.utils.decorators import log_activity

fuel_bp = Blueprint("fuel", __name__)


@fuel_bp.route("/")
@login_required
def index():
    q = FuelLog.query
    if not current_user.is_admin:
        q = q.join(Vehicle).filter(Vehicle.assigned_user_id == current_user.id)
    logs = q.order_by(FuelLog.logged_at.desc()).all()
    total_cost = sum(float(l.cost_rwf or 0) for l in logs)
    total_liters = sum(float(l.liters or 0) for l in logs)
    return render_template("fuel/index.html", logs=logs, total_cost=total_cost, total_liters=total_liters)


@fuel_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    if current_user.is_admin:
        vehicles = Vehicle.query.all()
    else:
        vehicles = Vehicle.query.filter_by(assigned_user_id=current_user.id).all()
    drivers = Driver.query.all()

    if request.method == "POST":
        log = FuelLog(
            vehicle_id=int(request.form["vehicle_id"]),
            driver_id=request.form.get("driver_id") or None,
            liters=request.form["liters"],
            cost_rwf=request.form["cost_rwf"],
            odometer_km=request.form["odometer_km"],
            fuel_station=request.form.get("fuel_station"),
            location=request.form.get("location"),
            created_by=current_user.id,
        )
        db.session.add(log)
        vehicle = Vehicle.query.get(log.vehicle_id)
        vehicle.odometer_km = log.odometer_km
        db.session.commit()
        log_activity("create_fuel_log", "fuel", log.id)
        flash("Fuel log recorded.", "success")
        return redirect(url_for("fuel.index"))

    return render_template("fuel/form.html", log=None, vehicles=vehicles, drivers=drivers)
