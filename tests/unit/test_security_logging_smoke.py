import importlib


def test_security_helpers_smoke():
    sec = importlib.import_module("app.core.security")
    importlib.reload(sec)

    if hasattr(sec, "hash_password") and hasattr(sec, "verify_password"):
        hp = sec.hash_password("Qwerty123!")
        assert isinstance(hp, str) and hp
        assert sec.verify_password("Qwerty123!", hp) is True

    if hasattr(sec, "create_access_token"):
        token = sec.create_access_token({"sub": "1", "role": "user"})
        assert isinstance(token, str) and token


def test_logging_module_import_smoke():
    logmod = importlib.import_module("app.observability.logging")
    importlib.reload(logmod)

    for name in ("init_logging", "setup_logging", "configure_logging"):
        if hasattr(logmod, name):
            getattr(logmod, name)()
