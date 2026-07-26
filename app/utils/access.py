"""Role-based query scoping for admin, fleet managers, and drivers."""

from flask_login import current_user
from sqlalchemy import or_

from app.models.alert import Alert
from app.models.driver import Driver
from app.models.fuel import FuelLog
from app.models.trip import Trip
from app.models.vehicle import Vehicle


def current_driver():
    """Return the Driver profile for the logged-in driver user, if any."""
    if current_user.is_authenticated and current_user.is_driver:
        return current_user.driver_profile
    return None


def driver_vehicle_ids(driver):
    """Vehicle IDs from a driver's trips (current and historical)."""
    if not driver:
        return []
    return [
        row[0]
        for row in Trip.query.with_entities(Trip.vehicle_id)
        .filter(Trip.driver_id == driver.id, Trip.vehicle_id.isnot(None))
        .distinct()
        .all()
    ]


def scoped_trip_query(base_query=None):
    q = base_query if base_query is not None else Trip.query
    if current_user.is_admin:
        return q
    if current_user.is_driver:
        driver = current_driver()
        if not driver:
            return q.filter(Trip.id == -1)
        return q.filter(Trip.driver_id == driver.id)
    return q.join(Vehicle).filter(Vehicle.assigned_user_id == current_user.id)


def scoped_vehicle_query(base_query=None):
    q = base_query if base_query is not None else Vehicle.query
    if current_user.is_admin:
        return q
    if current_user.is_driver:
        driver = current_driver()
        ids = driver_vehicle_ids(driver)
        if not ids:
            return q.filter(Vehicle.id == -1)
        return q.filter(Vehicle.id.in_(ids))
    return q.filter_by(assigned_user_id=current_user.id)


def scoped_fuel_query(base_query=None):
    q = base_query if base_query is not None else FuelLog.query
    if current_user.is_admin:
        return q
    if current_user.is_driver:
        driver = current_driver()
        if not driver:
            return q.filter(FuelLog.id == -1)
        return q.filter(FuelLog.driver_id == driver.id)
    return q.join(Vehicle).filter(Vehicle.assigned_user_id == current_user.id)


def scoped_alert_query(base_query=None):
    q = base_query if base_query is not None else Alert.query
    if current_user.is_admin:
        return q
    if current_user.is_driver:
        driver = current_driver()
        if not driver:
            return q.filter(Alert.id == -1)
        vehicle_ids = driver_vehicle_ids(driver)
        conditions = [Alert.driver_id == driver.id]
        if vehicle_ids:
            conditions.append(Alert.vehicle_id.in_(vehicle_ids))
        return q.filter(or_(*conditions))
    vehicle_ids = [
        row[0]
        for row in Vehicle.query.with_entities(Vehicle.id)
        .filter_by(assigned_user_id=current_user.id)
        .all()
    ]
    if not vehicle_ids:
        return q.filter(Alert.id == -1)
    return q.filter(
        or_(Alert.vehicle_id.in_(vehicle_ids), Alert.vehicle_id.is_(None))
    )


def sync_linked_user_role(user_id, previous_user_id=None):
    """When a driver profile links to a user, set that user role to driver."""
    from app.models.user import User
    from app.extensions import db

    if previous_user_id and previous_user_id != user_id:
        prev = User.query.get(previous_user_id)
        if prev and prev.role == "driver" and prev.username != "admin":
            # Only demote if they no longer have a driver profile
            still_linked = Driver.query.filter_by(user_id=prev.id).first()
            if not still_linked:
                prev.role = "user"

    if user_id:
        user = User.query.get(int(user_id))
        if user and user.username != "admin":
            user.role = "driver"
    db.session.flush()
