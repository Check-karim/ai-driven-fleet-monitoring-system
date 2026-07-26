"""Ensure default database records and schema compatibility on startup."""

from sqlalchemy import text

from app.extensions import db
from app.models.user import User


def ensure_role_enum():
    """Widen users.role ENUM to include 'driver' on existing MySQL databases."""
    try:
        db.session.execute(
            text(
                "ALTER TABLE users MODIFY COLUMN role "
                "ENUM('admin', 'user', 'driver') NOT NULL DEFAULT 'user'"
            )
        )
        db.session.commit()
    except Exception:
        db.session.rollback()


def ensure_default_admin():
    """Create the default admin account if it does not exist.

    Credentials are predefined and must remain: admin / admin
    """
    admin = User.query.filter_by(username="admin").first()
    if admin:
        if admin.role != "admin":
            admin.role = "admin"
            db.session.commit()
        return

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
    db.session.commit()
