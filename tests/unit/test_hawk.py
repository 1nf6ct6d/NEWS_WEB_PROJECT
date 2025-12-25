import importlib


def test_hawk_init_without_token(monkeypatch):
    hawk = importlib.import_module("app.observability.hawk")
    importlib.reload(hawk)

    monkeypatch.delenv("HAWK_TOKEN", raising=False)
    monkeypatch.delenv("HAWK_COLLECTOR_ENDPOINT", raising=False)

    res = hawk.init_hawk()
    assert res is None
    assert hawk._hawk is None


def test_hawk_init_with_token_and_endpoint(monkeypatch):
    hawk = importlib.import_module("app.observability.hawk")
    importlib.reload(hawk)

    class DummyHawk:
        def __init__(self, arg):
            self.arg = arg
            self.sent = []

        def send(self, exc, context, user):
            self.sent.append((exc, context, user))

    monkeypatch.setattr(hawk, "Hawk", DummyHawk)

    monkeypatch.setenv("HAWK_TOKEN", "token123")
    monkeypatch.setenv("HAWK_COLLECTOR_ENDPOINT", "http://collector")

    res = hawk.init_hawk()
    assert res is not None
    assert isinstance(res, DummyHawk)
    assert isinstance(res.arg, dict)
    assert res.arg["token"] == "token123"
    assert res.arg["collector_endpoint"] == "http://collector"


def test_hawk_init_with_token_without_endpoint(monkeypatch):
    hawk = importlib.import_module("app.observability.hawk")
    importlib.reload(hawk)

    class DummyHawk:
        def __init__(self, arg):
            self.arg = arg

        def send(self, exc, context, user):
            pass

    monkeypatch.setattr(hawk, "Hawk", DummyHawk)

    monkeypatch.setenv("HAWK_TOKEN", "token456")
    monkeypatch.delenv("HAWK_COLLECTOR_ENDPOINT", raising=False)

    res = hawk.init_hawk()
    assert res is not None
    assert isinstance(res, DummyHawk)
    assert res.arg == "token456"


def test_send_exception_sends_when_initialized(monkeypatch):
    hawk = importlib.import_module("app.observability.hawk")
    importlib.reload(hawk)

    class DummyHawk:
        def __init__(self, arg):
            self.arg = arg
            self.calls = []

        def send(self, exc, context, user):
            self.calls.append((exc, context, user))

    monkeypatch.setattr(hawk, "Hawk", DummyHawk)

    monkeypatch.setenv("HAWK_TOKEN", "token789")
    monkeypatch.delenv("HAWK_COLLECTOR_ENDPOINT", raising=False)

    hawk.init_hawk()

    e = ValueError("boom")
    hawk.send_exception(e, context={"a": 1}, user={"id": 10})

    assert hawk._hawk is not None
    assert len(hawk._hawk.calls) == 1
    exc, ctx, usr = hawk._hawk.calls[0]
    assert isinstance(exc, ValueError)
    assert ctx == {"a": 1}
    assert usr == {"id": 10}


def test_send_exception_is_safe_when_send_raises(monkeypatch):
    hawk = importlib.import_module("app.observability.hawk")
    importlib.reload(hawk)

    class BadHawk:
        def __init__(self, arg):
            pass

        def send(self, exc, context, user):
            raise RuntimeError("send failed")

    monkeypatch.setattr(hawk, "Hawk", BadHawk)

    monkeypatch.setenv("HAWK_TOKEN", "token000")
    monkeypatch.delenv("HAWK_COLLECTOR_ENDPOINT", raising=False)

    hawk.init_hawk()

    hawk.send_exception(Exception("x"))
    
def test_send_exception_noop_when_not_initialized(monkeypatch):
    import importlib

    hawk = importlib.import_module("app.observability.hawk")
    importlib.reload(hawk)

    monkeypatch.delenv("HAWK_TOKEN", raising=False)
    monkeypatch.delenv("HAWK_COLLECTOR_ENDPOINT", raising=False)
    hawk.init_hawk() 

    hawk.send_exception(Exception("x"))

