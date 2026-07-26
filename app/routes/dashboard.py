from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func
from app.extensions import db
from app.models.vehicle import Vehicle
from app.models.driver import Driver
from app.models.trip import Trip
from app.models.ai_insight import AIInsight
from app.models.fuel import FuelLog
from app.models.maintenance import MaintenanceRecord
from app.utils.access import current_driver, scoped_alert_query, scoped_trip_query, scoped_vehicle_query

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@login_required
def index():
    if current_user.is_driver:
        return _driver_dashboard()

    vehicles_q = scoped_vehicle_query()
    trips_q = scoped_trip_query()

    stats = {
        "total_vehicles": vehicles_q.count(),
        "active_vehicles": vehicles_q.filter_by(status="active").count(),
        "on_trip": vehicles_q.filter_by(status="on_trip").count(),
        "maintenance": vehicles_q.filter_by(status="maintenance").count(),
        "total_drivers": Driver.query.count(),
        "active_trips": Trip.query.filter_by(status="in_progress").count()
        if current_user.is_admin
        else trips_q.filter_by(status="in_progress").count(),
        "scheduled_trips": trips_q.filter_by(status="scheduled").count(),
        "completed_trips": trips_q.filter_by(status="completed").count(),
        "unread_alerts": scoped_alert_query().filter_by(is_read=False, is_resolved=False).count(),
        "ai_insights": AIInsight.query.count(),
    }

    from app.models.alert import Alert

    recent_trips = trips_q.order_by(Trip.created_at.desc()).limit(5).all()
    recent_alerts = (
        scoped_alert_query()
        .filter_by(is_resolved=False)
        .order_by(Alert.created_at.desc())
        .limit(5)
        .all()
    )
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


def _driver_dashboard():
    from app.models.alert import Alert

    driver = current_driver()
    trips_q = scoped_trip_query()
    alerts_q = scoped_alert_query()

    active_trip = None
    if driver:
        active_trip = Trip.query.filter_by(driver_id=driver.id, status="in_progress").first()

    stats = {
        "my_trips": trips_q.count() if driver else 0,
        "scheduled_trips": trips_q.filter_by(status="scheduled").count() if driver else 0,
        "active_trips": 1 if active_trip else 0,
        "completed_trips": trips_q.filter_by(status="completed").count() if driver else 0,
        "unread_alerts": alerts_q.filter_by(is_read=False, is_resolved=False).count(),
        "rating": float(driver.rating) if driver and driver.rating is not None else None,
        "status": driver.status if driver else "unavailable",
        "license_expiry": driver.license_expiry if driver else None,
    }

    recent_trips = trips_q.order_by(Trip.created_at.desc()).limit(5).all() if driver else []
    recent_alerts = (
        alerts_q.filter_by(is_resolved=False).order_by(Alert.created_at.desc()).limit(5).all()
    )

    return render_template(
        "dashboard/driver.html",
        stats=stats,
        driver=driver,
        active_trip=active_trip,
        recent_trips=recent_trips,
        recent_alerts=recent_alerts,
    )
