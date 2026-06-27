from flask import Blueprint, render_template, send_file, flash, redirect, url_for
from flask_login import login_required
from datetime import datetime
from app.models.vehicle import Vehicle
from app.models.trip import Trip
from app.models.maintenance import MaintenanceRecord
from app.models.fuel import FuelLog
from app.models.alert import Alert
from app.services.export_service import generate_fleet_pdf, generate_trips_pdf, generate_fleet_excel
from app.utils.decorators import admin_required, log_activity

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/")
@login_required
@admin_required
def index():
    return render_template("reports/index.html")


@reports_bp.route("/export/fleet-pdf")
@login_required
@admin_required
def export_fleet_pdf():
    vehicles = Vehicle.query.all()
    trips = Trip.query.all()
    maintenance = MaintenanceRecord.query.all()
    fuel_logs = FuelLog.query.all()
    buffer = generate_fleet_pdf(vehicles, trips, maintenance, fuel_logs)
    log_activity("export_fleet_pdf")
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"horizon_fleet_report_{datetime.now().strftime('%Y%m%d')}.pdf",
        mimetype="application/pdf",
    )


@reports_bp.route("/export/trips-pdf")
@login_required
@admin_required
def export_trips_pdf():
    trips = Trip.query.order_by(Trip.created_at.desc()).all()
    buffer = generate_trips_pdf(trips)
    log_activity("export_trips_pdf")
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"horizon_trips_report_{datetime.now().strftime('%Y%m%d')}.pdf",
        mimetype="application/pdf",
    )


@reports_bp.route("/export/fleet-excel")
@login_required
@admin_required
def export_fleet_excel():
    vehicles = Vehicle.query.all()
    trips = Trip.query.all()
    maintenance = MaintenanceRecord.query.all()
    fuel_logs = FuelLog.query.all()
    alerts = Alert.query.all()
    buffer = generate_fleet_excel(vehicles, trips, maintenance, fuel_logs, alerts)
    log_activity("export_fleet_excel")
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"horizon_fleet_data_{datetime.now().strftime('%Y%m%d')}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
