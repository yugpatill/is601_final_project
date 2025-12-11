from app.models.user import User

def test_hash_password_changes_value():
    raw = "Password123!"
    hashed = User.hash_password(raw)
    assert hashed != raw
    assert isinstance(hashed, str)

def test_verify_password_success():
    raw = "TestPass123!"
    hashed = User.hash_password(raw)
    assert User.verify_password(raw, hashed) is True

def test_verify_password_failure():
    raw = "CorrectPass123!"
    hashed = User.hash_password(raw)
    assert User.verify_password("WrongPass999!", hashed) is False