import importlib


def test_api_deps_factories_return_services(db_session):
    deps = importlib.import_module("app.api.deps")
    importlib.reload(deps)

    u = deps.get_user_service(session=db_session)
    n = deps.get_news_service(session=db_session)
    c = deps.get_comment_service(session=db_session)

    assert u.__class__.__name__.endswith("UserService")
    assert n.__class__.__name__.endswith("NewsService")
    assert c.__class__.__name__.endswith("CommentService")
