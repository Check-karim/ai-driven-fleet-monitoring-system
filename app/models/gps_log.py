from datetime import datetime
from app.extensions import db


class GPSLog(db.Model):
    __tablename__ = "gps_logs"

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicles.id"), nullable=False)
    trip_id = db.Column(db.Integer, db.ForeignKey("trips.id"))
    latitude = db.Column(db.Numeric(10, 7), nullable=False)
    longitude = db.Column(db.Numeric(10, 7), nullable=False)
    speed_kmh = db.Column(db.Numeric(6, 2), default=0)
    heading = db.Column(db.Numeric(5, 2))
    recorded_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"<GPSLog vehicle={self.vehicle_id}>"
