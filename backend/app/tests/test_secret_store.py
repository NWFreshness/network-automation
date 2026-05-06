from sqlmodel import Session

from app.core.secret_store import decrypt_secret, encrypt_secret
from app.services.auth_service import create_user


def test_encrypt_secret_round_trips_value() -> None:
    encrypted = encrypt_secret("super-secret")
    assert encrypted != "super-secret"
    assert decrypt_secret(encrypted) == "super-secret"


def test_user_secret_fields_are_saved_encrypted(session: Session) -> None:
    user = create_user(session, username="alice", password="secret123")
    user.tacacs_username = "alice.tacacs"
    user.encrypted_tacacs_password = encrypt_secret("network-pass")
    session.add(user)
    session.commit()
    session.refresh(user)

    assert user.encrypted_tacacs_password != "network-pass"
    assert decrypt_secret(user.encrypted_tacacs_password or "") == "network-pass"
