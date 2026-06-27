from datetime import datetime
from app.extensions import db


class Driver(db.Model):
    __tablename__ = "drivers"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True)
    license_number = db.Column(db.String(40), unique=True, nullable=False)
    license_expiry = db.Column(db.Date, nullable=False)
    license_category = db.Column(db.String(20), nullable=False)
    status = db.Column(
        db.Enum("available", "on_trip", "off_duty", "suspended"),
        nullable=False, default="available",
    )
    rating = db.Column(db.Numeric(3, 2), default=5.00)
    total_trips = db.Column(db.Integer, nullable=False, default=0)
    emergency_contact = db.Column(db.String(120))
    emergency_phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    trips = db.relationship("Trip", backref="driver", lazy="dynamic")
    fuel_logs = db.relationship("FuelLog", backref="driver", lazy="dynamic")
    alerts = db.relationship("Alert", backref="driver", lazy="dynamic")
    ai_insights = db.relationship("AIInsight", backref="driver", lazy="dynamic")

    @property
    def name(self):
        if self.user:
            return self.user.full_name
        return f"Driver #{self.id}"

    def __repr__(self):
        return f"<Driver {self.license_number}>"
