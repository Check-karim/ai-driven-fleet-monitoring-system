"""Seed the database with sample data for Horizon Express Ltd."""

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
from app.services.ai_engine import generate_all_insights


def seed():
    app = create_app()
    with app.app_context():
        db.create_all()

        if User.query.filter_by(username="admin").first():
            print("Database already seeded. Skipping.")
            return

        # Admin user
        admin = User(
            username="admin",
            email="admin@horizonexpress.rw",
            full_name="System Administrator",
            role="admin",
            phone="+250788000001",
        )
        admin.set_password("admin")
        db.session.add(admin)

        # Normal users
        users_data = [
            ("jpierre", "Jean Pierre Uwimana", "jpierre@horizonexpress.rw", "+250788100001"),
            ("mclaire", "Marie Claire Mukamana", "mclaire@horizonexpress.rw", "+250788100002"),
            ("ehabimana", "Emmanuel Habimana", "ehabimana@horizonexpress.rw", "+250788100003"),
        ]
        users = []
        for username, name, email, phone in users_data:
            u = User(username=username, email=email, full_name=name, role="user", phone=phone)
            u.set_password("password123")
            db.session.add(u)
            users.append(u)
        db.session.flush()

        # Vehicles with Rwanda locations
        vehicles_data = [
            ("RAB 101A", "Isuzu", "NPR", 2022, "truck", -1.9536, 30.0605, "Kigali, Nyarugenge"),
            ("RAB 202B", "Toyota", "Hilux", 2023, "truck", -1.6853, 29.2564, "Gisenyi, Rubavu"),
            ("RAB 303C", "Mercedes", "Actros", 2021, "truck", -2.5963, 29.7394, "Huye, Southern Province"),
            ("RAB 404D", "Mitsubishi", "Canter", 2020, "van", -1.5084, 29.6326, "Musanze, Northern Province"),
            ("RAB 505E", "Scania", "R450", 2023, "truck", -1.9403, 29.8739, "Kigali, Gasabo"),
            ("RAB 606F", "Toyota", "Coaster", 2019, "bus", -2.0708, 30.1010, "Kigali, Kicukiro"),
        ]
        vehicles = []
        for i, (plate, make, model, year, vtype, lat, lng, loc) in enumerate(vehicles_data):
            v = Vehicle(
                plate_number=plate, make=make, model=model, year=year,
                vehicle_type=vtype, fuel_type="diesel",
                capacity_kg=5000 + i * 1000,
                status="active" if i < 4 else ("on_trip" if i == 4 else "maintenance"),
                current_lat=lat, current_lng=lng, current_location=loc,
                odometer_km=45000 + i * 12000,
                fuel_level_pct=85 - i * 10,
                last_service_date=date.today() - timedelta(days=60 + i * 20),
                next_service_km=45000 + i * 12000 + 10000,
                insurance_expiry=date.today() + timedelta(days=90 - i * 15),
                registration_expiry=date.today() + timedelta(days=180),
                assigned_user_id=users[i % len(users)].id,
            )
            db.session.add(v)
            vehicles.append(v)
        db.session.flush()

        # Drivers
        drivers_data = [
            ("DL-RW-2019-4521", "C", "Patrick Niyonzima"),
            ("DL-RW-2020-7834", "C,E", "Alice Uwase"),
            ("DL-RW-2018-2156", "D", "David Mugisha"),
            ("DL-RW-2021-9087", "C", "Grace Ingabire"),
        ]
        drivers = []
        for i, (lic, cat, name) in enumerate(drivers_data):
            d = Driver(
                user_id=users[i].id if i < len(users) else None,
                license_number=lic,
                license_expiry=date.today() + timedelta(days=200 - i * 40),
                license_category=cat,
                status="available" if i < 2 else ("on_trip" if i == 2 else "available"),
                rating=4.8 - i * 0.2,
                total_trips=45 + i * 15,
                emergency_contact=f"Contact {name.split()[0]}",
                emergency_phone=f"+25078820000{i}",
            )
            db.session.add(d)
            drivers.append(d)
        db.session.flush()

        # Trips
        routes = [
            ("Kigali", "Gisenyi", 155, "completed"),
            ("Kigali", "Huye", 135, "completed"),
            ("Kigali", "Musanze", 95, "in_progress"),
            ("Gisenyi", "Kigali", 155, "scheduled"),
            ("Kigali", "Rwamagana", 55, "completed"),
        ]
        for i, (origin, dest, dist, status) in enumerate(routes):
            t = Trip(
                trip_code=f"HX-{1000 + i}",
                vehicle_id=vehicles[i % len(vehicles)].id,
                driver_id=drivers[i % len(drivers)].id,
                origin=origin, destination=dest,
                cargo_description="General cargo",
                cargo_weight_kg=2000 + i * 500,
                status=status,
                scheduled_start=datetime.utcnow() - timedelta(days=5 - i),
                distance_km=dist,
                fuel_used_liters=dist / 8 if status == "completed" else None,
                created_by=admin.id,
            )
            if status in ("completed", "in_progress"):
                t.actual_start = datetime.utcnow() - timedelta(days=4 - i)
            if status == "completed":
                t.actual_end = datetime.utcnow() - timedelta(days=3 - i)
            db.session.add(t)

        # Maintenance
        for i, v in enumerate(vehicles[:4]):
            m = MaintenanceRecord(
                vehicle_id=v.id,
                maintenance_type=["routine", "oil_change", "tire", "inspection"][i],
                description=f"Scheduled {['routine service', 'oil change', 'tire replacement', 'annual inspection'][i]}",
                cost_rwf=150000 + i * 50000,
                odometer_at_service=float(v.odometer_km),
                service_date=date.today() - timedelta(days=30 + i * 15),
                service_provider="Kigali Auto Service",
                status="completed",
                created_by=admin.id,
            )
            db.session.add(m)

        # Fuel logs
        for i, v in enumerate(vehicles):
            for j in range(3):
                fl = FuelLog(
                    vehicle_id=v.id,
                    driver_id=drivers[i % len(drivers)].id,
                    liters=60 + j * 10,
                    cost_rwf=(60 + j * 10) * 1450,
                    odometer_km=float(v.odometer_km) - (3 - j) * 500,
                    fuel_station="Total Energies",
                    location=v.current_location,
                    logged_at=datetime.utcnow() - timedelta(days=20 - j * 5 - i),
                    created_by=users[i % len(users)].id,
                )
                db.session.add(fl)

        # GPS logs
        rwanda_coords = [
            (-1.9403, 29.8739), (-1.9536, 30.0605), (-1.6853, 29.2564),
            (-2.5963, 29.7394), (-1.5084, 29.6326),
        ]
        for i, v in enumerate(vehicles):
            for j, (lat, lng) in enumerate(rwanda_coords[:3]):
                g = GPSLog(
                    vehicle_id=v.id,
                    latitude=lat + i * 0.01,
                    longitude=lng + i * 0.01,
                    speed_kmh=60 + j * 10,
                    recorded_at=datetime.utcnow() - timedelta(hours=j * 2),
                )
                db.session.add(g)

        db.session.commit()
        generate_all_insights()
        print("Database seeded successfully!")
        print("  Admin login: admin / admin")
        print("  User login:  jpierre / password123")


if __name__ == "__main__":
    seed()
