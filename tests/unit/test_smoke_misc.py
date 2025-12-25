import importlib
import pytest


def test_config_settings_reads_database_url(monkeypatch):

    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@localhost:5432/testdb")
    monkeypatch.setenv("APP_ENV", "test")

    cfg = importlib.import_module("app.config")
    importlib.reload(cfg)

    Settings = getattr(cfg, "Settings", None)
    assert Settings is not None

    s = Settings()
    assert "testdb" in s.DATABASE_URL
    assert s.APP_ENV == "test"


def test_db_get_db_generator_yields_session():

    m = importlib.import_module("app.db")
    assert hasattr(m, "get_db")

    gen = m.get_db()

    session = next(gen)
    assert session is not None
    assert hasattr(session, "close")
    gen.close()
