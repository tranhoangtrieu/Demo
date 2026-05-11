"""Helpers for API test scripts: safe console output + request/response preview."""

from __future__ import annotations

import json
from typing import Any


def preview_json(data: Any, max_len: int = 480) -> str:
    try:
        s = json.dumps(data, ensure_ascii=True, default=str)
    except TypeError:
        s = str(data)
    if len(s) > max_len:
        return s[: max_len - 3] + "..."
    return s


def log_api_call(
    *,
    test_case: str,
    step: str,
    method: str,
    path: str,
    status_code: int,
    request: Any = None,
    response_body: Any | None = None,
    response_note: str | None = None,
    detail: bool,
) -> None:
    """Print one API under a test case (ASCII-only for Windows cp1252)."""
    prefix = f"[{test_case}]"
    print(f"  {prefix} {step}")
    print(f"    -> {method} {path}  HTTP {status_code}")
    if not detail:
        return
    if request is not None:
        print(f"    request: {preview_json(request)}")
    if response_note:
        print(f"    response: {response_note}")
    elif response_body is not None:
        print(f"    response body: {preview_json(response_body)}")
