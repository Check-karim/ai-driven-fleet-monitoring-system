from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from datetime import datetime
from app.extensions import db
from app.models.alert import Alert
from app.utils.access import scoped_alert_query
from app.utils.decorators import log_activity

alerts_bp = Blueprint("alerts", __name__)


def _alert_or_404(alert_id):
    return scoped_alert_query().filter_by(id=alert_id).first_or_404()


@alerts_bp.route("/")
@login_required
def index():
    severity_filter = request.args.get("severity", "")
    q = scoped_alert_query()
    if request.args.get("resolved") == "1":
        q = q.filter_by(is_resolved=True)
    else:
        q = q.filter_by(is_resolved=False)
    if severity_filter:
        q = q.filter_by(severity=severity_filter)
    alerts = q.order_by(Alert.created_at.desc()).all()
    return render_template("alerts/index.html", alerts=alerts, severity_filter=severity_filter)


@alerts_bp.route("/<int:alert_id>/read", methods=["POST"])
@login_required
def mark_read(alert_id):
    alert = _alert_or_404(alert_id)
    alert.is_read = True
    db.session.commit()
    return redirect(url_for("alerts.index"))


@alerts_bp.route("/<int:alert_id>/resolve", methods=["POST"])
@login_required
def resolve(alert_id):
    alert = _alert_or_404(alert_id)
    alert.is_resolved = True
    alert.is_read = True
    alert.resolved_at = datetime.utcnow()
    alert.resolved_by = current_user.id
    db.session.commit()
    log_activity("resolve_alert", "alert", alert.id)
    flash("Alert resolved.", "success")
    return redirect(url_for("alerts.index"))


@alerts_bp.route("/mark-all-read", methods=["POST"])
@login_required
def mark_all_read():
    ids = [a.id for a in scoped_alert_query().filter_by(is_read=False).all()]
    if ids:
        Alert.query.filter(Alert.id.in_(ids)).update({"is_read": True}, synchronize_session=False)
        db.session.commit()
    flash("All alerts marked as read.", "info")
    return redirect(url_for("alerts.index"))
