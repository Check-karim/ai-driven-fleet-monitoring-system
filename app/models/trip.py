from datetime import datetime
from app.extensions import db


class Trip(db.Model):
    __tablename__ = "trips"

    id = db.Column(db.Integer, primary_key=True)
    trip_code = db.Column(db.String(20), unique=True, nullable=False)
    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicles.id"), nullable=False)
    driver_id = db.Column(db.Integer, db.ForeignKey("drivers.id"), nullable=False)
    origin = db.Column(db.String(255), nullable=False)
    destination = db.Column(db.String(255), nullable=False)
    origin_lat = db.Column(db.Numeric(10, 7))
    origin_lng = db.Column(db.Numeric(10, 7))
    dest_lat = db.Column(db.Numeric(10, 7))
    dest_lng = db.Column(db.Numeric(10, 7))
    cargo_description = db.Column(db.String(255))
    cargo_weight_kg = db.Column(db.Numeric(10, 2))
    status = db.Column(
        db.Enum("scheduled", "in_progress", "completed", "cancelled"),
        nullable=False, default="scheduled",
    )
    scheduled_start = db.Column(db.DateTime)
    actual_start = db.Column(db.DateTime)
    actual_end = db.Column(db.DateTime)
    distance_km = db.Column(db.Numeric(10, 2))
    fuel_used_liters = db.Column(db.Numeric(10, 2))
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    creator = db.relationship("User", foreign_keys=[created_by])
    alerts = db.relationship("Alert", backref="trip", lazy="dynamic")
    gps_logs = db.relationship("GPSLog", backref="trip", lazy="dynamic")

    def __repr__(self):
        return f"<Trip {self.trip_code}>"
