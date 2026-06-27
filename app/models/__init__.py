from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.driver import Driver
from app.models.trip import Trip
from app.models.maintenance import MaintenanceRecord
from app.models.fuel import FuelLog
from app.models.alert import Alert
from app.models.ai_insight import AIInsight
from app.models.gps_log import GPSLog
from app.models.activity_log import ActivityLog

__all__ = [
    "User", "Vehicle", "Driver", "Trip", "MaintenanceRecord",
    "FuelLog", "Alert", "AIInsight", "GPSLog", "ActivityLog",
]
