from datetime import datetime
from app.extensions import db


class AIInsight(db.Model):
    __tablename__ = "ai_insights"

    id = db.Column(db.Integer, primary_key=True)
    insight_type = db.Column(
        db.Enum("maintenance_prediction", "fuel_anomaly", "route_optimization",
                "driver_behavior", "fleet_health", "cost_saving"),
        nullable=False,
    )
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    confidence_score = db.Column(db.Numeric(5, 2), nullable=False)
    impact_level = db.Column(
        db.Enum("low", "medium", "high"),
        nullable=False, default="medium",
    )
    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicles.id"))
    driver_id = db.Column(db.Integer, db.ForeignKey("drivers.id"))
    recommendation = db.Column(db.Text)
    is_actioned = db.Column(db.Boolean, nullable=False, default=False)
    generated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"<AIInsight {self.title}>"
