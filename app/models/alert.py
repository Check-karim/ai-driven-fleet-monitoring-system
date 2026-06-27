from datetime import datetime
from app.extensions import db


class Alert(db.Model):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    alert_type = db.Column(
        db.Enum("maintenance", "fuel", "insurance", "license", "speed", "geofence", "ai_prediction", "system"),
        nullable=False,
    )
    severity = db.Column(
        db.Enum("low", "medium", "high", "critical"),
        nullable=False, default="medium",
    )
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicles.id"))
    driver_id = db.Column(db.Integer, db.ForeignKey("drivers.id"))
    trip_id = db.Column(db.Integer, db.ForeignKey("trips.id"))
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    is_resolved = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)
    resolved_by = db.Column(db.Integer, db.ForeignKey("users.id"))

    resolver = db.relationship("User", foreign_keys=[resolved_by])

    def __repr__(self):
        return f"<Alert {self.title}>"
