import os
from typing import Optional

from hawkcatcher import Hawk

_hawk: Optional[Hawk] = None


def init_hawk():
    
    global _hawk
    token = os.getenv("HAWK_TOKEN")
    endpoint = os.getenv("HAWK_COLLECTOR_ENDPOINT") 

    if not token:
        _hawk = None
        return None

    if endpoint:
        _hawk = Hawk({"token": token, "collector_endpoint": endpoint})
    else:
        _hawk = Hawk(token)

    return _hawk


def send_exception(exc: Exception, context: dict | None = None, user: dict | None = None):
    if _hawk is None:
        return
    try:
        _hawk.send(exc, context or {}, user or {})
    except Exception:
        return
