"""PDF and Excel report generation — admin only."""

import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side


def _header_style():
    return ParagraphStyle(
        "CustomTitle",
        parent=getSampleStyleSheet()["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#1a365d"),
        spaceAfter=12,
    )


def _subtitle_style():
    return ParagraphStyle(
        "Subtitle",
        parent=getSampleStyleSheet()["Normal"],
        fontSize=10,
        textColor=colors.grey,
        spaceAfter=20,
    )


def generate_fleet_pdf(vehicles, trips, maintenance, fuel_logs):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("Horizon Express Ltd — Fleet Report", _header_style()))
    elements.append(Paragraph(
        f"Kigali, Rwanda | Generated: {datetime.now().strftime('%d %b %Y %H:%M')}",
        _subtitle_style(),
    ))

    # Summary
    summary_data = [
        ["Metric", "Value"],
        ["Total Vehicles", str(len(vehicles))],
        ["Active Vehicles", str(sum(1 for v in vehicles if v.status == "active"))],
        ["Total Trips", str(len(trips))],
        ["Completed Trips", str(sum(1 for t in trips if t.status == "completed"))],
        ["Maintenance Records", str(len(maintenance))],
        ["Fuel Logs", str(len(fuel_logs))],
    ]
    summary_table = Table(summary_data, colWidths=[8 * cm, 6 * cm])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2b6cb0")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7fafc")]),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(Paragraph("Fleet Summary", styles["Heading2"]))
    elements.append(summary_table)
    elements.append(Spacer(1, 20))

    # Vehicles table
    veh_data = [["Plate", "Make/Model", "Type", "Status", "Odometer (km)", "Fuel %"]]
    for v in vehicles:
        veh_data.append([
            v.plate_number,
            f"{v.make} {v.model}",
            v.vehicle_type,
            v.status,
            f"{float(v.odometer_km or 0):,.0f}",
            f"{float(v.fuel_level_pct or 0):.0f}%",
        ])
    veh_table = Table(veh_data, repeatRows=1)
    veh_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2b6cb0")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7fafc")]),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(Paragraph("Vehicle Inventory", styles["Heading2"]))
    elements.append(veh_table)

    doc.build(elements)
    buffer.seek(0)
    return buffer


def generate_trips_pdf(trips):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), topMargin=1.5 * cm)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("Horizon Express Ltd — Trips Report", _header_style()))
    elements.append(Paragraph(
        f"Generated: {datetime.now().strftime('%d %b %Y %H:%M')}",
        _subtitle_style(),
    ))

    data = [["Code", "Origin", "Destination", "Status", "Distance (km)", "Driver", "Vehicle"]]
    for t in trips:
        data.append([
            t.trip_code,
            t.origin[:25],
            t.destination[:25],
            t.status,
            f"{float(t.distance_km or 0):,.1f}",
            t.driver.name if t.driver else "—",
            t.vehicle.plate_number if t.vehicle else "—",
        ])

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2b6cb0")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f7fafc")]),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer


def generate_fleet_excel(vehicles, trips, maintenance, fuel_logs, alerts):
    wb = Workbook()

    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="2B6CB0", end_color="2B6CB0", fill_type="solid")
    thin_border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin"),
    )

    def style_header(ws, row=1):
        for cell in ws[row]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")
            cell.border = thin_border

    # Vehicles sheet
    ws = wb.active
    ws.title = "Vehicles"
    ws.append(["Plate Number", "Make", "Model", "Year", "Type", "Fuel", "Status", "Odometer (km)", "Fuel %", "Location"])
    style_header(ws)
    for v in vehicles:
        ws.append([
            v.plate_number, v.make, v.model, v.year, v.vehicle_type,
            v.fuel_type, v.status, float(v.odometer_km or 0),
            float(v.fuel_level_pct or 0), v.current_location or "",
        ])

    # Trips sheet
    ws2 = wb.create_sheet("Trips")
    ws2.append(["Trip Code", "Origin", "Destination", "Status", "Distance (km)", "Fuel (L)", "Driver", "Vehicle", "Scheduled"])
    style_header(ws2)
    for t in trips:
        ws2.append([
            t.trip_code, t.origin, t.destination, t.status,
            float(t.distance_km or 0), float(t.fuel_used_liters or 0),
            t.driver.name if t.driver else "", t.vehicle.plate_number if t.vehicle else "",
            t.scheduled_start.strftime("%Y-%m-%d %H:%M") if t.scheduled_start else "",
        ])

    # Maintenance sheet
    ws3 = wb.create_sheet("Maintenance")
    ws3.append(["Vehicle", "Type", "Description", "Cost (RWF)", "Service Date", "Status", "Provider"])
    style_header(ws3)
    for m in maintenance:
        ws3.append([
            m.vehicle.plate_number if m.vehicle else "",
            m.maintenance_type, m.description[:80],
            float(m.cost_rwf or 0),
            m.service_date.strftime("%Y-%m-%d") if m.service_date else "",
            m.status, m.service_provider or "",
        ])

    # Fuel sheet
    ws4 = wb.create_sheet("Fuel Logs")
    ws4.append(["Vehicle", "Liters", "Cost (RWF)", "Odometer (km)", "Station", "Date"])
    style_header(ws4)
    for f in fuel_logs:
        ws4.append([
            f.vehicle.plate_number if f.vehicle else "",
            float(f.liters), float(f.cost_rwf),
            float(f.odometer_km), f.fuel_station or "",
            f.logged_at.strftime("%Y-%m-%d %H:%M") if f.logged_at else "",
        ])

    # Alerts sheet
    ws5 = wb.create_sheet("Alerts")
    ws5.append(["Type", "Severity", "Title", "Message", "Resolved", "Created"])
    style_header(ws5)
    for a in alerts:
        ws5.append([
            a.alert_type, a.severity, a.title, a.message[:100],
            "Yes" if a.is_resolved else "No",
            a.created_at.strftime("%Y-%m-%d %H:%M") if a.created_at else "",
        ])

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
