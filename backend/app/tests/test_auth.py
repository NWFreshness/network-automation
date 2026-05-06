from sqlmodel import Session

from app.core.security import hash_password, verify_password
from app.models.user import AppUser
from app.services.auth_service import create_access_token, create_user, authenticate_user


def test_hash_password_verifies_plaintext_password() -> None:
    password_hash = hash_password("correct-horse")
    assert password_hash != "correct-horse"
    assert verify_password("correct-horse", password_hash)
    assert not verify_password("wrong-password", password_hash)


def test_create_and_authenticate_user(session: Session) -> None:
    user = create_user(session, username="alice", password="secret123")
    assert user.id is not None
    assert user.username == "alice"
    assert user.password_hash != "secret123"

    authenticated = authenticate_user(session, username="alice", password="secret123")
    assert authenticated is not None
    assert authenticated.username == "alice"


def test_authenticate_user_rejects_bad_password(session: Session) -> None:
    create_user(session, username="bob", password="secret123")
    assert authenticate_user(session, username="bob", password="bad") is None


def test_create_access_token_returns_jwt() -> None:
    token = create_access_token(AppUser(id=1, username="alice", password_hash="hash"))
    assert token.count(".") == 2
