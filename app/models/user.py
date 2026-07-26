from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.Enum("admin", "user", "driver"), nullable=False, default="user")
    phone = db.Column(db.String(20))
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    assigned_vehicles = db.relationship("Vehicle", backref="assigned_user", lazy="dynamic")
    driver_profile = db.relationship("Driver", backref="user", uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == "admin"

    @property
    def is_driver(self):
        return self.role == "driver"

    @property
    def is_manager(self):
        """Fleet manager role (non-admin staff who oversee assigned vehicles)."""
        return self.role == "user"

    @property
    def role_label(self):
        return {"admin": "Administrator", "user": "Fleet Manager", "driver": "Driver"}.get(
            self.role, self.role
        )

    def __repr__(self):
        return f"<User {self.username}>"
