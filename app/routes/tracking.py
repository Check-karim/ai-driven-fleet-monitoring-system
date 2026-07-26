from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from app.extensions import db
from app.models.vehicle import Vehicle
from app.models.gps_log import GPSLog
from app.models.trip import Trip
from app.utils.access import current_driver, scoped_vehicle_query
from app.utils.decorators import log_activity

tracking_bp = Blueprint("tracking", __name__)


def _trackable_vehicles():
    return scoped_vehicle_query(
        Vehicle.query.filter(Vehicle.status.in_(["active", "on_trip"]))
    )


@tracking_bp.route("/")
@login_required
def index():
    vehicles = _trackable_vehicles().all()
    return render_template("tracking/index.html", vehicles=vehicles)


@tracking_bp.route("/update-location", methods=["GET", "POST"])
@login_required
def update_location():
    """Drivers (and managers) submit current vehicle location data."""
    driver = current_driver()
    if current_user.is_driver:
        vehicle = None
        if driver:
            active = Trip.query.filter_by(driver_id=driver.id, status="in_progress").first()
            vehicle = active.vehicle if active else None
            if not vehicle:
                # Fall back to most recent trip vehicle
                recent = (
                    Trip.query.filter_by(driver_id=driver.id)
                    .order_by(Trip.created_at.desc())
                    .first()
                )
                vehicle = recent.vehicle if recent else None
        vehicles = [vehicle] if vehicle else []
    else:
        vehicles = scoped_vehicle_query().all()

    if request.method == "POST":
        if not vehicles:
            flash("No vehicle available to update.", "warning")
            return redirect(url_for("tracking.index"))

        vehicle_id = int(request.form["vehicle_id"])
        if vehicle_id not in {v.id for v in vehicles}:
            flash("You cannot update that vehicle.", "danger")
            return redirect(url_for("tracking.update_location"))

        vehicle = Vehicle.query.get_or_404(vehicle_id)
        try:
            lat = float(request.form["latitude"])
            lng = float(request.form["longitude"])
        except (TypeError, ValueError, KeyError):
            flash("Valid latitude and longitude are required.", "danger")
            return render_template("tracking/update_location.html", vehicles=vehicles)

        location = request.form.get("location", "").strip() or None
        speed = request.form.get("speed_kmh") or None

        vehicle.current_lat = lat
        vehicle.current_lng = lng
        if location:
            vehicle.current_location = location

        log = GPSLog(
            vehicle_id=vehicle.id,
            latitude=lat,
            longitude=lng,
            speed_kmh=speed,
            recorded_at=datetime.utcnow(),
        )
        db.session.add(log)
        db.session.commit()
        log_activity("update_location", "vehicle", vehicle.id, details=location)
        flash("Location updated successfully.", "success")
        return redirect(url_for("tracking.index"))

    return render_template("tracking/update_location.html", vehicles=vehicles)


@tracking_bp.route("/api/positions")
@login_required
def api_positions():
    q = scoped_vehicle_query(Vehicle.query.filter(Vehicle.current_lat.isnot(None)))
    vehicles = q.all()
    data = []
    for v in vehicles:
        data.append({
            "id": v.id,
            "plate": v.plate_number,
            "make": v.make,
            "model": v.model,
            "status": v.status,
            "lat": float(v.current_lat),
            "lng": float(v.current_lng),
            "location": v.current_location,
            "fuel": float(v.fuel_level_pct or 0),
        })
    return jsonify(data)


@tracking_bp.route("/api/history/<int:vehicle_id>")
@login_required
def api_history(vehicle_id):
    vehicle = scoped_vehicle_query().filter_by(id=vehicle_id).first_or_404()
    logs = GPSLog.query.filter_by(vehicle_id=vehicle.id).order_by(GPSLog.recorded_at.desc()).limit(50).all()
    return jsonify([{
        "lat": float(l.latitude),
        "lng": float(l.longitude),
        "speed": float(l.speed_kmh or 0),
        "time": l.recorded_at.isoformat(),
    } for l in logs])
