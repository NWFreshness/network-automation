# Network Automation MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Windows-friendly local web app for managing Cisco IOS switch inventory, shared Netmiko scripts, AI-assisted script creation, live script execution, and persisted logs.

**Architecture:** The app uses a Python FastAPI backend with SQLite persistence and a React frontend served as a local browser UI. The backend owns authentication, Windows-protected secret storage, inventory, script validation/storage, AI provider calls, Netmiko orchestration, live event streaming, and result history.

**Tech Stack:** Python 3.12, FastAPI, SQLModel, Alembic, pytest, Netmiko, pywin32/DPAPI, httpx, Vite, React, TypeScript, Vitest, Testing Library, CSS modules/plain CSS.

---

## File Structure

Create this project structure:

```text
backend/
  app/
    __init__.py
    main.py
    api/
      __init__.py
      auth.py
      users.py
      secrets.py
      inventory.py
      scripts.py
      ai.py
      runs.py
    core/
      __init__.py
      config.py
      database.py
      security.py
      secret_store.py
    models/
      __init__.py
      user.py
      inventory.py
      script.py
      run.py
    schemas/
      __init__.py
      auth.py
      inventory.py
      script.py
      ai.py
      run.py
    services/
      __init__.py
      auth_service.py
      csv_inventory.py
      script_validator.py
      script_storage.py
      ai_providers.py
      run_events.py
      runner.py
    tests/
      conftest.py
      test_auth.py
      test_secret_store.py
      test_inventory.py
      test_csv_inventory.py
      test_script_validator.py
      test_ai_providers.py
      test_runner.py
  pyproject.toml
frontend/
  index.html
  package.json
  tsconfig.json
  vite.config.ts
  src/
    main.tsx
    App.tsx
    api/client.ts
    api/types.ts
    components/
      Layout.tsx
      Login.tsx
      Settings.tsx
      Inventory.tsx
      ScriptLibrary.tsx
      AiScriptCreator.tsx
      RunLauncher.tsx
      RunHistory.tsx
    styles.css
  tests/
    app.test.tsx
scripts/
  start-dev.ps1
  install-windows.ps1
README.md
```

## Task 1: Backend Project Scaffold

**Files:**
- Create: `backend/pyproject.toml`
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/core/config.py`
- Create: `backend/app/core/database.py`
- Create: `backend/app/tests/conftest.py`
- Create: `README.md`

- [x] **Step 1: Create backend package and dependency definition**

Create `backend/pyproject.toml`:

```toml
[project]
name = "network-automation-backend"
version = "0.1.0"
description = "Local network automation backend for Cisco IOS switches"
requires-python = ">=3.12"
dependencies = [
  "fastapi>=0.115.0",
  "uvicorn[standard]>=0.30.0",
  "sqlmodel>=0.0.22",
  "alembic>=1.13.0",
  "passlib[bcrypt]>=1.7.4",
  "python-jose[cryptography]>=3.3.0",
  "python-multipart>=0.0.9",
  "httpx>=0.27.0",
  "netmiko>=4.4.0",
  "pywin32>=306; platform_system == 'Windows'",
]

[project.optional-dependencies]
dev = [
  "pytest>=8.3.0",
  "pytest-asyncio>=0.24.0",
  "ruff>=0.6.0",
]

[tool.pytest.ini_options]
testpaths = ["app/tests"]
pythonpath = ["."]

[tool.ruff]
line-length = 100
target-version = "py312"
```

Create empty package markers:

```python
# backend/app/__init__.py
```

- [x] **Step 2: Add config and database primitives**

Create `backend/app/core/config.py`:

```python
from functools import lru_cache
from pathlib import Path
from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "Network Automation"
    database_url: str = "sqlite:///./network_automation.db"
    jwt_secret: str = "change-this-local-development-secret"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 480
    script_storage_dir: Path = Path("data/scripts")


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

Create `backend/app/core/database.py`:

```python
from collections.abc import Generator
from sqlmodel import Session, SQLModel, create_engine

from app.core.config import get_settings


engine = create_engine(
    get_settings().database_url,
    connect_args={"check_same_thread": False},
)


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
```

- [x] **Step 3: Add FastAPI app shell**

Create `backend/app/main.py`:

```python
from fastapi import FastAPI

from app.core.config import get_settings
from app.core.database import create_db_and_tables


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name)

    @app.on_event("startup")
    def on_startup() -> None:
        create_db_and_tables()

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
```

- [x] **Step 4: Add backend test fixture**

Create `backend/app/tests/conftest.py`:

```python
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(create_app()) as test_client:
        yield test_client
```

Create `README.md`:

```markdown
# Network Automation

Local Windows-friendly web app for Cisco IOS network automation with shared Netmiko scripts, per-user TACACS credentials, AI-assisted script creation, and persisted run logs.
```

- [x] **Step 5: Run scaffold check**

Run:

```bash
cd backend
uv run pytest -q
```

Expected: pytest starts successfully and reports no tests collected or all tests pass.

- [x] **Step 6: Commit scaffold**

```bash
git add backend README.md
git commit -m "chore: scaffold backend app"
```

## Task 2: Authentication And User Accounts

**Files:**
- Create: `backend/app/models/user.py`
- Create: `backend/app/schemas/auth.py`
- Create: `backend/app/core/security.py`
- Create: `backend/app/services/auth_service.py`
- Create: `backend/app/api/auth.py`
- Modify: `backend/app/main.py`
- Test: `backend/app/tests/test_auth.py`

- [x] **Step 1: Write failing auth tests**

Create `backend/app/tests/test_auth.py`:

```python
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
```

- [x] **Step 2: Update test fixture to use isolated SQLite**

Replace `backend/app/tests/conftest.py` with:

```python
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.core.database import get_session
from app.main import create_app


@pytest.fixture
def session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as test_session:
        yield test_session


@pytest.fixture
def client(session: Session) -> Generator[TestClient, None, None]:
    app = create_app()

    def override_session() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_session] = override_session
    with TestClient(app) as test_client:
        yield test_client
```

- [x] **Step 3: Run auth tests to verify failure**

Run:

```bash
cd backend
uv run pytest app/tests/test_auth.py -q
```

Expected: FAIL because auth models and services do not exist.

- [x] **Step 4: Add user model**

Create `backend/app/models/user.py`:

```python
from sqlmodel import Field, SQLModel


class AppUser(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    password_hash: str
    tacacs_username: str | None = None
    encrypted_tacacs_password: str | None = None
    selected_ai_provider: str | None = None
    encrypted_openai_api_key: str | None = None
    encrypted_deepseek_api_key: str | None = None
```

Update `backend/app/models/__init__.py`:

```python
from app.models.user import AppUser

__all__ = ["AppUser"]
```

- [x] **Step 5: Add security helpers**

Create `backend/app/core/security.py`:

```python
from datetime import datetime, timedelta, timezone

from jose import jwt
from passlib.context import CryptContext

from app.core.config import get_settings


password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return password_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_context.verify(password, password_hash)


def encode_token(subject: str) -> str:
    settings = get_settings()
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_minutes)
    payload = {"sub": subject, "exp": expires_at}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
```

- [x] **Step 6: Add auth service**

Create `backend/app/services/auth_service.py`:

```python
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
```

- [x] **Step 7: Add auth schemas and API**

Create `backend/app/schemas/auth.py`:

```python
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=8, max_length=256)


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
```

Create `backend/app/api/auth.py`:

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.core.database import get_session
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.services.auth_service import authenticate_user, create_access_token, create_user


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse)
def register(payload: RegisterRequest, session: Session = Depends(get_session)) -> TokenResponse:
    user = create_user(session, username=payload.username, password=payload.password)
    return TokenResponse(access_token=create_access_token(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, session: Session = Depends(get_session)) -> TokenResponse:
    user = authenticate_user(session, username=payload.username, password=payload.password)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return TokenResponse(access_token=create_access_token(user))
```

Update `backend/app/main.py`:

```python
from fastapi import FastAPI

from app.api import auth
from app.core.config import get_settings
from app.core.database import create_db_and_tables
from app import models


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name)
    app.include_router(auth.router)

    @app.on_event("startup")
    def on_startup() -> None:
        create_db_and_tables()

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
```

Create `backend/app/api/__init__.py`:

```python
```

- [x] **Step 8: Run auth tests to verify pass**

Run:

```bash
cd backend
uv run pytest app/tests/test_auth.py -q
```

Expected: PASS.

- [x] **Step 9: Commit auth**

```bash
git add backend/app backend/pyproject.toml
git commit -m "feat: add local user authentication"
```

## Task 3: Per-User Secret Storage

**Files:**
- Create: `backend/app/core/secret_store.py`
- Create: `backend/app/api/secrets.py`
- Create: `backend/app/schemas/secrets.py`
- Modify: `backend/app/api/auth.py`
- Modify: `backend/app/main.py`
- Test: `backend/app/tests/test_secret_store.py`

- [x] **Step 1: Write failing secret storage tests**

Create `backend/app/tests/test_secret_store.py`:

```python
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
```

- [x] **Step 2: Run secret tests to verify failure**

Run:

```bash
cd backend
uv run pytest app/tests/test_secret_store.py -q
```

Expected: FAIL because `secret_store` does not exist.

- [x] **Step 3: Add secret store with Windows DPAPI and dev fallback**

Create `backend/app/core/secret_store.py`:

```python
import base64
import os
import sys
from itertools import cycle


def _fallback_key() -> bytes:
    return os.environ.get("NETWORK_AUTOMATION_DEV_SECRET", "local-dev-secret").encode()


def _xor_bytes(data: bytes, key: bytes) -> bytes:
    return bytes(value ^ key_byte for value, key_byte in zip(data, cycle(key)))


def encrypt_secret(secret: str) -> str:
    raw = secret.encode("utf-8")
    if sys.platform == "win32":
        import win32crypt

        encrypted = win32crypt.CryptProtectData(raw, None, None, None, None, 0)
        return "dpapi:" + base64.b64encode(encrypted).decode("ascii")
    encrypted = _xor_bytes(raw, _fallback_key())
    return "dev:" + base64.b64encode(encrypted).decode("ascii")


def decrypt_secret(encrypted_secret: str) -> str:
    if encrypted_secret.startswith("dpapi:"):
        import win32crypt

        encrypted = base64.b64decode(encrypted_secret.removeprefix("dpapi:"))
        return win32crypt.CryptUnprotectData(encrypted, None, None, None, 0)[1].decode("utf-8")
    if encrypted_secret.startswith("dev:"):
        encrypted = base64.b64decode(encrypted_secret.removeprefix("dev:"))
        return _xor_bytes(encrypted, _fallback_key()).decode("utf-8")
    raise ValueError("Unsupported encrypted secret format")
```

- [x] **Step 4: Add secret schemas and current-user dependency**

Create `backend/app/schemas/secrets.py`:

```python
from pydantic import BaseModel


class UserSettingsRequest(BaseModel):
    tacacs_username: str | None = None
    tacacs_password: str | None = None
    selected_ai_provider: str | None = None
    openai_api_key: str | None = None
    deepseek_api_key: str | None = None


class UserSettingsResponse(BaseModel):
    tacacs_username: str | None
    has_tacacs_password: bool
    selected_ai_provider: str | None
    has_openai_api_key: bool
    has_deepseek_api_key: bool
```

Append to `backend/app/core/security.py`:

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlmodel import Session

from app.core.database import get_session
from app.models.user import AppUser


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session),
) -> AppUser:
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        subject = payload.get("sub")
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc
    if subject is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = session.get(AppUser, int(subject))
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return user
```

- [x] **Step 5: Add settings API**

Create `backend/app/api/secrets.py`:

```python
from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.core.database import get_session
from app.core.secret_store import encrypt_secret
from app.core.security import get_current_user
from app.models.user import AppUser
from app.schemas.secrets import UserSettingsRequest, UserSettingsResponse


router = APIRouter(prefix="/settings", tags=["settings"])


def _settings_response(user: AppUser) -> UserSettingsResponse:
    return UserSettingsResponse(
        tacacs_username=user.tacacs_username,
        has_tacacs_password=bool(user.encrypted_tacacs_password),
        selected_ai_provider=user.selected_ai_provider,
        has_openai_api_key=bool(user.encrypted_openai_api_key),
        has_deepseek_api_key=bool(user.encrypted_deepseek_api_key),
    )


@router.get("", response_model=UserSettingsResponse)
def get_settings(current_user: AppUser = Depends(get_current_user)) -> UserSettingsResponse:
    return _settings_response(current_user)


@router.put("", response_model=UserSettingsResponse)
def update_settings(
    payload: UserSettingsRequest,
    session: Session = Depends(get_session),
    current_user: AppUser = Depends(get_current_user),
) -> UserSettingsResponse:
    current_user.tacacs_username = payload.tacacs_username
    current_user.selected_ai_provider = payload.selected_ai_provider
    if payload.tacacs_password:
        current_user.encrypted_tacacs_password = encrypt_secret(payload.tacacs_password)
    if payload.openai_api_key:
        current_user.encrypted_openai_api_key = encrypt_secret(payload.openai_api_key)
    if payload.deepseek_api_key:
        current_user.encrypted_deepseek_api_key = encrypt_secret(payload.deepseek_api_key)
    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    return _settings_response(current_user)
```

Update `backend/app/main.py` imports and router setup:

```python
from app.api import auth, secrets
...
app.include_router(auth.router)
app.include_router(secrets.router)
```

- [x] **Step 6: Run secret tests**

Run:

```bash
cd backend
uv run pytest app/tests/test_secret_store.py app/tests/test_auth.py -q
```

Expected: PASS.

- [x] **Step 7: Commit secrets**

```bash
git add backend/app
git commit -m "feat: add encrypted user settings"
```

## Task 4: Sites, Switches, And CSV Inventory

**Files:**
- Create: `backend/app/models/inventory.py`
- Create: `backend/app/schemas/inventory.py`
- Create: `backend/app/services/csv_inventory.py`
- Create: `backend/app/api/inventory.py`
- Modify: `backend/app/main.py`
- Modify: `backend/app/models/__init__.py`
- Test: `backend/app/tests/test_inventory.py`
- Test: `backend/app/tests/test_csv_inventory.py`

- [x] **Step 1: Write failing inventory service tests**

Create `backend/app/tests/test_inventory.py`:

```python
from fastapi.testclient import TestClient


def test_create_site_and_switch(client: TestClient, auth_headers: dict[str, str]) -> None:
    site_response = client.post(
        "/inventory/sites",
        json={"name": "HQ", "description": "Main campus"},
        headers=auth_headers,
    )
    assert site_response.status_code == 200
    site = site_response.json()
    assert site["name"] == "HQ"

    switch_response = client.post(
        "/inventory/switches",
        json={
            "site_id": site["id"],
            "name": "HQ-CORE-01",
            "host": "10.0.0.10",
            "description": "Core 9300",
            "enabled": True,
        },
        headers=auth_headers,
    )
    assert switch_response.status_code == 200
    switch = switch_response.json()
    assert switch["device_type"] == "cisco_ios"
    assert switch["site_id"] == site["id"]


def test_list_inventory_by_site(client: TestClient, auth_headers: dict[str, str]) -> None:
    site = client.post("/inventory/sites", json={"name": "Branch"}, headers=auth_headers).json()
    client.post(
        "/inventory/switches",
        json={"site_id": site["id"], "name": "BR-SW-01", "host": "10.1.0.10"},
        headers=auth_headers,
    )

    response = client.get("/inventory/sites", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()[0]["switch_count"] == 1
```

Add `auth_headers` fixture to `backend/app/tests/conftest.py`:

```python
@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    response = client.post("/auth/register", json={"username": "alice", "password": "secret123"})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
```

- [x] **Step 2: Write failing CSV tests**

Create `backend/app/tests/test_csv_inventory.py`:

```python
from app.services.csv_inventory import export_switches_csv, parse_inventory_csv


def test_parse_inventory_csv_accepts_valid_rows() -> None:
    rows, errors = parse_inventory_csv(
        "site,name,host,description,enabled\nHQ,HQ-CORE-01,10.0.0.10,Core,true\n"
    )
    assert errors == []
    assert rows[0].site == "HQ"
    assert rows[0].name == "HQ-CORE-01"
    assert rows[0].enabled is True


def test_parse_inventory_csv_reports_missing_required_fields() -> None:
    rows, errors = parse_inventory_csv("site,name,host\nHQ,,10.0.0.10\n")
    assert rows == []
    assert errors == ["row 2: name is required"]


def test_export_switches_csv_writes_header_and_rows() -> None:
    csv_text = export_switches_csv(
        [{"site": "HQ", "name": "HQ-CORE-01", "host": "10.0.0.10", "description": "Core", "enabled": True}]
    )
    assert "site,name,host,description,enabled" in csv_text
    assert "HQ,HQ-CORE-01,10.0.0.10,Core,true" in csv_text
```

- [x] **Step 3: Run inventory tests to verify failure**

Run:

```bash
cd backend
uv run pytest app/tests/test_inventory.py app/tests/test_csv_inventory.py -q
```

Expected: FAIL because inventory code does not exist.

- [x] **Step 4: Add inventory models and schemas**

Create `backend/app/models/inventory.py`:

```python
from sqlmodel import Field, Relationship, SQLModel


class Site(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    description: str | None = None
    switches: list["Switch"] = Relationship(back_populates="site")


class Switch(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    site_id: int = Field(foreign_key="site.id", index=True)
    name: str = Field(index=True)
    host: str = Field(index=True)
    device_type: str = "cisco_ios"
    description: str | None = None
    enabled: bool = True
    site: Site | None = Relationship(back_populates="switches")
```

Update `backend/app/models/__init__.py`:

```python
from app.models.inventory import Site, Switch
from app.models.user import AppUser

__all__ = ["AppUser", "Site", "Switch"]
```

Create `backend/app/schemas/inventory.py`:

```python
from pydantic import BaseModel, Field


class SiteCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None


class SiteRead(BaseModel):
    id: int
    name: str
    description: str | None
    switch_count: int = 0


class SwitchCreate(BaseModel):
    site_id: int
    name: str = Field(min_length=1, max_length=120)
    host: str = Field(min_length=1, max_length=255)
    description: str | None = None
    enabled: bool = True


class SwitchRead(BaseModel):
    id: int
    site_id: int
    name: str
    host: str
    device_type: str
    description: str | None
    enabled: bool
```

- [x] **Step 5: Add CSV parser**

Create `backend/app/services/csv_inventory.py`:

```python
import csv
import io
from dataclasses import dataclass


@dataclass(frozen=True)
class InventoryCsvRow:
    site: str
    name: str
    host: str
    description: str | None
    enabled: bool


def _parse_bool(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "y"}


def parse_inventory_csv(csv_text: str) -> tuple[list[InventoryCsvRow], list[str]]:
    reader = csv.DictReader(io.StringIO(csv_text))
    rows: list[InventoryCsvRow] = []
    errors: list[str] = []
    for index, row in enumerate(reader, start=2):
        site = (row.get("site") or "").strip()
        name = (row.get("name") or "").strip()
        host = (row.get("host") or "").strip()
        if not site:
            errors.append(f"row {index}: site is required")
            continue
        if not name:
            errors.append(f"row {index}: name is required")
            continue
        if not host:
            errors.append(f"row {index}: host is required")
            continue
        rows.append(
            InventoryCsvRow(
                site=site,
                name=name,
                host=host,
                description=(row.get("description") or "").strip() or None,
                enabled=_parse_bool(row.get("enabled") or "true"),
            )
        )
    return rows, errors


def export_switches_csv(rows: list[dict[str, object]]) -> str:
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=["site", "name", "host", "description", "enabled"], lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({**row, "enabled": "true" if row.get("enabled") else "false"})
    return output.getvalue()
```

- [x] **Step 6: Add inventory API**

Create `backend/app/api/inventory.py`:

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.core.database import get_session
from app.core.security import get_current_user
from app.models.inventory import Site, Switch
from app.models.user import AppUser
from app.schemas.inventory import SiteCreate, SiteRead, SwitchCreate, SwitchRead


router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.post("/sites", response_model=SiteRead)
def create_site(
    payload: SiteCreate,
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> SiteRead:
    site = Site(name=payload.name, description=payload.description)
    session.add(site)
    session.commit()
    session.refresh(site)
    return SiteRead(id=site.id or 0, name=site.name, description=site.description, switch_count=0)


@router.get("/sites", response_model=list[SiteRead])
def list_sites(
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> list[SiteRead]:
    sites = session.exec(select(Site)).all()
    return [
        SiteRead(
            id=site.id or 0,
            name=site.name,
            description=site.description,
            switch_count=len(site.switches),
        )
        for site in sites
    ]


@router.post("/switches", response_model=SwitchRead)
def create_switch(
    payload: SwitchCreate,
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> SwitchRead:
    site = session.get(Site, payload.site_id)
    if site is None:
        raise HTTPException(status_code=404, detail="Site not found")
    switch = Switch(
        site_id=payload.site_id,
        name=payload.name,
        host=payload.host,
        description=payload.description,
        enabled=payload.enabled,
    )
    session.add(switch)
    session.commit()
    session.refresh(switch)
    return SwitchRead.model_validate(switch, from_attributes=True)


@router.get("/switches", response_model=list[SwitchRead])
def list_switches(
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> list[SwitchRead]:
    switches = session.exec(select(Switch)).all()
    return [SwitchRead.model_validate(switch, from_attributes=True) for switch in switches]
```

Update `backend/app/main.py`:

```python
from app.api import auth, inventory, secrets
...
app.include_router(auth.router)
app.include_router(secrets.router)
app.include_router(inventory.router)
```

- [x] **Step 7: Run inventory tests**

Run:

```bash
cd backend
uv run pytest app/tests/test_inventory.py app/tests/test_csv_inventory.py -q
```

Expected: PASS.

- [x] **Step 8: Commit inventory**

```bash
git add backend/app
git commit -m "feat: add site and switch inventory"
```

## Task 5: Shared Script Library And Validation

**Files:**
- Create: `backend/app/models/script.py`
- Create: `backend/app/schemas/script.py`
- Create: `backend/app/services/script_validator.py`
- Create: `backend/app/services/script_storage.py`
- Create: `backend/app/api/scripts.py`
- Modify: `backend/app/main.py`
- Modify: `backend/app/models/__init__.py`
- Test: `backend/app/tests/test_script_validator.py`

- [x] **Step 1: Write failing script validator tests**

Create `backend/app/tests/test_script_validator.py`:

```python
from app.services.script_validator import ScriptValidationError, validate_script_source


def test_validate_script_accepts_required_run_signature() -> None:
    source = "def run(connection, device, variables, logger):\n    logger.info('ok')\n"
    validate_script_source(source)


def test_validate_script_rejects_missing_run_function() -> None:
    source = "def main():\n    pass\n"
    try:
        validate_script_source(source)
    except ScriptValidationError as exc:
        assert "run" in str(exc)
    else:
        raise AssertionError("Expected validation error")


def test_validate_script_rejects_wrong_run_arguments() -> None:
    source = "def run(connection):\n    pass\n"
    try:
        validate_script_source(source)
    except ScriptValidationError as exc:
        assert "connection, device, variables, logger" in str(exc)
    else:
        raise AssertionError("Expected validation error")
```

- [x] **Step 2: Run script validation tests to verify failure**

Run:

```bash
cd backend
uv run pytest app/tests/test_script_validator.py -q
```

Expected: FAIL because validator does not exist.

- [x] **Step 3: Add script validator**

Create `backend/app/services/script_validator.py`:

```python
import ast


class ScriptValidationError(ValueError):
    pass


EXPECTED_ARGS = ["connection", "device", "variables", "logger"]


def validate_script_source(source: str) -> None:
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        raise ScriptValidationError(f"Script has invalid Python syntax: {exc}") from exc

    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "run":
            args = [argument.arg for argument in node.args.args]
            if args != EXPECTED_ARGS:
                raise ScriptValidationError(
                    "Script run function must use arguments: connection, device, variables, logger"
                )
            return

    raise ScriptValidationError("Script must define run(connection, device, variables, logger)")
```

- [x] **Step 4: Add script persistence model and storage**

Create `backend/app/models/script.py`:

```python
from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class AutomationScript(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    description: str | None = None
    filename: str
    created_by_user_id: int = Field(foreign_key="appuser.id")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
```

Create `backend/app/schemas/script.py`:

```python
from datetime import datetime

from pydantic import BaseModel, Field


class ScriptCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None
    source: str = Field(min_length=1)


class ScriptRead(BaseModel):
    id: int
    name: str
    description: str | None
    filename: str
    created_by_user_id: int
    created_at: datetime
```

Create `backend/app/services/script_storage.py`:

```python
from pathlib import Path
from uuid import uuid4

from app.core.config import get_settings


def save_script_source(source: str) -> str:
    storage_dir = get_settings().script_storage_dir
    storage_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}.py"
    path = storage_dir / filename
    path.write_text(source, encoding="utf-8")
    return filename


def read_script_source(filename: str) -> str:
    path = get_settings().script_storage_dir / filename
    return path.read_text(encoding="utf-8")
```

Update `backend/app/models/__init__.py`:

```python
from app.models.inventory import Site, Switch
from app.models.script import AutomationScript
from app.models.user import AppUser

__all__ = ["AppUser", "Site", "Switch", "AutomationScript"]
```

- [x] **Step 5: Add scripts API**

Create `backend/app/api/scripts.py`:

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.core.database import get_session
from app.core.security import get_current_user
from app.models.script import AutomationScript
from app.models.user import AppUser
from app.schemas.script import ScriptCreate, ScriptRead
from app.services.script_storage import save_script_source
from app.services.script_validator import ScriptValidationError, validate_script_source


router = APIRouter(prefix="/scripts", tags=["scripts"])


@router.post("", response_model=ScriptRead)
def create_script(
    payload: ScriptCreate,
    session: Session = Depends(get_session),
    current_user: AppUser = Depends(get_current_user),
) -> ScriptRead:
    try:
        validate_script_source(payload.source)
    except ScriptValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    filename = save_script_source(payload.source)
    script = AutomationScript(
        name=payload.name,
        description=payload.description,
        filename=filename,
        created_by_user_id=current_user.id or 0,
    )
    session.add(script)
    session.commit()
    session.refresh(script)
    return ScriptRead.model_validate(script, from_attributes=True)


@router.get("", response_model=list[ScriptRead])
def list_scripts(
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> list[ScriptRead]:
    scripts = session.exec(select(AutomationScript)).all()
    return [ScriptRead.model_validate(script, from_attributes=True) for script in scripts]
```

Update `backend/app/main.py`:

```python
from app.api import auth, inventory, scripts, secrets
...
app.include_router(scripts.router)
```

- [x] **Step 6: Run script tests**

Run:

```bash
cd backend
uv run pytest app/tests/test_script_validator.py -q
```

Expected: PASS.

- [x] **Step 7: Commit script library**

```bash
git add backend/app
git commit -m "feat: add shared script library"
```

## Task 6: AI Provider Adapters

**Files:**
- Create: `backend/app/schemas/ai.py`
- Create: `backend/app/services/ai_providers.py`
- Create: `backend/app/api/ai.py`
- Modify: `backend/app/main.py`
- Test: `backend/app/tests/test_ai_providers.py`

- [x] **Step 1: Write failing AI provider tests**

Create `backend/app/tests/test_ai_providers.py`:

```python
import pytest

from app.services.ai_providers import build_script_prompt, select_provider


def test_build_script_prompt_includes_required_signature() -> None:
    prompt = build_script_prompt("show version on every device")
    assert "def run(connection, device, variables, logger):" in prompt
    assert "show version on every device" in prompt


def test_select_provider_rejects_unknown_provider() -> None:
    with pytest.raises(ValueError):
        select_provider("unknown", "key")
```

- [x] **Step 2: Run AI tests to verify failure**

Run:

```bash
cd backend
uv run pytest app/tests/test_ai_providers.py -q
```

Expected: FAIL because AI provider module does not exist.

- [x] **Step 3: Add AI schemas and providers**

Create `backend/app/schemas/ai.py`:

```python
from pydantic import BaseModel, Field


class GenerateScriptRequest(BaseModel):
    prompt: str = Field(min_length=1)


class GenerateScriptResponse(BaseModel):
    provider: str
    source: str
```

Create `backend/app/services/ai_providers.py`:

```python
from dataclasses import dataclass

import httpx


def build_script_prompt(user_prompt: str) -> str:
    return (
        "Create a Python Netmiko automation script for Cisco IOS/IOS-XE switches.\n"
        "The script must define exactly this entrypoint:\n"
        "def run(connection, device, variables, logger):\n"
        "Use the provided Netmiko connection object; do not create a new SSH connection.\n"
        "Log useful progress with logger.info().\n"
        f"User request: {user_prompt}\n"
    )


@dataclass(frozen=True)
class AiProvider:
    name: str
    api_key: str
    base_url: str
    model: str

    async def generate_script(self, prompt: str) -> str:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": build_script_prompt(prompt)}],
                    "temperature": 0.2,
                },
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]


def select_provider(name: str, api_key: str) -> AiProvider:
    if name == "openai":
        return AiProvider(name="openai", api_key=api_key, base_url="https://api.openai.com/v1", model="gpt-4.1-mini")
    if name == "deepseek":
        return AiProvider(name="deepseek", api_key=api_key, base_url="https://api.deepseek.com", model="deepseek-chat")
    raise ValueError(f"Unsupported AI provider: {name}")
```

- [x] **Step 4: Add AI API**

Create `backend/app/api/ai.py`:

```python
from fastapi import APIRouter, Depends, HTTPException

from app.core.secret_store import decrypt_secret
from app.core.security import get_current_user
from app.models.user import AppUser
from app.schemas.ai import GenerateScriptRequest, GenerateScriptResponse
from app.services.ai_providers import select_provider


router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/generate-script", response_model=GenerateScriptResponse)
async def generate_script(
    payload: GenerateScriptRequest,
    current_user: AppUser = Depends(get_current_user),
) -> GenerateScriptResponse:
    provider_name = current_user.selected_ai_provider
    if provider_name == "openai":
        encrypted_key = current_user.encrypted_openai_api_key
    elif provider_name == "deepseek":
        encrypted_key = current_user.encrypted_deepseek_api_key
    else:
        raise HTTPException(status_code=400, detail="Select an AI provider in settings")
    if not encrypted_key:
        raise HTTPException(status_code=400, detail="Missing API key for selected provider")
    provider = select_provider(provider_name, decrypt_secret(encrypted_key))
    source = await provider.generate_script(payload.prompt)
    return GenerateScriptResponse(provider=provider.name, source=source)
```

Update `backend/app/main.py`:

```python
from app.api import ai, auth, inventory, scripts, secrets
...
app.include_router(ai.router)
```

- [x] **Step 5: Run AI tests**

Run:

```bash
cd backend
uv run pytest app/tests/test_ai_providers.py -q
```

Expected: PASS.

- [x] **Step 6: Commit AI adapters**

```bash
git add backend/app
git commit -m "feat: add ai script generation adapters"
```

## Task 7: Run Orchestration, Live Events, And Logs

**Files:**
- Create: `backend/app/models/run.py`
- Create: `backend/app/schemas/run.py`
- Create: `backend/app/services/run_events.py`
- Create: `backend/app/services/runner.py`
- Create: `backend/app/api/runs.py`
- Modify: `backend/app/main.py`
- Modify: `backend/app/models/__init__.py`
- Test: `backend/app/tests/test_runner.py`

- [x] **Step 1: Write failing runner tests with mocked connection**

Create `backend/app/tests/test_runner.py`:

```python
from app.services.runner import DeviceRunTarget, execute_script_for_device


class FakeConnection:
    def send_command(self, command: str) -> str:
        return f"output for {command}"

    def disconnect(self) -> None:
        self.disconnected = True


def test_execute_script_for_device_runs_required_function() -> None:
    source = (
        "def run(connection, device, variables, logger):\n"
        "    logger.info(device['name'])\n"
        "    return connection.send_command('show version')\n"
    )
    target = DeviceRunTarget(id=1, name="HQ-CORE-01", host="10.0.0.10", device_type="cisco_ios")
    result = execute_script_for_device(source, target, {}, lambda _: FakeConnection())
    assert result.status == "success"
    assert "output for show version" in result.output
    assert "HQ-CORE-01" in result.logs
```

- [x] **Step 2: Run runner tests to verify failure**

Run:

```bash
cd backend
uv run pytest app/tests/test_runner.py -q
```

Expected: FAIL because runner code does not exist.

- [x] **Step 3: Add run models and schemas**

Create `backend/app/models/run.py`:

```python
from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class ScriptRun(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="appuser.id")
    script_id: int = Field(foreign_key="automationscript.id")
    concurrency: int
    status: str = "pending"
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    ended_at: datetime | None = None


class DeviceRunResult(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    run_id: int = Field(foreign_key="scriptrun.id", index=True)
    switch_id: int = Field(foreign_key="switch.id")
    status: str = "pending"
    logs: str = ""
    output: str = ""
    error: str | None = None
```

Create `backend/app/schemas/run.py`:

```python
from datetime import datetime

from pydantic import BaseModel, Field


class RunCreate(BaseModel):
    script_id: int
    switch_ids: list[int] = Field(default_factory=list)
    site_ids: list[int] = Field(default_factory=list)
    all_enabled: bool = False
    variables: dict[str, str] = Field(default_factory=dict)
    concurrency: int = Field(default=3, ge=1, le=25)


class RunRead(BaseModel):
    id: int
    user_id: int
    script_id: int
    concurrency: int
    status: str
    started_at: datetime
    ended_at: datetime | None
```

- [x] **Step 4: Add runner service**

Create `backend/app/services/runner.py`:

```python
import contextlib
import traceback
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Callable

from netmiko import ConnectHandler


@dataclass(frozen=True)
class DeviceRunTarget:
    id: int
    name: str
    host: str
    device_type: str


@dataclass(frozen=True)
class DeviceRunOutcome:
    status: str
    logs: str
    output: str
    error: str | None


class MemoryLogger:
    def __init__(self) -> None:
        self.messages: list[str] = []

    def info(self, message: object) -> None:
        self.messages.append(str(message))

    def error(self, message: object) -> None:
        self.messages.append(f"ERROR: {message}")

    def text(self) -> str:
        return "\n".join(self.messages)


def make_netmiko_connection(target: DeviceRunTarget, username: str, password: str) -> Any:
    return ConnectHandler(
        device_type=target.device_type,
        host=target.host,
        username=username,
        password=password,
    )


def execute_script_for_device(
    source: str,
    target: DeviceRunTarget,
    variables: dict[str, str],
    connection_factory: Callable[[DeviceRunTarget], Any],
) -> DeviceRunOutcome:
    logger = MemoryLogger()
    namespace: dict[str, Any] = {}
    connection = None
    try:
        exec(compile(source, "<automation-script>", "exec"), namespace)
        run_func = namespace["run"]
        connection = connection_factory(target)
        output = run_func(
            connection,
            {"id": target.id, "name": target.name, "host": target.host, "device_type": target.device_type},
            MappingProxyType(variables),
            logger,
        )
        return DeviceRunOutcome(status="success", logs=logger.text(), output=str(output or ""), error=None)
    except Exception as exc:
        logger.error(exc)
        return DeviceRunOutcome(status="failed", logs=logger.text(), output="", error=traceback.format_exc())
    finally:
        if connection is not None:
            with contextlib.suppress(Exception):
                connection.disconnect()
```

Update `backend/app/models/__init__.py`:

```python
from app.models.inventory import Site, Switch
from app.models.run import DeviceRunResult, ScriptRun
from app.models.script import AutomationScript
from app.models.user import AppUser

__all__ = ["AppUser", "Site", "Switch", "AutomationScript", "ScriptRun", "DeviceRunResult"]
```

- [x] **Step 5: Add run event queue**

Create `backend/app/services/run_events.py`:

```python
import asyncio
from collections import defaultdict
from collections.abc import AsyncGenerator


class RunEventBus:
    def __init__(self) -> None:
        self._queues: dict[int, list[asyncio.Queue[str]]] = defaultdict(list)

    async def publish(self, run_id: int, message: str) -> None:
        for queue in self._queues[run_id]:
            await queue.put(message)

    async def subscribe(self, run_id: int) -> AsyncGenerator[str, None]:
        queue: asyncio.Queue[str] = asyncio.Queue()
        self._queues[run_id].append(queue)
        try:
            while True:
                yield await queue.get()
        finally:
            self._queues[run_id].remove(queue)


run_event_bus = RunEventBus()
```

- [x] **Step 6: Add runs API**

Create `backend/app/api/runs.py`:

```python
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select

from app.core.database import get_session
from app.core.secret_store import decrypt_secret
from app.core.security import get_current_user
from app.models.inventory import Switch
from app.models.run import ScriptRun
from app.models.script import AutomationScript
from app.models.user import AppUser
from app.schemas.run import RunCreate, RunRead
from app.services.run_events import run_event_bus
from app.services.script_storage import read_script_source


router = APIRouter(prefix="/runs", tags=["runs"])


@router.post("", response_model=RunRead)
async def create_run(
    payload: RunCreate,
    session: Session = Depends(get_session),
    current_user: AppUser = Depends(get_current_user),
) -> RunRead:
    script = session.get(AutomationScript, payload.script_id)
    if script is None:
        raise HTTPException(status_code=404, detail="Script not found")
    if not current_user.tacacs_username or not current_user.encrypted_tacacs_password:
        raise HTTPException(status_code=400, detail="TACACS credentials are required")
    run = ScriptRun(
        user_id=current_user.id or 0,
        script_id=script.id or 0,
        concurrency=payload.concurrency,
        status="queued",
    )
    session.add(run)
    session.commit()
    session.refresh(run)
    await run_event_bus.publish(run.id or 0, "Run queued")
    return RunRead.model_validate(run, from_attributes=True)


@router.get("", response_model=list[RunRead])
def list_runs(
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> list[RunRead]:
    runs = session.exec(select(ScriptRun)).all()
    return [RunRead.model_validate(run, from_attributes=True) for run in runs]


@router.get("/{run_id}/events")
async def run_events(
    run_id: int,
    _: AppUser = Depends(get_current_user),
) -> StreamingResponse:
    async def stream():
        async for message in run_event_bus.subscribe(run_id):
            yield f"data: {message}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream")
```

Update `backend/app/main.py`:

```python
from app.api import ai, auth, inventory, runs, scripts, secrets
...
app.include_router(runs.router)
```

- [x] **Step 7: Run runner tests**

Run:

```bash
cd backend
uv run pytest app/tests/test_runner.py -q
```

Expected: PASS.

- [x] **Step 8: Commit runner foundation**

```bash
git add backend/app
git commit -m "feat: add run orchestration foundation"
```

## Task 8: Frontend Shell And Core Screens

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/index.html`
- Create: `frontend/tsconfig.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/api/client.ts`
- Create: `frontend/src/api/types.ts`
- Create: `frontend/src/components/Layout.tsx`
- Create: `frontend/src/components/Login.tsx`
- Create: `frontend/src/components/Settings.tsx`
- Create: `frontend/src/components/Inventory.tsx`
- Create: `frontend/src/components/ScriptLibrary.tsx`
- Create: `frontend/src/components/AiScriptCreator.tsx`
- Create: `frontend/src/components/RunLauncher.tsx`
- Create: `frontend/src/components/RunHistory.tsx`
- Create: `frontend/src/styles.css`
- Test: `frontend/tests/app.test.tsx`

- [x] **Step 1: Create frontend package**

Create `frontend/package.json`:

```json
{
  "name": "network-automation-frontend",
  "version": "0.1.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "test": "vitest run"
  },
  "dependencies": {
    "@vitejs/plugin-react": "^4.3.0",
    "vite": "^5.4.0",
    "typescript": "^5.5.0",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "lucide-react": "^0.468.0"
  },
  "devDependencies": {
    "@testing-library/jest-dom": "^6.4.0",
    "@testing-library/react": "^16.0.0",
    "@types/react": "^18.3.0",
    "@types/react-dom": "^18.3.0",
    "jsdom": "^25.0.0",
    "vitest": "^2.1.0"
  }
}
```

Create `frontend/index.html`:

```html
<div id="root"></div>
<script type="module" src="/src/main.tsx"></script>
```

Create `frontend/tsconfig.json`:

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "useDefineForClassFields": true,
    "lib": ["DOM", "DOM.Iterable", "ES2022"],
    "allowJs": false,
    "skipLibCheck": true,
    "esModuleInterop": true,
    "allowSyntheticDefaultImports": true,
    "strict": true,
    "forceConsistentCasingInFileNames": true,
    "module": "ESNext",
    "moduleResolution": "Node",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx"
  },
  "include": ["src", "tests"]
}
```

Create `frontend/vite.config.ts`:

```ts
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/auth": "http://127.0.0.1:8000",
      "/settings": "http://127.0.0.1:8000",
      "/inventory": "http://127.0.0.1:8000",
      "/scripts": "http://127.0.0.1:8000",
      "/ai": "http://127.0.0.1:8000",
      "/runs": "http://127.0.0.1:8000"
    }
  },
  test: {
    environment: "jsdom",
    globals: true
  }
});
```

- [x] **Step 2: Add API client and types**

Create `frontend/src/api/types.ts`:

```ts
export type Site = { id: number; name: string; description: string | null; switch_count: number };
export type SwitchDevice = {
  id: number;
  site_id: number;
  name: string;
  host: string;
  device_type: string;
  description: string | null;
  enabled: boolean;
};
export type AutomationScript = {
  id: number;
  name: string;
  description: string | null;
  filename: string;
  created_by_user_id: number;
  created_at: string;
};
export type ScriptRun = {
  id: number;
  user_id: number;
  script_id: number;
  concurrency: number;
  status: string;
  started_at: string;
  ended_at: string | null;
};
```

Create `frontend/src/api/client.ts`:

```ts
export class ApiClient {
  constructor(private token: string | null, private setToken: (token: string | null) => void) {}

  async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const response = await fetch(path, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}),
        ...options.headers
      }
    });
    if (!response.ok) {
      throw new Error(await response.text());
    }
    return response.json() as Promise<T>;
  }

  async login(username: string, password: string): Promise<void> {
    const data = await this.request<{ access_token: string }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password })
    });
    this.setToken(data.access_token);
  }

  async register(username: string, password: string): Promise<void> {
    const data = await this.request<{ access_token: string }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ username, password })
    });
    this.setToken(data.access_token);
  }
}
```

- [x] **Step 3: Add app shell**

Create `frontend/src/main.tsx`:

```tsx
import React from "react";
import ReactDOM from "react-dom/client";
import { App } from "./App";
import "./styles.css";

ReactDOM.createRoot(document.getElementById("root") as HTMLElement).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
```

Create `frontend/src/App.tsx`:

```tsx
import { useMemo, useState } from "react";
import { ApiClient } from "./api/client";
import { AiScriptCreator } from "./components/AiScriptCreator";
import { Inventory } from "./components/Inventory";
import { Layout } from "./components/Layout";
import { Login } from "./components/Login";
import { RunHistory } from "./components/RunHistory";
import { RunLauncher } from "./components/RunLauncher";
import { ScriptLibrary } from "./components/ScriptLibrary";
import { Settings } from "./components/Settings";

export function App() {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("token"));
  const [view, setView] = useState("inventory");
  const client = useMemo(
    () =>
      new ApiClient(token, (nextToken) => {
        if (nextToken) localStorage.setItem("token", nextToken);
        else localStorage.removeItem("token");
        setToken(nextToken);
      }),
    [token]
  );

  if (!token) return <Login client={client} />;

  return (
    <Layout view={view} setView={setView} onLogout={() => client["setToken"](null)}>
      {view === "settings" && <Settings client={client} />}
      {view === "inventory" && <Inventory client={client} />}
      {view === "scripts" && <ScriptLibrary client={client} />}
      {view === "ai" && <AiScriptCreator client={client} />}
      {view === "run" && <RunLauncher client={client} />}
      {view === "history" && <RunHistory client={client} />}
    </Layout>
  );
}
```

- [x] **Step 4: Add frontend components**

Create `frontend/src/components/Layout.tsx`:

```tsx
import { Bot, Database, FileCode, History, LogOut, Play, Settings } from "lucide-react";
import { ReactNode } from "react";

const nav = [
  ["inventory", Database, "Inventory"],
  ["scripts", FileCode, "Scripts"],
  ["ai", Bot, "AI"],
  ["run", Play, "Run"],
  ["history", History, "History"],
  ["settings", Settings, "Settings"]
] as const;

export function Layout({
  children,
  view,
  setView,
  onLogout
}: {
  children: ReactNode;
  view: string;
  setView: (view: string) => void;
  onLogout: () => void;
}) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <h1>Network Automation</h1>
        {nav.map(([key, Icon, label]) => (
          <button className={view === key ? "active" : ""} key={key} onClick={() => setView(key)}>
            <Icon size={18} /> {label}
          </button>
        ))}
        <button onClick={onLogout}>
          <LogOut size={18} /> Logout
        </button>
      </aside>
      <main className="content">{children}</main>
    </div>
  );
}
```

Create `frontend/src/components/Login.tsx`:

```tsx
import { FormEvent, useState } from "react";
import { ApiClient } from "../api/client";

export function Login({ client }: { client: ApiClient }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [mode, setMode] = useState<"login" | "register">("login");

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (mode === "login") await client.login(username, password);
    else await client.register(username, password);
  }

  return (
    <main className="login-screen">
      <form onSubmit={submit} className="panel">
        <h1>Network Automation</h1>
        <input placeholder="Username" value={username} onChange={(event) => setUsername(event.target.value)} />
        <input placeholder="Password" type="password" value={password} onChange={(event) => setPassword(event.target.value)} />
        <button type="submit">{mode === "login" ? "Login" : "Create account"}</button>
        <button type="button" className="secondary" onClick={() => setMode(mode === "login" ? "register" : "login")}>
          {mode === "login" ? "Create account" : "Use existing account"}
        </button>
      </form>
    </main>
  );
}
```

Create initial operational screens. Task 12 replaces these with connected forms and tables after the backend APIs are complete:

```tsx
// frontend/src/components/Settings.tsx
import { ApiClient } from "../api/client";
export function Settings({ client: _client }: { client: ApiClient }) {
  return <section><h2>Settings</h2><p>Save TACACS credentials and AI provider keys.</p></section>;
}
```

```tsx
// frontend/src/components/Inventory.tsx
import { ApiClient } from "../api/client";
export function Inventory({ client: _client }: { client: ApiClient }) {
  return <section><h2>Inventory</h2><p>Manage sites and Catalyst switches.</p></section>;
}
```

```tsx
// frontend/src/components/ScriptLibrary.tsx
import { ApiClient } from "../api/client";
export function ScriptLibrary({ client: _client }: { client: ApiClient }) {
  return <section><h2>Script Library</h2><p>Upload and validate shared scripts.</p></section>;
}
```

```tsx
// frontend/src/components/AiScriptCreator.tsx
import { ApiClient } from "../api/client";
export function AiScriptCreator({ client: _client }: { client: ApiClient }) {
  return <section><h2>AI Script Creator</h2><p>Generate draft Netmiko scripts.</p></section>;
}
```

```tsx
// frontend/src/components/RunLauncher.tsx
import { ApiClient } from "../api/client";
export function RunLauncher({ client: _client }: { client: ApiClient }) {
  return <section><h2>Run Scripts</h2><p>Select targets, concurrency, and launch a run.</p></section>;
}
```

```tsx
// frontend/src/components/RunHistory.tsx
import { ApiClient } from "../api/client";
export function RunHistory({ client: _client }: { client: ApiClient }) {
  return <section><h2>Run History</h2><p>Review saved run logs and results.</p></section>;
}
```

- [x] **Step 5: Add app styling**

Create `frontend/src/styles.css`:

```css
* { box-sizing: border-box; }
body { margin: 0; font-family: Inter, Segoe UI, Arial, sans-serif; color: #172026; background: #f5f7f8; }
button, input, textarea, select { font: inherit; }
button { border: 0; border-radius: 6px; padding: 10px 12px; background: #1f6feb; color: white; cursor: pointer; }
button.secondary { background: #d8dee4; color: #172026; }
.login-screen { min-height: 100vh; display: grid; place-items: center; }
.panel { width: min(420px, calc(100vw - 32px)); display: grid; gap: 12px; padding: 24px; background: white; border: 1px solid #d8dee4; border-radius: 8px; }
.panel input { width: 100%; border: 1px solid #c8d0d7; border-radius: 6px; padding: 10px 12px; }
.app-shell { min-height: 100vh; display: grid; grid-template-columns: 250px 1fr; }
.sidebar { background: #172026; color: white; padding: 18px; display: flex; flex-direction: column; gap: 8px; }
.sidebar h1 { font-size: 18px; margin: 0 0 16px; }
.sidebar button { display: flex; align-items: center; gap: 10px; background: transparent; color: white; text-align: left; }
.sidebar button.active, .sidebar button:hover { background: #2d3b45; }
.content { padding: 24px; }
section { max-width: 1180px; }
h2 { margin: 0 0 16px; font-size: 24px; }
```

- [x] **Step 6: Add smoke test**

Create `frontend/tests/app.test.tsx`:

```tsx
import { render, screen } from "@testing-library/react";
import "@testing-library/jest-dom";
import { App } from "../src/App";

test("renders login screen when no token exists", () => {
  localStorage.clear();
  render(<App />);
  expect(screen.getByText("Network Automation")).toBeInTheDocument();
  expect(screen.getByPlaceholderText("Username")).toBeInTheDocument();
});
```

- [x] **Step 7: Run frontend tests and build**

Run:

```bash
cd frontend
npm install
npm run test
npm run build
```

Expected: tests pass and production build completes.

- [x] **Step 8: Commit frontend shell**

```bash
git add frontend
git commit -m "feat: add frontend app shell"
```

## Task 9: Windows Install And Launch Scripts

**Files:**
- Create: `scripts/start-dev.ps1`
- Create: `scripts/install-windows.ps1`
- Modify: `README.md`

- [ ] **Step 1: Add development launcher**

Create `scripts/start-dev.ps1`:

```powershell
$ErrorActionPreference = "Stop"

Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\..\backend'; uv run uvicorn app.main:app --host 127.0.0.1 --port 8000"
Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\..\frontend'; npm run dev -- --host 127.0.0.1"
Start-Sleep -Seconds 3
Start-Process "http://127.0.0.1:5173"
```

- [ ] **Step 2: Add Windows install helper**

Create `scripts/install-windows.ps1`:

```powershell
$ErrorActionPreference = "Stop"

Write-Host "Installing backend dependencies"
Push-Location "$PSScriptRoot\..\backend"
uv sync --extra dev
Pop-Location

Write-Host "Installing frontend dependencies"
Push-Location "$PSScriptRoot\..\frontend"
npm install
Pop-Location

Write-Host "Install complete. Run scripts\start-dev.ps1 to launch the app."
```

- [ ] **Step 3: Update README**

Replace `README.md` with:

```markdown
# Network Automation

Local Windows-friendly web app for Cisco IOS network automation with shared Netmiko scripts, per-user TACACS credentials, AI-assisted script creation, and persisted run logs.

## Development Launch

Requirements:

- Python 3.12
- uv
- Node.js 20+
- npm

Install dependencies:

```powershell
.\scripts\install-windows.ps1
```

Start the local app:

```powershell
.\scripts\start-dev.ps1
```

The app opens at `http://127.0.0.1:5173`.
```

- [ ] **Step 4: Run final checks**

Run:

```bash
cd backend
uv run pytest -q
```

Expected: PASS.

Run:

```bash
cd frontend
npm run test
npm run build
```

Expected: tests pass and production build completes.

- [ ] **Step 5: Commit launch scripts**

```bash
git add README.md scripts
git commit -m "chore: add windows launch scripts"
```

## Task 10: CSV Import And Export HTTP Endpoints

**Files:**
- Modify: `backend/app/api/inventory.py`
- Modify: `backend/app/schemas/inventory.py`
- Test: `backend/app/tests/test_inventory.py`

- [ ] **Step 1: Add failing CSV API tests**

Append to `backend/app/tests/test_inventory.py`:

```python
def test_import_inventory_csv_creates_sites_and_switches(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.post(
        "/inventory/import-csv",
        content="site,name,host,description,enabled\nHQ,HQ-CORE-01,10.0.0.10,Core,true\n",
        headers={**auth_headers, "Content-Type": "text/csv"},
    )
    assert response.status_code == 200
    assert response.json() == {"created_sites": 1, "created_switches": 1, "errors": []}

    switches = client.get("/inventory/switches", headers=auth_headers).json()
    assert switches[0]["name"] == "HQ-CORE-01"


def test_export_inventory_csv_returns_switch_rows(client: TestClient, auth_headers: dict[str, str]) -> None:
    site = client.post("/inventory/sites", json={"name": "HQ"}, headers=auth_headers).json()
    client.post(
        "/inventory/switches",
        json={"site_id": site["id"], "name": "HQ-CORE-01", "host": "10.0.0.10"},
        headers=auth_headers,
    )

    response = client.get("/inventory/export-csv", headers=auth_headers)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "HQ,HQ-CORE-01,10.0.0.10" in response.text
```

- [ ] **Step 2: Run CSV API tests to verify failure**

Run:

```bash
cd backend
uv run pytest app/tests/test_inventory.py -q
```

Expected: FAIL because `/inventory/import-csv` and `/inventory/export-csv` do not exist.

- [ ] **Step 3: Add CSV API response schema**

Append to `backend/app/schemas/inventory.py`:

```python
class InventoryImportResponse(BaseModel):
    created_sites: int
    created_switches: int
    errors: list[str]
```

- [ ] **Step 4: Add import/export endpoints**

Append to `backend/app/api/inventory.py`:

```python
from fastapi import Request
from fastapi.responses import Response
from app.schemas.inventory import InventoryImportResponse
from app.services.csv_inventory import export_switches_csv, parse_inventory_csv


@router.post("/import-csv", response_model=InventoryImportResponse)
async def import_csv(
    request: Request,
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> InventoryImportResponse:
    csv_text = (await request.body()).decode("utf-8")
    rows, errors = parse_inventory_csv(csv_text)
    if errors:
        return InventoryImportResponse(created_sites=0, created_switches=0, errors=errors)

    created_sites = 0
    created_switches = 0
    for row in rows:
        site = session.exec(select(Site).where(Site.name == row.site)).first()
        if site is None:
            site = Site(name=row.site)
            session.add(site)
            session.commit()
            session.refresh(site)
            created_sites += 1
        switch = Switch(
            site_id=site.id or 0,
            name=row.name,
            host=row.host,
            description=row.description,
            enabled=row.enabled,
        )
        session.add(switch)
        created_switches += 1
    session.commit()
    return InventoryImportResponse(created_sites=created_sites, created_switches=created_switches, errors=[])


@router.get("/export-csv")
def export_csv(
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> Response:
    switches = session.exec(select(Switch)).all()
    rows = [
        {
            "site": switch.site.name if switch.site else "",
            "name": switch.name,
            "host": switch.host,
            "description": switch.description or "",
            "enabled": switch.enabled,
        }
        for switch in switches
    ]
    return Response(content=export_switches_csv(rows), media_type="text/csv")
```

- [ ] **Step 5: Run CSV API tests**

Run:

```bash
cd backend
uv run pytest app/tests/test_inventory.py app/tests/test_csv_inventory.py -q
```

Expected: PASS.

- [ ] **Step 6: Commit CSV API**

```bash
git add backend/app
git commit -m "feat: add inventory csv import export endpoints"
```

## Task 11: Concurrent Background Runs With Saved Device Results

**Files:**
- Modify: `backend/app/services/runner.py`
- Modify: `backend/app/api/runs.py`
- Modify: `backend/app/schemas/run.py`
- Test: `backend/app/tests/test_runner.py`

- [ ] **Step 1: Add failing concurrency selection test**

Append to `backend/app/tests/test_runner.py`:

```python
def test_resolve_targets_for_all_enabled_switches(client: TestClient, auth_headers: dict[str, str]) -> None:
    site = client.post("/inventory/sites", json={"name": "HQ"}, headers=auth_headers).json()
    client.post("/inventory/switches", json={"site_id": site["id"], "name": "enabled", "host": "10.0.0.1", "enabled": True}, headers=auth_headers)
    client.post("/inventory/switches", json={"site_id": site["id"], "name": "disabled", "host": "10.0.0.2", "enabled": False}, headers=auth_headers)
    switches = client.get("/inventory/switches", headers=auth_headers).json()
    assert [switch["name"] for switch in switches if switch["enabled"]] == ["enabled"]
```

- [ ] **Step 2: Run runner test suite**

Run:

```bash
cd backend
uv run pytest app/tests/test_runner.py app/tests/test_inventory.py -q
```

Expected: PASS for inventory target behavior and existing runner behavior before API expansion.

- [ ] **Step 3: Add run result schemas**

Append to `backend/app/schemas/run.py`:

```python
class DeviceRunResultRead(BaseModel):
    id: int
    run_id: int
    switch_id: int
    status: str
    logs: str
    output: str
    error: str | None
```

- [ ] **Step 4: Expand runs API to create device rows and expose results**

Append to `backend/app/api/runs.py`:

```python
from app.models.run import DeviceRunResult
from app.schemas.run import DeviceRunResultRead


@router.get("/{run_id}/results", response_model=list[DeviceRunResultRead])
def run_results(
    run_id: int,
    session: Session = Depends(get_session),
    _: AppUser = Depends(get_current_user),
) -> list[DeviceRunResultRead]:
    results = session.exec(select(DeviceRunResult).where(DeviceRunResult.run_id == run_id)).all()
    return [DeviceRunResultRead.model_validate(result, from_attributes=True) for result in results]
```

Inside `create_run`, after `session.refresh(run)`, add:

```python
    query = select(Switch)
    if payload.all_enabled:
        query = query.where(Switch.enabled == True)  # noqa: E712
    elif payload.site_ids:
        query = query.where(Switch.site_id.in_(payload.site_ids))
    elif payload.switch_ids:
        query = query.where(Switch.id.in_(payload.switch_ids))
    else:
        raise HTTPException(status_code=400, detail="Select at least one target")

    targets = session.exec(query).all()
    for switch in targets:
        session.add(DeviceRunResult(run_id=run.id or 0, switch_id=switch.id or 0, status="pending"))
    session.commit()
```

- [ ] **Step 5: Run backend tests**

Run:

```bash
cd backend
uv run pytest -q
```

Expected: PASS.

- [ ] **Step 6: Commit run results**

```bash
git add backend/app
git commit -m "feat: persist run device results"
```

## Task 12: Connected Frontend Forms

**Files:**
- Modify: `frontend/src/api/client.ts`
- Modify: `frontend/src/components/Settings.tsx`
- Modify: `frontend/src/components/Inventory.tsx`
- Modify: `frontend/src/components/ScriptLibrary.tsx`
- Modify: `frontend/src/components/AiScriptCreator.tsx`
- Modify: `frontend/src/components/RunLauncher.tsx`
- Modify: `frontend/src/components/RunHistory.tsx`
- Test: `frontend/tests/app.test.tsx`

- [ ] **Step 1: Add API helper methods**

Append methods inside `ApiClient` in `frontend/src/api/client.ts`:

```ts
  get<T>(path: string): Promise<T> {
    return this.request<T>(path);
  }

  post<T>(path: string, body: unknown): Promise<T> {
    return this.request<T>(path, { method: "POST", body: JSON.stringify(body) });
  }

  put<T>(path: string, body: unknown): Promise<T> {
    return this.request<T>(path, { method: "PUT", body: JSON.stringify(body) });
  }
```

- [ ] **Step 2: Replace settings screen with connected form**

Replace `frontend/src/components/Settings.tsx`:

```tsx
import { FormEvent, useState } from "react";
import { ApiClient } from "../api/client";

export function Settings({ client }: { client: ApiClient }) {
  const [tacacsUsername, setTacacsUsername] = useState("");
  const [tacacsPassword, setTacacsPassword] = useState("");
  const [selectedAiProvider, setSelectedAiProvider] = useState("openai");
  const [openaiApiKey, setOpenaiApiKey] = useState("");
  const [deepseekApiKey, setDeepseekApiKey] = useState("");
  const [saved, setSaved] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    await client.put("/settings", {
      tacacs_username: tacacsUsername,
      tacacs_password: tacacsPassword,
      selected_ai_provider: selectedAiProvider,
      openai_api_key: openaiApiKey,
      deepseek_api_key: deepseekApiKey
    });
    setSaved(true);
  }

  return (
    <section>
      <h2>Settings</h2>
      <form className="form-grid" onSubmit={submit}>
        <input placeholder="TACACS username" value={tacacsUsername} onChange={(event) => setTacacsUsername(event.target.value)} />
        <input placeholder="TACACS password" type="password" value={tacacsPassword} onChange={(event) => setTacacsPassword(event.target.value)} />
        <select value={selectedAiProvider} onChange={(event) => setSelectedAiProvider(event.target.value)}>
          <option value="openai">OpenAI</option>
          <option value="deepseek">DeepSeek</option>
        </select>
        <input placeholder="OpenAI API key" type="password" value={openaiApiKey} onChange={(event) => setOpenaiApiKey(event.target.value)} />
        <input placeholder="DeepSeek API key" type="password" value={deepseekApiKey} onChange={(event) => setDeepseekApiKey(event.target.value)} />
        <button type="submit">Save settings</button>
      </form>
      {saved && <p>Settings saved.</p>}
    </section>
  );
}
```

- [ ] **Step 3: Replace inventory screen with manual site/switch forms**

Replace `frontend/src/components/Inventory.tsx`:

```tsx
import { FormEvent, useEffect, useState } from "react";
import { ApiClient } from "../api/client";
import { Site, SwitchDevice } from "../api/types";

export function Inventory({ client }: { client: ApiClient }) {
  const [sites, setSites] = useState<Site[]>([]);
  const [switches, setSwitches] = useState<SwitchDevice[]>([]);
  const [siteName, setSiteName] = useState("");
  const [switchName, setSwitchName] = useState("");
  const [host, setHost] = useState("");
  const [siteId, setSiteId] = useState<number | "">("");

  async function load() {
    setSites(await client.get<Site[]>("/inventory/sites"));
    setSwitches(await client.get<SwitchDevice[]>("/inventory/switches"));
  }

  useEffect(() => { void load(); }, []);

  async function addSite(event: FormEvent) {
    event.preventDefault();
    await client.post("/inventory/sites", { name: siteName });
    setSiteName("");
    await load();
  }

  async function addSwitch(event: FormEvent) {
    event.preventDefault();
    await client.post("/inventory/switches", { site_id: siteId, name: switchName, host });
    setSwitchName("");
    setHost("");
    await load();
  }

  return (
    <section>
      <h2>Inventory</h2>
      <form className="inline-form" onSubmit={addSite}>
        <input placeholder="Site name" value={siteName} onChange={(event) => setSiteName(event.target.value)} />
        <button type="submit">Add site</button>
      </form>
      <form className="inline-form" onSubmit={addSwitch}>
        <select value={siteId} onChange={(event) => setSiteId(Number(event.target.value))}>
          <option value="">Select site</option>
          {sites.map((site) => <option key={site.id} value={site.id}>{site.name}</option>)}
        </select>
        <input placeholder="Switch name" value={switchName} onChange={(event) => setSwitchName(event.target.value)} />
        <input placeholder="Hostname or IP" value={host} onChange={(event) => setHost(event.target.value)} />
        <button type="submit">Add switch</button>
      </form>
      <table><tbody>{switches.map((item) => <tr key={item.id}><td>{item.name}</td><td>{item.host}</td><td>{item.device_type}</td></tr>)}</tbody></table>
    </section>
  );
}
```

- [ ] **Step 4: Run frontend validation**

Run:

```bash
cd frontend
npm run test
npm run build
```

Expected: PASS.

- [ ] **Step 5: Commit connected frontend**

```bash
git add frontend
git commit -m "feat: connect frontend operational forms"
```

## Self-Review

Spec coverage:

- Local Windows app: Task 9.
- Multiple app accounts: Task 2.
- Per-user TACACS credentials and AI keys: Task 3.
- Cisco IOS/IOS-XE inventory by site: Task 4.
- Manual and CSV inventory: Tasks 4 and 10.
- Shared script library: Task 5.
- AI script creation with OpenAI/DeepSeek: Task 6.
- Run launcher and concurrency: Tasks 7, 11, and 12.
- Live output and saved logs: Tasks 7 and 11.
- Connected frontend screens: Tasks 8 and 12.
