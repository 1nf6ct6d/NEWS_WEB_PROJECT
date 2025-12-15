import json
import os
import time
from typing import Any, Dict, List

from prometheus_client import Counter, Histogram, REGISTRY

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status_code"],
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "path"],
)

USERS_REGISTERED_TOTAL = Counter(
    "users_registered_total",
    "Number of registered users",
)

NEWS_CREATED_TOTAL = Counter(
    "news_created_total",
    "Number of created news",
)

NEWS_NOTIFICATIONS_SENT_TOTAL = Counter(
    "news_notifications_sent_total",
    "Number of sent 'new news' notifications",
)

NEWS_NOTIFICATIONS_FAILED_TOTAL = Counter(
    "news_notifications_failed_total",
    "Number of failed 'new news' notifications",
)


def _registry_to_json() -> List[Dict[str, Any]]:
    
    out: List[Dict[str, Any]] = []
    now = time.time()

    for metric_family in REGISTRY.collect():
        family = {
            "name": metric_family.name,
            "type": metric_family.type,
            "help": metric_family.documentation,
            "timestamp": now,
            "samples": [],
        }

        for s in metric_family.samples:
            family["samples"].append(
                {
                    "name": s.name,
                    "labels": dict(s.labels),
                    "value": s.value,
                }
            )

        out.append(family)

    return out


def dump_metrics_json(filepath: str) -> None:

    data = _registry_to_json()
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)

    tmp_path = filepath + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    os.replace(tmp_path, filepath)
