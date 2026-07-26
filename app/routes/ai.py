from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.ai_insight import AIInsight
from app.services.ai_engine import generate_all_insights
from app.utils.decorators import admin_required, manager_required, log_activity

ai_bp = Blueprint("ai", __name__)


@ai_bp.route("/")
@login_required
@manager_required
def index():
    type_filter = request.args.get("type", "")
    q = AIInsight.query
    if type_filter:
        q = q.filter_by(insight_type=type_filter)
    insights = q.order_by(AIInsight.generated_at.desc()).all()
    return render_template("ai/index.html", insights=insights, type_filter=type_filter)


@ai_bp.route("/generate", methods=["POST"])
@login_required
@admin_required
def generate():
    generate_all_insights()
    log_activity("generate_ai_insights")
    flash("AI insights regenerated successfully.", "success")
    return redirect(url_for("ai.index"))


@ai_bp.route("/<int:insight_id>/action", methods=["POST"])
@login_required
@manager_required
def mark_actioned(insight_id):
    insight = AIInsight.query.get_or_404(insight_id)
    insight.is_actioned = True
    db.session.commit()
    log_activity("action_ai_insight", "ai_insight", insight.id)
    flash("Insight marked as actioned.", "success")
    return redirect(url_for("ai.index"))
