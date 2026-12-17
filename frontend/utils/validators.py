"""Form validation helpers shared by authentication pages."""


def validate_signup(name, email, password, confirm_password):
    if not name or not email or not password or not confirm_password:
        return "required"
    if password != confirm_password:
        return "password_mismatch"
    if len(password) < 8:
        return "password_short"
    return None


def has_login_credentials(email, password):
    return bool(email.strip() and password)
