from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from sqlalchemy import desc
from app.extensions import db
from app.models.vehicle import Vehicle
from app.models.user import User
from app.utils.decorators import admin_required, log_activity
from datetime import datetime

vehicles_bp = Blueprint("vehicles", __name__)


def _vehicle_query():
    q = Vehicle.query
    if not current_user.is_admin:
        q = q.filter_by(assigned_user_id=current_user.id)
    return q


@vehicles_bp.route("/")
@login_required
def index():
    status_filter = request.args.get("status", "")
    q = _vehicle_query()
    if status_filter:
        q = q.filter_by(status=status_filter)
    vehicles = q.order_by(Vehicle.plate_number).all()
    return render_template("vehicles/index.html", vehicles=vehicles, status_filter=status_filter)


@vehicles_bp.route("/<int:vehicle_id>")
@login_required
def detail(vehicle_id):
    vehicle = _vehicle_query().filter_by(id=vehicle_id).first_or_404()
    trips = vehicle.trips.order_by(desc("created_at")).limit(10).all()
    maintenance = vehicle.maintenance_records.order_by(desc("service_date")).limit(5).all()
    fuel_logs = vehicle.fuel_logs.order_by(desc("logged_at")).limit(5).all()
    return render_template("vehicles/detail.html", vehicle=vehicle, trips=trips, maintenance=maintenance, fuel_logs=fuel_logs)


@vehicles_bp.route("/create", methods=["GET", "POST"])
@login_required
@admin_required
def create():
    users = User.query.filter_by(role="user", is_active=True).all()
    if request.method == "POST":
        vehicle = Vehicle(
            plate_number=request.form["plate_number"].strip().upper(),
            make=request.form["make"].strip(),
            model=request.form["model"].strip(),
            year=int(request.form["year"]),
            vehicle_type=request.form["vehicle_type"],
            fuel_type=request.form["fuel_type"],
            capacity_kg=request.form.get("capacity_kg") or None,
            status=request.form.get("status", "active"),
            current_location=request.form.get("current_location"),
            odometer_km=request.form.get("odometer_km", 0),
            fuel_level_pct=request.form.get("fuel_level_pct", 100),
            assigned_user_id=request.form.get("assigned_user_id") or None,
        )
        if request.form.get("insurance_expiry"):
            vehicle.insurance_expiry = datetime.strptime(request.form["insurance_expiry"], "%Y-%m-%d").date()
        if request.form.get("registration_expiry"):
            vehicle.registration_expiry = datetime.strptime(request.form["registration_expiry"], "%Y-%m-%d").date()
        db.session.add(vehicle)
        db.session.commit()
        log_activity("create_vehicle", "vehicle", vehicle.id)
        flash("Vehicle added successfully.", "success")
        return redirect(url_for("vehicles.detail", vehicle_id=vehicle.id))
    return render_template("vehicles/form.html", vehicle=None, users=users)


@vehicles_bp.route("/<int:vehicle_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    users = User.query.filter_by(role="user", is_active=True).all()
    if request.method == "POST":
        vehicle.plate_number = request.form["plate_number"].strip().upper()
        vehicle.make = request.form["make"].strip()
        vehicle.model = request.form["model"].strip()
        vehicle.year = int(request.form["year"])
        vehicle.vehicle_type = request.form["vehicle_type"]
        vehicle.fuel_type = request.form["fuel_type"]
        vehicle.capacity_kg = request.form.get("capacity_kg") or None
        vehicle.status = request.form["status"]
        vehicle.current_location = request.form.get("current_location")
        vehicle.odometer_km = request.form.get("odometer_km", 0)
        vehicle.fuel_level_pct = request.form.get("fuel_level_pct", 100)
        vehicle.assigned_user_id = request.form.get("assigned_user_id") or None
        if request.form.get("insurance_expiry"):
            vehicle.insurance_expiry = datetime.strptime(request.form["insurance_expiry"], "%Y-%m-%d").date()
        if request.form.get("registration_expiry"):
            vehicle.registration_expiry = datetime.strptime(request.form["registration_expiry"], "%Y-%m-%d").date()
        db.session.commit()
        log_activity("update_vehicle", "vehicle", vehicle.id)
        flash("Vehicle updated successfully.", "success")
        return redirect(url_for("vehicles.detail", vehicle_id=vehicle.id))
    return render_template("vehicles/form.html", vehicle=vehicle, users=users)


@vehicles_bp.route("/<int:vehicle_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    db.session.delete(vehicle)
    db.session.commit()
    log_activity("delete_vehicle", "vehicle", vehicle_id)
    flash("Vehicle deleted.", "info")
    return redirect(url_for("vehicles.index"))
