"""AI-driven fleet analytics and predictive insights."""

from datetime import date, datetime, timedelta
from decimal import Decimal
from app.extensions import db
from app.models.vehicle import Vehicle
from app.models.driver import Driver
from app.models.trip import Trip
from app.models.fuel import FuelLog
from app.models.maintenance import MaintenanceRecord
from app.models.alert import Alert
from app.models.ai_insight import AIInsight


SERVICE_INTERVAL_KM = Decimal("10000")
LOW_FUEL_THRESHOLD = Decimal("20")
LICENSE_WARNING_DAYS = 30
INSURANCE_WARNING_DAYS = 30


def generate_all_insights():
    """Run all AI analysis modules and persist insights."""
    AIInsight.query.delete()
    db.session.commit()

    _predict_maintenance()
    _detect_fuel_anomalies()
    _analyze_driver_behavior()
    _compute_fleet_health()
    _suggest_route_optimizations()
    _identify_cost_savings()
    _generate_system_alerts()
    db.session.commit()


def _predict_maintenance():
    vehicles = Vehicle.query.filter(Vehicle.status != "inactive").all()
    for v in vehicles:
        odometer = Decimal(str(v.odometer_km or 0))
        next_svc = Decimal(str(v.next_service_km or 0))
        if next_svc and odometer >= next_svc - Decimal("500"):
            km_remaining = max(next_svc - odometer, Decimal("0"))
            confidence = min(95, 70 + float((odometer / next_svc) * 25)) if next_svc else 75
            insight = AIInsight(
                insight_type="maintenance_prediction",
                title=f"Service due soon: {v.plate_number}",
                description=(
                    f"Vehicle {v.plate_number} ({v.make} {v.model}) is approaching its "
                    f"next service interval. Approximately {km_remaining:.0f} km remaining."
                ),
                confidence_score=confidence,
                impact_level="high" if km_remaining < 200 else "medium",
                vehicle_id=v.id,
                recommendation=(
                    "Schedule preventive maintenance at an authorized service center in Kigali "
                    "to avoid breakdowns on long-haul routes."
                ),
            )
            db.session.add(insight)

        if v.last_service_date:
            days_since = (date.today() - v.last_service_date).days
            if days_since > 180:
                insight = AIInsight(
                    insight_type="maintenance_prediction",
                    title=f"Overdue inspection: {v.plate_number}",
                    description=f"No service recorded for {days_since} days on {v.plate_number}.",
                    confidence_score=82,
                    impact_level="medium",
                    vehicle_id=v.id,
                    recommendation="Book a full vehicle inspection within the next 7 days.",
                )
                db.session.add(insight)


def _detect_fuel_anomalies():
    vehicles = Vehicle.query.all()
    for v in vehicles:
        logs = FuelLog.query.filter_by(vehicle_id=v.id).order_by(FuelLog.logged_at.desc()).limit(5).all()
        if len(logs) < 2:
            continue

        efficiencies = []
        for i in range(len(logs) - 1):
            dist = float(logs[i].odometer_km) - float(logs[i + 1].odometer_km)
            if dist > 0:
                efficiencies.append(dist / float(logs[i].liters))

        if len(efficiencies) < 2:
            continue

        avg_eff = sum(efficiencies) / len(efficiencies)
        latest_eff = efficiencies[0]
        if latest_eff < avg_eff * 0.75:
            drop_pct = ((avg_eff - latest_eff) / avg_eff) * 100
            insight = AIInsight(
                insight_type="fuel_anomaly",
                title=f"Fuel efficiency drop: {v.plate_number}",
                description=(
                    f"Recent fuel consumption on {v.plate_number} is {drop_pct:.1f}% worse than "
                    f"its 5-fill average ({latest_eff:.2f} vs {avg_eff:.2f} km/L)."
                ),
                confidence_score=min(90, 60 + drop_pct),
                impact_level="high" if drop_pct > 25 else "medium",
                vehicle_id=v.id,
                recommendation=(
                    "Check tire pressure, engine filters, and driving patterns. "
                    "Consider a diagnostic scan at your nearest service station."
                ),
            )
            db.session.add(insight)

        fuel_level = Decimal(str(v.fuel_level_pct or 100))
        if fuel_level < LOW_FUEL_THRESHOLD:
            insight = AIInsight(
                insight_type="fuel_anomaly",
                title=f"Low fuel warning: {v.plate_number}",
                description=f"Fuel level at {fuel_level}% — refuel before next trip.",
                confidence_score=98,
                impact_level="high",
                vehicle_id=v.id,
                recommendation="Refuel at the nearest station along the Kigali-Gisenyi corridor.",
            )
            db.session.add(insight)


def _analyze_driver_behavior():
    drivers = Driver.query.all()
    for d in drivers:
        trips = Trip.query.filter_by(driver_id=d.id, status="completed").all()
        if not trips:
            continue

        ratings = float(d.rating or 5)
        if ratings < 4.0:
            insight = AIInsight(
                insight_type="driver_behavior",
                title=f"Driver performance review: {d.name}",
                description=(
                    f"Driver {d.name} has a rating of {ratings:.1f}/5.0 based on "
                    f"{d.total_trips} completed trips."
                ),
                confidence_score=78,
                impact_level="medium",
                driver_id=d.id,
                recommendation="Schedule a safety refresher and eco-driving training session.",
            )
            db.session.add(insight)

        days_to_expiry = (d.license_expiry - date.today()).days
        if days_to_expiry <= LICENSE_WARNING_DAYS:
            insight = AIInsight(
                insight_type="driver_behavior",
                title=f"License expiring: {d.name}",
                description=f"Driver license expires in {days_to_expiry} days ({d.license_number}).",
                confidence_score=99,
                impact_level="high" if days_to_expiry < 7 else "medium",
                driver_id=d.id,
                recommendation="Renew license at Rwanda National Police traffic department.",
            )
            db.session.add(insight)


def _compute_fleet_health():
    vehicles = Vehicle.query.all()
    if not vehicles:
        return

    active = sum(1 for v in vehicles if v.status == "active")
    on_trip = sum(1 for v in vehicles if v.status == "on_trip")
    maintenance = sum(1 for v in vehicles if v.status == "maintenance")
    total = len(vehicles)

    health_score = ((active + on_trip) / total) * 100 if total else 0
    health_score -= maintenance * 10

    impact = "low"
    if health_score < 60:
        impact = "high"
    elif health_score < 80:
        impact = "medium"

    insight = AIInsight(
        insight_type="fleet_health",
        title=f"Fleet health score: {health_score:.0f}%",
        description=(
            f"Horizon Express fleet status: {active} active, {on_trip} on trip, "
            f"{maintenance} in maintenance out of {total} vehicles."
        ),
        confidence_score=92,
        impact_level=impact,
        recommendation=(
            "Maintain at least 85% fleet availability for optimal delivery capacity "
            "across Rwanda and the East Africa corridor."
        ),
    )
    db.session.add(insight)


def _suggest_route_optimizations():
    active_trips = Trip.query.filter_by(status="in_progress").all()
    for t in active_trips:
        if t.distance_km and float(t.distance_km) > 300:
            insight = AIInsight(
                insight_type="route_optimization",
                title=f"Long-haul route: {t.trip_code}",
                description=(
                    f"Trip {t.trip_code} from {t.origin} to {t.destination} "
                    f"covers {t.distance_km} km. Consider rest stops every 150 km."
                ),
                confidence_score=85,
                impact_level="medium",
                vehicle_id=t.vehicle_id,
                recommendation=(
                    "Use the Kigali-Rubavu highway with planned stops at Nyabihu. "
                    "Estimated fuel saving: 8-12% with optimized cruising speed."
                ),
            )
            db.session.add(insight)


def _identify_cost_savings():
    records = MaintenanceRecord.query.filter(
        MaintenanceRecord.service_date >= date.today() - timedelta(days=90)
    ).all()
    total_cost = sum(float(r.cost_rwf or 0) for r in records)
    if total_cost > 500000:
        insight = AIInsight(
            insight_type="cost_saving",
            title="Maintenance cost review",
            description=(
                f"Maintenance spend in the last 90 days: RWF {total_cost:,.0f}. "
                "Preventive maintenance could reduce reactive repair costs."
            ),
            confidence_score=80,
            impact_level="medium",
            recommendation=(
                "Implement a quarterly preventive maintenance schedule "
                "to reduce emergency repair costs by an estimated 20-30%."
            ),
        )
        db.session.add(insight)


def _generate_system_alerts():
    vehicles = Vehicle.query.all()
    for v in vehicles:
        if v.insurance_expiry:
            days = (v.insurance_expiry - date.today()).days
            if 0 < days <= INSURANCE_WARNING_DAYS:
                existing = Alert.query.filter_by(
                    vehicle_id=v.id, alert_type="insurance", is_resolved=False
                ).first()
                if not existing:
                    alert = Alert(
                        alert_type="insurance",
                        severity="high" if days < 14 else "medium",
                        title=f"Insurance expiring: {v.plate_number}",
                        message=f"Vehicle insurance expires in {days} days.",
                        vehicle_id=v.id,
                    )
                    db.session.add(alert)

        if v.registration_expiry:
            days = (v.registration_expiry - date.today()).days
            if 0 < days <= INSURANCE_WARNING_DAYS:
                existing = Alert.query.filter_by(
                    vehicle_id=v.id, alert_type="system", is_resolved=False
                ).first()
                if not existing:
                    alert = Alert(
                        alert_type="system",
                        severity="medium",
                        title=f"Registration expiring: {v.plate_number}",
                        message=f"Vehicle registration expires in {days} days.",
                        vehicle_id=v.id,
                    )
                    db.session.add(alert)

    insights = AIInsight.query.filter(
        AIInsight.impact_level == "high",
        AIInsight.insight_type == "maintenance_prediction",
    ).all()
    for ins in insights:
        existing = Alert.query.filter_by(
            vehicle_id=ins.vehicle_id, alert_type="ai_prediction", is_resolved=False
        ).first()
        if not existing and ins.vehicle_id:
            alert = Alert(
                alert_type="ai_prediction",
                severity="high",
                title=ins.title,
                message=ins.description,
                vehicle_id=ins.vehicle_id,
            )
            db.session.add(alert)

    # License expiry alerts for drivers (so they receive them in the portal)
    for d in Driver.query.all():
        days = (d.license_expiry - date.today()).days
        if 0 < days <= LICENSE_WARNING_DAYS:
            existing = Alert.query.filter_by(
                driver_id=d.id, alert_type="license", is_resolved=False
            ).first()
            if not existing:
                alert = Alert(
                    alert_type="license",
                    severity="high" if days < 7 else "medium",
                    title=f"License expiring: {d.name}",
                    message=f"Your driver license expires in {days} days ({d.license_number}).",
                    driver_id=d.id,
                )
                db.session.add(alert)
