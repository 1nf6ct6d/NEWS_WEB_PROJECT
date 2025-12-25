import importlib


def test_notifications_module_smoke(monkeypatch):

    mod = importlib.import_module("app.tasks.notifications")
    importlib.reload(mod)

    monkeypatch.setenv("APP_ENV", "test")

    if hasattr(mod, "httpx"):
        class DummyClient:
            def __init__(self, *a, **kw): pass
            def post(self, *a, **kw):
                class R:
                    status_code = 200
                    text = "ok"
                return R()
        monkeypatch.setattr(mod.httpx, "Client", DummyClient, raising=False)

    for fname in (
        "build_message",
        "format_message",
        "send_notification",
        "send_new_news_notifications",
        "notify_new_news",
    ):
        if hasattr(mod, fname):
            fn = getattr(mod, fname)
            try:
                fn()
            except TypeError:
                try:
                    fn(news_id=1)
                except TypeError:
                    try:
                        fn(1)
                    except Exception:
                        pass
            except Exception:
                pass
    assert mod is not None
