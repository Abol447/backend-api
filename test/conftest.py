import importlib

import pytest


@pytest.fixture(scope="module")
def api(monkeypatch_module):
    monkeypatch_module.setenv("DATABASE_URL", "mysql+pymysql://unused@localhost/unused")
    monkeypatch_module.setenv("SECRET_KEY", "local-test-secret")
    monkeypatch_module.setenv("ALGORITHM", "HS256")
    monkeypatch_module.setenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    from app.core.database import Base

    monkeypatch_module.setattr(Base.metadata, "create_all", lambda **kwargs: None)
    return importlib.import_module("app.main").app


@pytest.fixture(scope="module")
def monkeypatch_module():
    with pytest.MonkeyPatch.context() as patch:
        yield patch
