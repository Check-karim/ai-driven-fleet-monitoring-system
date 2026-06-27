from datetime import datetime
from app.extensions import db


class FuelLog(db.Model):
    __tablename__ = "fuel_logs"

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicles.id"), nullable=False)
    driver_id = db.Column(db.Integer, db.ForeignKey("drivers.id"))
    liters = db.Column(db.Numeric(10, 2), nullable=False)
    cost_rwf = db.Column(db.Numeric(12, 2), nullable=False)
    odometer_km = db.Column(db.Numeric(12, 2), nullable=False)
    fuel_station = db.Column(db.String(120))
    location = db.Column(db.String(255))
    logged_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"))

    creator = db.relationship("User", foreign_keys=[created_by])

    def __repr__(self):
        return f"<FuelLog {self.id}>"
