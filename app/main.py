from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
import logging

import os
import time
import structlog
from starlette.requests import Request
from starlette.responses import Response
from fastapi import HTTPException

from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from app.observability.logging import (
    setup_structlog,
    new_request_id,
    bind_request_context,
    clear_request_context,
)
from app.observability.metrics import (
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
    dump_metrics_json,
)
from app.observability.hawk import init_hawk, send_exception

from app.api.routers.auth import router as auth_router
from app.api.routers.users import router as users_router
from app.api.routers.news import router as news_router
from app.api.routers.comments import router as comments_router

from app.core.auth_deps import get_current_user, require_role
from app.models.user import UserRole

import sentry_sdk


sentry_sdk.init(
    dsn=os.getenv("https://10b31391f31ce8e60953378f444e6997@o4510539395497984.ingest.de.sentry.io/4510539401592912"),
    send_default_pii=True,
)


setup_structlog()
init_hawk()
log = structlog.get_logger("app")

app = FastAPI(title="News API")

@app.get("/sentry-debug")
async def trigger_error():
    1 / 0


@app.middleware("http")
async def observability_middleware(request: Request, call_next):
    request_id = new_request_id()
    path_template = request.url.path
    method = request.method
    client_ip = request.client.host if request.client else None

    bind_request_context(
        request_id=request_id,
        method=method,
        path=path_template,
        client_ip=client_ip,
    )

    start = time.perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response

    except HTTPException as e:
        status_code = e.status_code
        structlog.get_logger("http").warning(
            "http_exception",
            status_code=status_code,
            detail=getattr(e, "detail", None),
        )
        raise

    except Exception as e:
        structlog.get_logger("http").error("unhandled_exception", error=str(e), exc_info=True)
        send_exception(e, context={"path": str(request.url.path), "method": method})
        raise

    finally:
        elapsed = time.perf_counter() - start

        try:
            route = request.scope.get("route")
            if route and getattr(route, "path", None):
                path_template = route.path
        except Exception:
            pass

        HTTP_REQUESTS_TOTAL.labels(method=method, path=path_template, status_code=str(status_code)).inc()
        HTTP_REQUEST_DURATION_SECONDS.labels(method=method, path=path_template).observe(elapsed)

        structlog.get_logger("http").info(
            "request",
            status_code=status_code,
            duration_ms=int(elapsed * 1000),
        )

        metrics_path = os.getenv("METRICS_JSON_PATH", "./metrics/metrics.json")
        try:
            dump_metrics_json(metrics_path)
        except Exception:
            structlog.get_logger("metrics").warning("metrics_dump_failed", exc_info=True)

        clear_request_context()


@app.get("/metrics")
def metrics():
    data = generate_latest()
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "http://127.0.0.1", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/ping")
def ping():
    return {"message": "pong"}

@app.get("/")
def root():
    return {"message": "Welcome to News API"}

app.include_router(auth_router)

app.include_router(
    users_router,
    dependencies=[Depends(require_role(UserRole.admin))],
)

app.include_router(
    news_router,
    dependencies=[Depends(get_current_user)],
)
app.include_router(
    comments_router,
    dependencies=[Depends(get_current_user)],
)
