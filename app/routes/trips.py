from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from datetime import datetime
import random
import string
from app.extensions import db
from app.models.trip import Trip
from app.models.vehicle import Vehicle
from app.models.driver import Driver
from app.utils.decorators import admin_required, log_activity

trips_bp = Blueprint("trips", __name__)


def _trip_query():
    q = Trip.query
    if not current_user.is_admin:
        q = q.join(Vehicle).filter(Vehicle.assigned_user_id == current_user.id)
    return q


def _generate_trip_code():
    suffix = "".join(random.choices(string.digits, k=4))
    return f"HX-{suffix}"


@trips_bp.route("/")
@login_required
def index():
    status_filter = request.args.get("status", "")
    q = _trip_query()
    if status_filter:
        q = q.filter(Trip.status == status_filter)
    trips = q.order_by(Trip.created_at.desc()).all()
    return render_template("trips/index.html", trips=trips, status_filter=status_filter)


@trips_bp.route("/<int:trip_id>")
@login_required
def detail(trip_id):
    trip = _trip_query().filter_by(id=trip_id).first_or_404()
    return render_template("trips/detail.html", trip=trip)


@trips_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    if current_user.is_admin:
        vehicles = Vehicle.query.filter(Vehicle.status.in_(["active", "on_trip"])).all()
    else:
        vehicles = Vehicle.query.filter_by(assigned_user_id=current_user.id, status="active").all()
    drivers = Driver.query.filter_by(status="available").all()

    if request.method == "POST":
        trip = Trip(
            trip_code=_generate_trip_code(),
            vehicle_id=int(request.form["vehicle_id"]),
            driver_id=int(request.form["driver_id"]),
            origin=request.form["origin"].strip(),
            destination=request.form["destination"].strip(),
            cargo_description=request.form.get("cargo_description"),
            cargo_weight_kg=request.form.get("cargo_weight_kg") or None,
            status="scheduled",
            created_by=current_user.id,
        )
        if request.form.get("scheduled_start"):
            trip.scheduled_start = datetime.strptime(request.form["scheduled_start"], "%Y-%m-%dT%H:%M")
        if request.form.get("distance_km"):
            trip.distance_km = request.form["distance_km"]
        db.session.add(trip)
        db.session.commit()
        log_activity("create_trip", "trip", trip.id)
        flash("Trip scheduled successfully.", "success")
        return redirect(url_for("trips.detail", trip_id=trip.id))

    return render_template("trips/form.html", trip=None, vehicles=vehicles, drivers=drivers)


@trips_bp.route("/<int:trip_id>/start", methods=["POST"])
@login_required
def start_trip(trip_id):
    trip = _trip_query().filter_by(id=trip_id).first_or_404()
    if trip.status != "scheduled":
        flash("Only scheduled trips can be started.", "warning")
        return redirect(url_for("trips.detail", trip_id=trip_id))

    trip.status = "in_progress"
    trip.actual_start = datetime.utcnow()
    trip.vehicle.status = "on_trip"
    trip.driver.status = "on_trip"
    db.session.commit()
    log_activity("start_trip", "trip", trip.id)
    flash("Trip started.", "success")
    return redirect(url_for("trips.detail", trip_id=trip_id))


@trips_bp.route("/<int:trip_id>/complete", methods=["POST"])
@login_required
def complete_trip(trip_id):
    trip = _trip_query().filter_by(id=trip_id).first_or_404()
    if trip.status != "in_progress":
        flash("Only in-progress trips can be completed.", "warning")
        return redirect(url_for("trips.detail", trip_id=trip_id))

    trip.status = "completed"
    trip.actual_end = datetime.utcnow()
    trip.vehicle.status = "active"
    trip.driver.status = "available"
    trip.driver.total_trips = (trip.driver.total_trips or 0) + 1
    if request.form.get("fuel_used_liters"):
        trip.fuel_used_liters = request.form["fuel_used_liters"]
    if request.form.get("distance_km"):
        trip.distance_km = request.form["distance_km"]
        trip.vehicle.odometer_km = float(trip.vehicle.odometer_km or 0) + float(trip.distance_km)
    db.session.commit()
    log_activity("complete_trip", "trip", trip.id)
    flash("Trip completed successfully.", "success")
    return redirect(url_for("trips.detail", trip_id=trip_id))


@trips_bp.route("/<int:trip_id>/cancel", methods=["POST"])
@login_required
@admin_required
def cancel_trip(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    trip.status = "cancelled"
    if trip.vehicle.status == "on_trip":
        trip.vehicle.status = "active"
    if trip.driver.status == "on_trip":
        trip.driver.status = "available"
    db.session.commit()
    log_activity("cancel_trip", "trip", trip.id)
    flash("Trip cancelled.", "info")
    return redirect(url_for("trips.index"))
