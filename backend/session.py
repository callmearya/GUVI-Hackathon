import json
import typing as t
from base64 import urlsafe_b64encode

from cryptography.fernet import Fernet, InvalidToken
from flask.sessions import SecureCookieSessionInterface, SessionMixin
from werkzeug.datastructures import CallbackDict


class EncryptedSession(CallbackDict, SessionMixin):
    def __init__(self, initial=None):
        def on_update(self):
            self.modified = True

        super().__init__(initial, on_update=on_update)
        self.modified = False


class EncryptedSessionInterface(SecureCookieSessionInterface):
    session_class = EncryptedSession

    def __init__(self, app=None):
        self.serializer_cache: dict[str, Fernet] = {}
        if app:
            self.init_app(app)

    def init_app(self, app):
        app.session_interface = self

    def _get_encryptor(self, app):
        key = app.config.get("SESSION_ENCRYPTION_KEY")
        if not key:
            raise RuntimeError("SESSION_ENCRYPTION_KEY not configured")
        if isinstance(key, str):
            key = key.encode()
        cache_key = key.decode() if isinstance(key, bytes) else key
        encryptor = self.serializer_cache.get(cache_key)
        if not encryptor:
            normalized = key
            if len(key) != 44:
                normalized = urlsafe_b64encode(key[:32].ljust(32, b"0"))
            encryptor = Fernet(normalized)
            self.serializer_cache[cache_key] = encryptor
        return encryptor

    def open_session(self, app, request):
        encryptor = self._get_encryptor(app)
        cookie_name = self.get_cookie_name(app)
        val = request.cookies.get(cookie_name)
        if not val:
            return self.session_class()
        try:
            data = encryptor.decrypt(val.encode(), ttl=int(app.permanent_session_lifetime.total_seconds()))
            payload = json.loads(data.decode())
            return self.session_class(payload)
        except (InvalidToken, ValueError):
            return self.session_class()

    def save_session(self, app, session, response):
        cookie_name = self.get_cookie_name(app)
        if not session:
            if session.modified:
                response.delete_cookie(
                    cookie_name,
                    path=self.get_cookie_path(app),
                    domain=self.get_cookie_domain(app),
                )
            return
        encryptor = self._get_encryptor(app)
        payload = json.dumps(dict(session), ensure_ascii=True).encode()
        sealed = encryptor.encrypt(payload)
        response.set_cookie(
            cookie_name,
            sealed.decode(),
            httponly=True,
            secure=app.config.get("SESSION_COOKIE_SECURE", True),
            samesite=app.config.get("SESSION_COOKIE_SAMESITE", "Strict"),
            path=self.get_cookie_path(app),
            domain=self.get_cookie_domain(app),
            max_age=int(app.permanent_session_lifetime.total_seconds()),
        )
