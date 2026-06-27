from datetime import datetime
from app.extensions import db


class MaintenanceRecord(db.Model):
    __tablename__ = "maintenance_records"

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicles.id"), nullable=False)
    maintenance_type = db.Column(
        db.Enum("routine", "repair", "inspection", "tire", "oil_change", "brake", "other"),
        nullable=False,
    )
    description = db.Column(db.Text, nullable=False)
    cost_rwf = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    odometer_at_service = db.Column(db.Numeric(12, 2))
    service_date = db.Column(db.Date, nullable=False)
    next_service_date = db.Column(db.Date)
    service_provider = db.Column(db.String(120))
    status = db.Column(
        db.Enum("scheduled", "in_progress", "completed"),
        nullable=False, default="scheduled",
    )
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    creator = db.relationship("User", foreign_keys=[created_by])

    def __repr__(self):
        return f"<MaintenanceRecord {self.id}>"
