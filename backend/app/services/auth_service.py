from sqlmodel import Session, select

from app.core.security import encode_token, hash_password, verify_password
from app.models.user import AppUser


def create_user(session: Session, username: str, password: str) -> AppUser:
    user = AppUser(username=username, password_hash=hash_password(password))
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def authenticate_user(session: Session, username: str, password: str) -> AppUser | None:
    user = session.exec(select(AppUser).where(AppUser.username == username)).first()
    if user is None:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_access_token(user: AppUser) -> str:
    return encode_token(str(user.id))
