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
