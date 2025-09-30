import os
import sys
from pathlib import Path

import pytest

os.environ.setdefault('DATABASE_URL', 'sqlite:///:memory:')

sys.path.append(str(Path(__file__).resolve().parents[2]))

from backend import create_app
from backend.extensions import db


@pytest.fixture()
def app():
    os.environ.setdefault('FLASK_ENV', 'development')
    os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
    app = create_app('development')
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI='sqlite:///:memory:',
        SESSION_ENCRYPTION_KEY='bbJxo-X8g_yydtt4J9lLE1AXMPfcOZoCTsh9FoGHCqU=',
        DATA_ENCRYPTION_KEY='HaoZLmnRO74uCbk-vmDXIEzOgYJIPBeqzPcTwfqS1L0=',
        WTF_CSRF_ENABLED=False,
    )
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()
