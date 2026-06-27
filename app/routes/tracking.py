from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from app.models.vehicle import Vehicle
from app.models.gps_log import GPSLog

tracking_bp = Blueprint("tracking", __name__)


@tracking_bp.route("/")
@login_required
def index():
    q = Vehicle.query.filter(Vehicle.status.in_(["active", "on_trip"]))
    if not current_user.is_admin:
        q = q.filter_by(assigned_user_id=current_user.id)
    vehicles = q.all()
    return render_template("tracking/index.html", vehicles=vehicles)


@tracking_bp.route("/api/positions")
@login_required
def api_positions():
    q = Vehicle.query.filter(Vehicle.current_lat.isnot(None))
    if not current_user.is_admin:
        q = q.filter_by(assigned_user_id=current_user.id)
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
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    if not current_user.is_admin and vehicle.assigned_user_id != current_user.id:
        return jsonify({"error": "Access denied"}), 403
    logs = GPSLog.query.filter_by(vehicle_id=vehicle_id).order_by(GPSLog.recorded_at.desc()).limit(50).all()
    return jsonify([{
        "lat": float(l.latitude),
        "lng": float(l.longitude),
        "speed": float(l.speed_kmh or 0),
        "time": l.recorded_at.isoformat(),
    } for l in logs])
