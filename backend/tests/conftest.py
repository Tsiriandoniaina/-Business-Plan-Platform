"""Fixtures partagées pour la suite de tests (requises par pytest-flask).

`pytest-flask` s'appuie sur une fixture `app` fournie par l'utilisateur — elle
n'existait pas, ce qui faisait échouer TOUTE la suite de tests avant même
l'exécution ("fixture 'app' not found"). Chaque test reçoit une base SQLite en
mémoire fraîchement créée pour rester isolé des autres tests.
"""
from __future__ import annotations

import pytest

from app import create_app
from app.extensions import db as _db


@pytest.fixture
def app():
    application = create_app("testing")

    with application.app_context():
        _db.create_all()
        yield application
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def db(app):
    return _db
