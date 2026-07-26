"""Shared form field validation helpers."""
import re

NAME_RE = re.compile(r"^[A-Za-z][A-Za-z\s]*$")
USERNAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
PHONE_RE = re.compile(r"^\+?[0-9]+$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_full_name(value):
    """Letters and spaces only; must start with a letter."""
    name = (value or "").strip()
    if not name:
        return "Full name is required."
    if len(name) < 2:
        return "Full name must be at least 2 characters."
    if len(name) > 100:
        return "Full name must be at most 100 characters."
    if not NAME_RE.match(name):
        return "Full name may only contain letters and spaces."
    return None


def validate_username(value, *, required=True):
    """No spaces; must start with a letter; letters, digits, underscore only."""
    username = (value or "").strip().lower()
    if not username:
        return "Username is required." if required else None
    if len(username) < 3:
        return "Username must be at least 3 characters."
    if len(username) > 50:
        return "Username must be at most 50 characters."
    if username[0].isdigit():
        return "Username cannot start with a number."
    if " " in username:
        return "Username cannot contain spaces."
    if not USERNAME_RE.match(username):
        return "Username may only contain letters, numbers, and underscores."
    if username == "admin":
        return "This username is reserved."
    return None


def validate_phone(value, *, required=False):
    """Digits and an optional leading + only."""
    phone = (value or "").strip()
    if not phone:
        return "Phone number is required." if required else None
    if len(phone) > 20:
        return "Phone number must be at most 20 characters."
    if not PHONE_RE.match(phone):
        return "Phone number may only contain digits and an optional leading +."
    digits = phone.lstrip("+")
    if len(digits) < 9:
        return "Phone number must contain at least 9 digits."
    return None


def validate_email(value):
    email = (value or "").strip().lower()
    if not email:
        return "A valid email address is required."
    if len(email) > 120:
        return "Email must be at most 120 characters."
    if not EMAIL_RE.match(email):
        return "A valid email address is required."
    return None


def validate_password(password, confirm=None, *, required=True, min_length=6):
    if not password:
        return "Password is required." if required else None
    if len(password) < min_length:
        return f"Password must be at least {min_length} characters."
    if confirm is not None and password != confirm:
        return "Passwords do not match."
    return None
