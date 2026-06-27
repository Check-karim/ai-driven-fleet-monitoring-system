from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func
from app.extensions import db
from app.models.vehicle import Vehicle
from app.models.driver import Driver
from app.models.trip import Trip
from app.models.alert import Alert
from app.models.ai_insight import AIInsight
from app.models.fuel import FuelLog
from app.models.maintenance import MaintenanceRecord

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@login_required
def index():
    vehicles_q = Vehicle.query
    trips_q = Trip.query

    if not current_user.is_admin:
        vehicles_q = vehicles_q.filter_by(assigned_user_id=current_user.id)
        trips_q = trips_q.join(Vehicle).filter(Vehicle.assigned_user_id == current_user.id)

    stats = {
        "total_vehicles": vehicles_q.count(),
        "active_vehicles": vehicles_q.filter_by(status="active").count(),
        "on_trip": vehicles_q.filter_by(status="on_trip").count(),
        "maintenance": vehicles_q.filter_by(status="maintenance").count(),
        "total_drivers": Driver.query.count(),
        "active_trips": Trip.query.filter_by(status="in_progress").count(),
        "scheduled_trips": Trip.query.filter_by(status="scheduled").count(),
        "completed_trips": trips_q.filter_by(status="completed").count(),
        "unread_alerts": Alert.query.filter_by(is_read=False, is_resolved=False).count(),
        "ai_insights": AIInsight.query.count(),
    }

    recent_trips = trips_q.order_by(Trip.created_at.desc()).limit(5).all()
    recent_alerts = Alert.query.filter_by(is_resolved=False).order_by(Alert.created_at.desc()).limit(5).all()
    top_insights = AIInsight.query.order_by(AIInsight.generated_at.desc()).limit(4).all()

    fuel_total = db.session.query(func.sum(FuelLog.cost_rwf)).scalar() or 0
    maint_total = db.session.query(func.sum(MaintenanceRecord.cost_rwf)).scalar() or 0
    stats["total_fuel_cost"] = float(fuel_total)
    stats["total_maintenance_cost"] = float(maint_total)

    vehicle_status_data = {
        "active": vehicles_q.filter_by(status="active").count(),
        "on_trip": vehicles_q.filter_by(status="on_trip").count(),
        "maintenance": vehicles_q.filter_by(status="maintenance").count(),
        "inactive": vehicles_q.filter_by(status="inactive").count(),
    }

    return render_template(
        "dashboard/index.html",
        stats=stats,
        recent_trips=recent_trips,
        recent_alerts=recent_alerts,
        top_insights=top_insights,
        vehicle_status_data=vehicle_status_data,
    )
