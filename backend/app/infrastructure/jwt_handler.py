"""
JWTHandler — encode/decode/validate JSON Web Tokens.
"""
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt


class JWTHandler:
    def __init__(self, secret: str, algorithm: str = "HS256", expiry_minutes: int = 1440):
        self.secret = secret
        self.algorithm = algorithm
        self.expiry_minutes = expiry_minutes

    def encode(self, payload: dict) -> str:
        to_encode = payload.copy()
        to_encode["exp"] = self._get_expiry_timestamp()
        return jwt.encode(to_encode, self.secret, algorithm=self.algorithm)

    def decode(self, token: str) -> dict[str, Any]:
        return jwt.decode(token, self.secret, algorithms=[self.algorithm])

    def is_expired(self, token: str) -> bool:
        try:
            self.decode(token)
            return False
        except jwt.ExpiredSignatureError:
            return True

    def _get_expiry_timestamp(self) -> datetime:
        return datetime.now(timezone.utc) + timedelta(minutes=self.expiry_minutes)
