from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from datetime import datetime
from app.extensions import db
from app.models.maintenance import MaintenanceRecord
from app.models.vehicle import Vehicle
from app.utils.decorators import admin_required, manager_required, log_activity

maintenance_bp = Blueprint("maintenance", __name__)


@maintenance_bp.route("/")
@login_required
@manager_required
def index():
    status_filter = request.args.get("status", "")
    q = MaintenanceRecord.query
    if not current_user.is_admin:
        q = q.join(Vehicle).filter(Vehicle.assigned_user_id == current_user.id)
    if status_filter:
        q = q.filter(MaintenanceRecord.status == status_filter)
    records = q.order_by(MaintenanceRecord.service_date.desc()).all()
    return render_template("maintenance/index.html", records=records, status_filter=status_filter)


@maintenance_bp.route("/create", methods=["GET", "POST"])
@login_required
@manager_required
def create():
    if current_user.is_admin:
        vehicles = Vehicle.query.all()
    else:
        vehicles = Vehicle.query.filter_by(assigned_user_id=current_user.id).all()

    if request.method == "POST":
        record = MaintenanceRecord(
            vehicle_id=int(request.form["vehicle_id"]),
            maintenance_type=request.form["maintenance_type"],
            description=request.form["description"],
            cost_rwf=request.form.get("cost_rwf", 0),
            odometer_at_service=request.form.get("odometer_at_service"),
            service_date=datetime.strptime(request.form["service_date"], "%Y-%m-%d").date(),
            service_provider=request.form.get("service_provider"),
            status=request.form.get("status", "scheduled"),
            created_by=current_user.id,
        )
        if request.form.get("next_service_date"):
            record.next_service_date = datetime.strptime(request.form["next_service_date"], "%Y-%m-%d").date()
        db.session.add(record)
        if record.status == "completed":
            vehicle = Vehicle.query.get(record.vehicle_id)
            vehicle.last_service_date = record.service_date
            if record.odometer_at_service:
                vehicle.next_service_km = float(record.odometer_at_service) + 10000
        db.session.commit()
        log_activity("create_maintenance", "maintenance", record.id)
        flash("Maintenance record created.", "success")
        return redirect(url_for("maintenance.index"))

    return render_template("maintenance/form.html", record=None, vehicles=vehicles)


@maintenance_bp.route("/<int:record_id>/complete", methods=["POST"])
@login_required
@admin_required
def complete(record_id):
    record = MaintenanceRecord.query.get_or_404(record_id)
    record.status = "completed"
    vehicle = record.vehicle
    vehicle.last_service_date = record.service_date
    vehicle.status = "active"
    if record.odometer_at_service:
        vehicle.next_service_km = float(record.odometer_at_service) + 10000
    db.session.commit()
    log_activity("complete_maintenance", "maintenance", record.id)
    flash("Maintenance marked as completed.", "success")
    return redirect(url_for("maintenance.index"))
