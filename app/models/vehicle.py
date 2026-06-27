from datetime import datetime
from app.extensions import db


class Vehicle(db.Model):
    __tablename__ = "vehicles"

    id = db.Column(db.Integer, primary_key=True)
    plate_number = db.Column(db.String(20), unique=True, nullable=False)
    make = db.Column(db.String(60), nullable=False)
    model = db.Column(db.String(60), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    vehicle_type = db.Column(
        db.Enum("truck", "van", "bus", "motorcycle", "car"),
        nullable=False, default="truck",
    )
    fuel_type = db.Column(
        db.Enum("diesel", "petrol", "electric", "hybrid"),
        nullable=False, default="diesel",
    )
    capacity_kg = db.Column(db.Numeric(10, 2))
    status = db.Column(
        db.Enum("active", "maintenance", "inactive", "on_trip"),
        nullable=False, default="active",
    )
    current_lat = db.Column(db.Numeric(10, 7))
    current_lng = db.Column(db.Numeric(10, 7))
    current_location = db.Column(db.String(255))
    odometer_km = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    fuel_level_pct = db.Column(db.Numeric(5, 2), default=100)
    last_service_date = db.Column(db.Date)
    next_service_km = db.Column(db.Numeric(12, 2))
    insurance_expiry = db.Column(db.Date)
    registration_expiry = db.Column(db.Date)
    assigned_user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    trips = db.relationship("Trip", backref="vehicle", lazy="dynamic")
    maintenance_records = db.relationship("MaintenanceRecord", backref="vehicle", lazy="dynamic")
    fuel_logs = db.relationship("FuelLog", backref="vehicle", lazy="dynamic")
    alerts = db.relationship("Alert", backref="vehicle", lazy="dynamic")
    ai_insights = db.relationship("AIInsight", backref="vehicle", lazy="dynamic")
    gps_logs = db.relationship("GPSLog", backref="vehicle", lazy="dynamic")

    @property
    def display_name(self):
        return f"{self.make} {self.model} ({self.plate_number})"

    def __repr__(self):
        return f"<Vehicle {self.plate_number}>"
