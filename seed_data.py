"""Seed the database with predefined demo data for Horizon Express Ltd.

Usage:
  python seed_data.py           # fill empty tables (keeps existing admin)
  python seed_data.py --force   # wipe fleet demo data and reseed
"""

import sys
from datetime import date, datetime, timedelta

from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.driver import Driver
from app.models.trip import Trip
from app.models.maintenance import MaintenanceRecord
from app.models.fuel import FuelLog
from app.models.gps_log import GPSLog
from app.models.alert import Alert
from app.models.ai_insight import AIInsight
from app.models.activity_log import ActivityLog
from app.services.ai_engine import generate_all_insights


def _ensure_admin():
    admin = User.query.filter_by(username="admin").first()
    if admin:
        if admin.role != "admin":
            admin.role = "admin"
        admin.set_password("admin")
        admin.is_active = True
        return admin

    admin = User(
        username="admin",
        email="admin@horizonexpress.rw",
        full_name="System Administrator",
        role="admin",
        phone="+250788000001",
        is_active=True,
    )
    admin.set_password("admin")
    db.session.add(admin)
    db.session.flush()
    return admin


def _clear_demo_data():
    """Remove fleet demo rows so seed can reload predefined data."""
    # Child tables first
    for model in (GPSLog, Alert, AIInsight, ActivityLog, FuelLog, MaintenanceRecord, Trip):
        model.query.delete()
    db.session.flush()
    Driver.query.delete()
    Vehicle.query.delete()
    User.query.filter(User.username != "admin").delete(synchronize_session=False)
    db.session.commit()
    print("Cleared existing demo data (admin kept).")


def seed(force=False):
    app = create_app()
    with app.app_context():
        db.create_all()

        if force:
            _clear_demo_data()
        elif Vehicle.query.first():
            print("Database already has fleet data. Skipping.")
            print("Run with --force to wipe demo data and reseed.")
            return

        admin = _ensure_admin()
        db.session.flush()

        # Fleet managers
        managers_data = [
            ("jpierre", "Jean Pierre Uwimana", "jpierre@horizonexpress.rw", "+250788100001"),
            ("mclaire", "Marie Claire Mukamana", "mclaire@horizonexpress.rw", "+250788100002"),
            ("ehabimana", "Emmanuel Habimana", "ehabimana@horizonexpress.rw", "+250788100003"),
        ]
        managers = []
        for username, name, email, phone in managers_data:
            existing = User.query.filter_by(username=username).first()
            if existing:
                managers.append(existing)
                continue
            u = User(username=username, email=email, full_name=name, role="user", phone=phone)
            u.set_password("password123")
            db.session.add(u)
            managers.append(u)
        db.session.flush()

        # Driver login accounts
        drivers_accounts = [
            ("pniyonzima", "Patrick Niyonzima", "pniyonzima@horizonexpress.rw", "+250788200001"),
            ("auwase", "Alice Uwase", "auwase@horizonexpress.rw", "+250788200002"),
            ("dmugisha", "David Mugisha", "dmugisha@horizonexpress.rw", "+250788200003"),
            ("gingabire", "Grace Ingabire", "gingabire@horizonexpress.rw", "+250788200004"),
            ("khabimana", "Kevin Habimana", "khabimana@horizonexpress.rw", "+250788200005"),
            ("snirere", "Sarah Nirere", "snirere@horizonexpress.rw", "+250788200006"),
        ]
        driver_users = []
        for username, name, email, phone in drivers_accounts:
            existing = User.query.filter_by(username=username).first()
            if existing:
                driver_users.append(existing)
                continue
            u = User(username=username, email=email, full_name=name, role="driver", phone=phone)
            u.set_password("password123")
            db.session.add(u)
            driver_users.append(u)
        db.session.flush()

        # Vehicles across Rwanda
        vehicles_data = [
            ("RAB 101A", "Isuzu", "NPR", 2022, "truck", -1.9536, 30.0605, "Kigali, Nyarugenge", "active"),
            ("RAB 202B", "Toyota", "Hilux", 2023, "truck", -1.6853, 29.2564, "Gisenyi, Rubavu", "active"),
            ("RAB 303C", "Mercedes", "Actros", 2021, "truck", -2.5963, 29.7394, "Huye, Southern Province", "active"),
            ("RAB 404D", "Mitsubishi", "Canter", 2020, "van", -1.5084, 29.6326, "Musanze, Northern Province", "active"),
            ("RAB 505E", "Scania", "R450", 2023, "truck", -1.9403, 29.8739, "Kigali, Gasabo", "on_trip"),
            ("RAB 606F", "Toyota", "Coaster", 2019, "bus", -2.0708, 30.1010, "Kigali, Kicukiro", "maintenance"),
            ("RAB 707G", "Isuzu", "FVR", 2022, "truck", -1.9486, 30.0986, "Kigali, Remera", "active"),
            ("RAB 808H", "Nissan", "Urvan", 2021, "van", -2.1590, 30.0660, "Bugesera", "on_trip"),
        ]
        vehicles = []
        for i, (plate, make, model, year, vtype, lat, lng, loc, status) in enumerate(vehicles_data):
            v = Vehicle(
                plate_number=plate, make=make, model=model, year=year,
                vehicle_type=vtype, fuel_type="diesel",
                capacity_kg=3500 + i * 800,
                status=status,
                current_lat=lat, current_lng=lng, current_location=loc,
                odometer_km=38000 + i * 9500,
                fuel_level_pct=max(15, 90 - i * 8),
                last_service_date=date.today() - timedelta(days=45 + i * 18),
                next_service_km=38000 + i * 9500 + (800 if i in (4, 5) else 10000),
                insurance_expiry=date.today() + timedelta(days=20 if i == 5 else 120 - i * 12),
                registration_expiry=date.today() + timedelta(days=200 - i * 10),
                assigned_user_id=managers[i % len(managers)].id,
            )
            db.session.add(v)
            vehicles.append(v)
        db.session.flush()

        # Driver profiles
        licenses = [
            ("DL-RW-2019-4521", "C", "available"),
            ("DL-RW-2020-7834", "C,E", "available"),
            ("DL-RW-2018-2156", "D", "on_trip"),
            ("DL-RW-2021-9087", "C", "available"),
            ("DL-RW-2022-3340", "C,E", "on_trip"),
            ("DL-RW-2020-6612", "D", "off_duty"),
        ]
        drivers = []
        for i, ((lic, cat, status), user) in enumerate(zip(licenses, driver_users)):
            d = Driver(
                user_id=user.id,
                license_number=lic,
                license_expiry=date.today() + timedelta(days=15 if i == 5 else 240 - i * 35),
                license_category=cat,
                status=status,
                rating=round(4.9 - i * 0.15, 2),
                total_trips=30 + i * 18,
                emergency_contact=f"Contact {user.full_name.split()[0]}",
                emergency_phone=f"+25078830000{i}",
            )
            db.session.add(d)
            drivers.append(d)
        db.session.flush()

        # Trips (recent history + live + upcoming)
        routes = [
            ("HX-1001", "Kigali", "Gisenyi", 155, "completed", "Construction materials", 3200),
            ("HX-1002", "Kigali", "Huye", 135, "completed", "Agricultural produce", 2800),
            ("HX-1003", "Kigali", "Musanze", 95, "in_progress", "Retail goods", 2100),
            ("HX-1004", "Gisenyi", "Kigali", 155, "scheduled", "Fish & cold cargo", 1800),
            ("HX-1005", "Kigali", "Rwamagana", 55, "completed", "Office supplies", 900),
            ("HX-1006", "Huye", "Kigali", 135, "completed", "Coffee bags", 2500),
            ("HX-1007", "Kigali", "Bugesera", 40, "in_progress", "Passenger shuttle", 0),
            ("HX-1008", "Musanze", "Kigali", 95, "scheduled", "Dairy products", 1600),
            ("HX-1009", "Kigali", "Nyamata", 35, "completed", "Building supplies", 2200),
            ("HX-1010", "Kigali", "Rubavu", 160, "cancelled", "General cargo", 1500),
        ]
        trips = []
        for i, (code, origin, dest, dist, status, cargo, weight) in enumerate(routes):
            t = Trip(
                trip_code=code,
                vehicle_id=vehicles[i % len(vehicles)].id,
                driver_id=drivers[i % len(drivers)].id,
                origin=origin, destination=dest,
                cargo_description=cargo,
                cargo_weight_kg=weight or None,
                status=status,
                scheduled_start=datetime.utcnow() - timedelta(days=8 - i, hours=i),
                distance_km=dist,
                fuel_used_liters=round(dist / 7.5, 1) if status == "completed" else None,
                notes="Demo trip for Horizon Express fleet portal." if status != "cancelled" else "Cancelled due to weather.",
                created_by=admin.id,
            )
            if status in ("completed", "in_progress"):
                t.actual_start = datetime.utcnow() - timedelta(days=7 - i, hours=2)
            if status == "completed":
                t.actual_end = datetime.utcnow() - timedelta(days=6 - i)
            db.session.add(t)
            trips.append(t)
        db.session.flush()

        # Maintenance records
        maint_types = [
            ("routine", "Full routine service — oil, filters, brakes"),
            ("oil_change", "Engine oil and filter change"),
            ("tire", "Tire replacement and wheel alignment"),
            ("inspection", "Annual roadworthiness inspection"),
            ("repair", "Alternator repair and battery check"),
            ("routine", "Scheduled 10,000 km service"),
        ]
        providers = ["Kigali Auto Service", "Rwanda Motors Ltd", "Gazelle Garage", "AutoHub Kigali"]
        for i, v in enumerate(vehicles[:6]):
            mtype, desc = maint_types[i]
            m = MaintenanceRecord(
                vehicle_id=v.id,
                maintenance_type=mtype,
                description=desc,
                cost_rwf=120000 + i * 45000,
                odometer_at_service=float(v.odometer_km) - 200,
                service_date=date.today() - timedelta(days=20 + i * 12),
                next_service_date=date.today() + timedelta(days=90 - i * 10),
                service_provider=providers[i % len(providers)],
                status="completed" if i < 5 else "scheduled",
                created_by=admin.id,
            )
            db.session.add(m)

        # One open / in-progress maintenance for the bus in maintenance status
        db.session.add(MaintenanceRecord(
            vehicle_id=vehicles[5].id,
            maintenance_type="repair",
            description="Gearbox inspection and clutch replacement",
            cost_rwf=450000,
            odometer_at_service=float(vehicles[5].odometer_km),
            service_date=date.today(),
            service_provider="Kigali Auto Service",
            status="in_progress",
            created_by=admin.id,
        ))

        # Fuel logs
        stations = ["Total Energies", "Shell Kigali", "SP Rwanda", "Kobil Station"]
        for i, v in enumerate(vehicles):
            for j in range(4):
                liters = 55 + j * 8 + (i % 3) * 5
                fl = FuelLog(
                    vehicle_id=v.id,
                    driver_id=drivers[i % len(drivers)].id,
                    liters=liters,
                    cost_rwf=liters * 1450,
                    odometer_km=float(v.odometer_km) - (4 - j) * 420,
                    fuel_station=stations[(i + j) % len(stations)],
                    location=v.current_location,
                    logged_at=datetime.utcnow() - timedelta(days=25 - j * 5 - i),
                    created_by=managers[i % len(managers)].id,
                )
                db.session.add(fl)

        # GPS trail samples
        rwanda_coords = [
            (-1.9403, 29.8739, "Kigali Gasabo"),
            (-1.9536, 30.0605, "Kigali Nyarugenge"),
            (-1.6853, 29.2564, "Gisenyi"),
            (-2.5963, 29.7394, "Huye"),
            (-1.5084, 29.6326, "Musanze"),
            (-1.9486, 30.0986, "Remera"),
        ]
        for i, v in enumerate(vehicles):
            for j, (lat, lng, _label) in enumerate(rwanda_coords[:4]):
                g = GPSLog(
                    vehicle_id=v.id,
                    trip_id=trips[2].id if v.status == "on_trip" and j == 0 else None,
                    latitude=lat + i * 0.008,
                    longitude=lng + i * 0.008,
                    speed_kmh=45 + j * 12 + (i % 5),
                    heading=90 + j * 20,
                    recorded_at=datetime.utcnow() - timedelta(hours=j * 3 + i),
                )
                db.session.add(g)

        # Starter alerts (AI engine will add more)
        sample_alerts = [
            ("fuel", "medium", "Low fuel: RAB 606F", "Fuel level is below 25%. Refuel before the next trip.", vehicles[5].id, drivers[5].id, None),
            ("insurance", "high", "Insurance expiring soon: RAB 606F", "Vehicle insurance expires within 30 days. Renew to stay compliant.", vehicles[5].id, None, None),
            ("license", "high", "Driver license expiring: Sarah Nirere", "License expires soon. Update records after renewal.", None, drivers[5].id, None),
            ("maintenance", "medium", "Service due: RAB 505E", "Vehicle is approaching its next service interval.", vehicles[4].id, drivers[2].id, trips[2].id),
            ("system", "low", "Welcome to Horizon Express", "Demo fleet data is loaded. Explore vehicles, trips, tracking, and AI insights.", None, None, None),
        ]
        for alert_type, severity, title, message, vid, did, tid in sample_alerts:
            db.session.add(Alert(
                alert_type=alert_type,
                severity=severity,
                title=title,
                message=message,
                vehicle_id=vid,
                driver_id=did,
                trip_id=tid,
                is_read=False,
                is_resolved=False,
            ))

        db.session.commit()
        generate_all_insights()

        print("Database seeded successfully with predefined demo data!")
        print()
        print("  Vehicles:     ", Vehicle.query.count())
        print("  Drivers:      ", Driver.query.count())
        print("  Trips:        ", Trip.query.count())
        print("  Fuel logs:    ", FuelLog.query.count())
        print("  Maintenance:  ", MaintenanceRecord.query.count())
        print("  GPS logs:     ", GPSLog.query.count())
        print("  Alerts:       ", Alert.query.count())
        print("  AI insights:  ", AIInsight.query.count())
        print()
        print("Login credentials:")
        print("  Admin:          admin / admin")
        print("  Fleet manager:  jpierre / password123")
        print("  Driver:         pniyonzima / password123")


if __name__ == "__main__":
    force = "--force" in sys.argv or "-f" in sys.argv
    seed(force=force)
