from __future__ import annotations

import json
import os
from base64 import urlsafe_b64encode
from typing import Any

from cryptography.fernet import Fernet
from sqlalchemy.types import TypeDecorator, LargeBinary


class DataEncryptor:
    def __init__(self, key_source: str | bytes):
        if isinstance(key_source, str):
            key_source = key_source.encode()
        if len(key_source) != 44:
            key_source = urlsafe_b64encode(key_source[:32].ljust(32, b"1"))
        self._fernet = Fernet(key_source)

    def encrypt(self, data: bytes) -> bytes:
        return self._fernet.encrypt(data)

    def decrypt(self, token: bytes) -> bytes:
        return self._fernet.decrypt(token)

    @classmethod
    def from_env(cls) -> "DataEncryptor":
        key = os.getenv("DATA_ENCRYPTION_KEY", "".ljust(32, "1"))
        return cls(key)


class EncryptedJSON(TypeDecorator):
    impl = LargeBinary
    cache_ok = True

    def __init__(self, encryptor: DataEncryptor | None = None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.encryptor = encryptor or DataEncryptor.from_env()

    def process_bind_param(self, value: Any, dialect):
        if value is None:
            return value
        payload = json.dumps(value).encode("utf-8")
        return self.encryptor.encrypt(payload)

    def process_result_value(self, value: bytes | None, dialect):
        if value is None:
            return value
        data = self.encryptor.decrypt(value)
        return json.loads(data.decode("utf-8"))


class EncryptedText(TypeDecorator):
    impl = LargeBinary
    cache_ok = True

    def __init__(self, encryptor: DataEncryptor | None = None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.encryptor = encryptor or DataEncryptor.from_env()

    def process_bind_param(self, value: Any, dialect):
        if value is None:
            return value
        if not isinstance(value, bytes):
            value = str(value).encode("utf-8")
        return self.encryptor.encrypt(value)

    def process_result_value(self, value: bytes | None, dialect):
        if value is None:
            return value
        data = self.encryptor.decrypt(value)
        return data.decode("utf-8")
