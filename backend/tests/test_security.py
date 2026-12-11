import pytest
from app.core.security import hash_password, verify_password, create_access_token, decode_token


def test_hash_password_is_not_plaintext():
    hashed = hash_password("minha_senha")
    assert hashed != "minha_senha"
    assert len(hashed) > 20


def test_verify_password_correct():
    hashed = hash_password("secreta123")
    assert verify_password("secreta123", hashed) is True


def test_verify_password_wrong():
    hashed = hash_password("secreta123")
    assert verify_password("errada", hashed) is False


def test_create_and_decode_token():
    token = create_access_token(subject="42")
    payload = decode_token(token)
    assert payload["sub"] == "42"


def test_decode_token_returns_none_for_invalid():
    payload = decode_token("token.invalido.aqui")
    assert payload is None


def test_decode_token_returns_none_for_tampered():
    token = create_access_token(subject="99")
    tampered = token[:-4] + "XXXX"
    assert decode_token(tampered) is None
