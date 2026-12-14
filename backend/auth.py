
import os
import json
import time
import hmac
import hashlib
import base64

from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


security = HTTPBearer(auto_error=False)

TOKEN_LIFETIME = 8 * 60 * 60  # 8 hours


def _get_secret():
    secret = os.getenv("APP_AUTH_SECRET")
    if not secret:
        raise RuntimeError("APP_AUTH_SECRET is not configured.")
    return secret.encode("utf-8")


def _encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


def verify_login_password(password: str) -> bool:
    expected = os.getenv("APP_LOGIN_PASSWORD")

    if not expected:
        raise RuntimeError("APP_LOGIN_PASSWORD is not configured.")

    return hmac.compare_digest(password, expected)


def create_access_token() -> str:
    payload = {
        "sub": "admin",
        "exp": int(time.time()) + TOKEN_LIFETIME
    }

    encoded_payload = _encode(
        json.dumps(payload, separators=(",", ":")).encode("utf-8")
    )

    signature = hmac.new(
        _get_secret(),
        encoded_payload.encode("ascii"),
        hashlib.sha256
    ).digest()

    return encoded_payload + "." + _encode(signature)


def require_auth(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        encoded_payload, encoded_signature = credentials.credentials.split(".")

        expected_signature = hmac.new(
            _get_secret(),
            encoded_payload.encode("ascii"),
            hashlib.sha256
        ).digest()

        supplied_signature = _decode(encoded_signature)

        if not hmac.compare_digest(expected_signature, supplied_signature):
            raise ValueError("Invalid signature")

        payload = json.loads(_decode(encoded_payload))

        if payload.get("sub") != "admin":
            raise ValueError("Invalid subject")

        if int(payload.get("exp", 0)) <= int(time.time()):
            raise ValueError("Token expired")

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return payload
