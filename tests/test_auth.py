# tests/test_auth.py
from server.auth import get_password_hash, verify_password, create_access_token
from jose import jwt
from server.config import SECRET_KEY, ALGORITHM


def test_hash_and_verify():
    h = get_password_hash("secret123")
    assert h != "secret123"
    assert verify_password("secret123", h) is True
    assert verify_password("wrong", h) is False


def test_jwt_token():
    token = create_access_token({"sub": "admin"})
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["sub"] == "admin"
