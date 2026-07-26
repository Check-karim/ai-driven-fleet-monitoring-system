import os
from flask import Flask
from flask_login import LoginManager
from dotenv import load_dotenv

load_dotenv()

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message_category = "warning"


def create_app():
    app = Flask(__name__)
    app.config.from_object("app.config.Config")

    from app.extensions import db
    db.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        db.create_all()
        from app.utils.bootstrap import ensure_default_admin, ensure_role_enum
        ensure_role_enum()
        ensure_default_admin()

    from app.models.user import User
    from app.routes.public import public_bp
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.vehicles import vehicles_bp
    from app.routes.drivers import drivers_bp
    from app.routes.trips import trips_bp
    from app.routes.maintenance import maintenance_bp
    from app.routes.fuel import fuel_bp
    from app.routes.alerts import alerts_bp
    from app.routes.ai import ai_bp
    from app.routes.reports import reports_bp
    from app.routes.users import users_bp
    from app.routes.tracking import tracking_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(vehicles_bp, url_prefix="/vehicles")
    app.register_blueprint(drivers_bp, url_prefix="/drivers")
    app.register_blueprint(trips_bp, url_prefix="/trips")
    app.register_blueprint(maintenance_bp, url_prefix="/maintenance")
    app.register_blueprint(fuel_bp, url_prefix="/fuel")
    app.register_blueprint(alerts_bp, url_prefix="/alerts")
    app.register_blueprint(ai_bp, url_prefix="/ai-insights")
    app.register_blueprint(reports_bp, url_prefix="/reports")
    app.register_blueprint(users_bp, url_prefix="/users")
    app.register_blueprint(tracking_bp, url_prefix="/tracking")

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.context_processor
    def inject_globals():
        from flask_login import current_user
        from app.utils.access import scoped_alert_query
        unread = 0
        if current_user.is_authenticated:
            unread = scoped_alert_query().filter_by(is_read=False, is_resolved=False).count()
        return {
            "company_name": "Horizon Express Ltd",
            "company_location": "Kigali, Rwanda",
            "unread_alerts": unread,
        }

    return app
