"""
Purpose:
    Provide structured JSON logging for ingestion, routing, and I/O.
Inputs:
    Message string and optional key/value fields.
Outputs:
    JSON log line with timestamp.
Public API:
    log_info, log_error, log_ingestion, log_routing, log_io
Dependencies:
    json, datetime.
Implementation details:
    - Emit JSON with UTC timestamp, level, component, message, and extra fields.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Any, Mapping


def _emit(level: str, component: str, message: str, fields: Mapping[str, Any]) -> None:
    payload = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "component": component,
        "message": message,
    }
    payload.update(fields)
    print(json.dumps(payload, separators=(",", ":"), sort_keys=True))


def log_info(component: str, message: str, **fields: Any) -> None:
    _emit("info", component, message, fields)


def log_error(component: str, message: str, **fields: Any) -> None:
    _emit("error", component, message, fields)


def log_ingestion(message: str, **fields: Any) -> None:
    _emit("info", "ingestion", message, fields)


def log_routing(message: str, **fields: Any) -> None:
    _emit("info", "routing", message, fields)


def log_io(message: str, **fields: Any) -> None:
    _emit("info", "io", message, fields)
