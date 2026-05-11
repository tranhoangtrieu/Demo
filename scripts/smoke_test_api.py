from __future__ import annotations

import os
from typing import Iterable

import httpx


def iter_endpoints() -> Iterable[str]:
    return [
        "/health",
        "/students",
        "/faculties",
        "/majors",
        "/supervisors",
        "/thesis-topics",
        "/thesis-registrations",
        "/thesis-milestones",
        "/thesis-reviews",
    ]


def main() -> int:
    base_url = os.getenv("BASE_URL", "http://127.0.0.1:8000").rstrip("/")
    ok = True

    with httpx.Client(timeout=10.0, follow_redirects=True) as client:
        for path in iter_endpoints():
            url = f"{base_url}{path}"
            try:
                r = client.get(url)
            except Exception as e:  # noqa: BLE001
                ok = False
                print(f"FAIL {path} -> error: {e}")
                continue

            if r.status_code == 200:
                print(f"PASS {path}")
            else:
                ok = False
                body = r.text
                if len(body) > 500:
                    body = body[:500] + "...(truncated)"
                print(f"FAIL {path} -> {r.status_code}\n{body}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

