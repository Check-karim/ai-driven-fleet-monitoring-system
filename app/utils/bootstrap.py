"""Ensure default database records exist on startup."""

from app.extensions import db
from app.models.user import User


def ensure_default_admin():
    """Create the default admin account if it does not exist."""
    admin = User.query.filter_by(username="admin").first()
    if admin:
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
