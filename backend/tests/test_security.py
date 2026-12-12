"""Unit tests for password hashing and token decoding."""
from app.security import create_access_token, decode_access_token, hash_password, verify_password


def test_password_hash_verifies_correct_password_only():
    stored = hash_password("correct-horse")

    assert verify_password("correct-horse", stored)
    assert not verify_password("wrong-horse", stored)


def test_same_password_gets_different_salts():
    assert hash_password("same") != hash_password("same")


def test_malformed_stored_hash_never_verifies():
    assert not verify_password("anything", "not-a-hash")


def test_token_round_trips_user_id():
    assert decode_access_token(create_access_token(42)) == 42


def test_tampered_token_is_rejected():
    token = create_access_token(42)

    assert decode_access_token(token[:-2] + "xx") is None
