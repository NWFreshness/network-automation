"""Encrypt/decrypt user secrets at rest.

Uses Windows DPAPI when available (current-user scoped), otherwise falls back to
Fernet keyed off NETWORK_AUTOMATION_SECRET_KEY. The key must be a urlsafe-base64
32-byte value (generate with `python -c "from cryptography.fernet import Fernet;
print(Fernet.generate_key().decode())"`).
"""

import base64
import os
import sys
from functools import lru_cache

from cryptography.fernet import Fernet


@lru_cache
def _fernet() -> Fernet:
    key = os.environ.get("NETWORK_AUTOMATION_SECRET_KEY")
    if not key:
        raise RuntimeError(
            "NETWORK_AUTOMATION_SECRET_KEY env var is required for secret encryption "
            "on non-Windows hosts. Generate one with Fernet.generate_key()."
        )
    return Fernet(key.encode())


def encrypt_secret(secret: str) -> str:
    raw = secret.encode("utf-8")
    if sys.platform == "win32":
        import win32crypt

        encrypted = win32crypt.CryptProtectData(raw, None, None, None, None, 0)
        return "dpapi:" + base64.b64encode(encrypted).decode("ascii")
    return "fernet:" + _fernet().encrypt(raw).decode("ascii")


def decrypt_secret(encrypted_secret: str) -> str:
    if encrypted_secret.startswith("dpapi:"):
        import win32crypt

        encrypted = base64.b64decode(encrypted_secret.removeprefix("dpapi:"))
        return win32crypt.CryptUnprotectData(encrypted, None, None, None, 0)[1].decode("utf-8")
    if encrypted_secret.startswith("fernet:"):
        token = encrypted_secret.removeprefix("fernet:").encode("ascii")
        return _fernet().decrypt(token).decode("utf-8")
    raise ValueError("Unsupported encrypted secret format")
