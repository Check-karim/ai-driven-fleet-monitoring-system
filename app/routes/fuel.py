from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.fuel import FuelLog
from app.models.vehicle import Vehicle
from app.models.driver import Driver
from app.models.trip import Trip
from app.utils.access import current_driver, scoped_fuel_query, scoped_vehicle_query
from app.utils.decorators import log_activity

fuel_bp = Blueprint("fuel", __name__)


@fuel_bp.route("/")
@login_required
def index():
    logs = scoped_fuel_query().order_by(FuelLog.logged_at.desc()).all()
    total_cost = sum(float(l.cost_rwf or 0) for l in logs)
    total_liters = sum(float(l.liters or 0) for l in logs)
    return render_template("fuel/index.html", logs=logs, total_cost=total_cost, total_liters=total_liters)


@fuel_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    driver = current_driver()
    if current_user.is_driver:
        vehicles = scoped_vehicle_query().all()
        # Prefer active trip vehicle
        if driver:
            active = Trip.query.filter_by(driver_id=driver.id, status="in_progress").first()
            if active and active.vehicle and active.vehicle not in vehicles:
                vehicles = [active.vehicle] + vehicles
            elif active and active.vehicle:
                vehicles = [active.vehicle] + [v for v in vehicles if v.id != active.vehicle.id]
        drivers = [driver] if driver else []
    elif current_user.is_admin:
        vehicles = Vehicle.query.all()
        drivers = Driver.query.all()
    else:
        vehicles = Vehicle.query.filter_by(assigned_user_id=current_user.id).all()
        drivers = Driver.query.all()

    if request.method == "POST":
        vehicle_id = int(request.form["vehicle_id"])
        allowed_ids = {v.id for v in vehicles}
        if vehicle_id not in allowed_ids:
            flash("You cannot log fuel for that vehicle.", "danger")
            return redirect(url_for("fuel.create"))

        driver_id = request.form.get("driver_id") or None
        if current_user.is_driver and driver:
            driver_id = driver.id
        elif driver_id:
            driver_id = int(driver_id)

        log = FuelLog(
            vehicle_id=vehicle_id,
            driver_id=driver_id,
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
        if request.form.get("liters"):
            # Approximate fuel level bump for operational visibility
            try:
                liters = float(request.form["liters"])
                vehicle.fuel_level_pct = min(100, float(vehicle.fuel_level_pct or 0) + liters * 0.5)
            except (TypeError, ValueError):
                pass
        db.session.commit()
        log_activity("create_fuel_log", "fuel", log.id)
        flash("Fuel log recorded.", "success")
        return redirect(url_for("fuel.index"))

    return render_template(
        "fuel/form.html",
        log=None,
        vehicles=vehicles,
        drivers=drivers,
        lock_driver=current_user.is_driver,
    )
