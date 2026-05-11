"""
Kiểm thử API qua HTTP (server phải đang chạy).

  python scripts/test_all_apis.py
  $env:BASE_URL="http://127.0.0.1:8000"
  $env:API_TEST_DETAIL="0"   # tat log request/response chi tiet (chi con dong OK + case)

Log gom: ten TEST CASE, tung buoc (#N), method/path, HTTP status, request JSON (neu co),
response JSON rut gon (hoac ghi chu file stream).
"""

from __future__ import annotations

import io
import os
import sys
import time
from typing import Any

import httpx

_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from api_flow import run_full_api_flow
from test_api_logging import log_api_call

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000").rstrip("/")
DETAIL = os.getenv("API_TEST_DETAIL", "1").lower() not in ("0", "false", "no")

SMOKE_PATHS = [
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

_CURRENT_CASE = ""
_STEP = 0


def begin_case(name: str) -> None:
    global _CURRENT_CASE, _STEP
    _CURRENT_CASE = name
    _STEP = 0
    print(f"\n========== TEST CASE: {name} ==========")


def _next_step(title: str) -> str:
    global _STEP
    _STEP += 1
    return f"#{_STEP} {title}"


def _rid() -> str:
    return str(int(time.time() * 1000))


def _post_ok(
    client: httpx.Client,
    path: str,
    payload: dict[str, Any],
    title: str,
) -> dict[str, Any]:
    r = client.post(path, json=payload)
    print(f"OK {r.status_code}  POST    {path}")
    assert r.status_code in (200, 201), f"{path} -> {r.status_code}: {r.text}"
    data = r.json()
    log_api_call(
        test_case=_CURRENT_CASE,
        step=_next_step(title),
        method="POST",
        path=path,
        status_code=r.status_code,
        request=payload,
        response_body=data,
        detail=DETAIL,
    )
    return data


def _get_log(
    client: httpx.Client,
    path: str,
    title: str,
    *,
    expected: int = 200,
    response_note: str | None = None,
) -> httpx.Response:
    r = client.get(path)
    print(f"OK {r.status_code}  GET     {path}")
    assert r.status_code == expected, f"{path} -> {r.status_code}\n{r.text[:800]}"
    note = response_note
    body: Any = None
    if note is None and DETAIL:
        if path.startswith("/thesis-attachments/") and path.endswith("/download"):
            note = f"file stream ct={r.headers.get('content-type', '')!r}"
        else:
            try:
                raw = r.json()
                if isinstance(raw, list):
                    body = {"list_total": len(raw), "sample_first_items": raw[:2]}
                else:
                    body = raw
            except Exception:
                note = (r.text or "")[:200]
    log_api_call(
        test_case=_CURRENT_CASE,
        step=_next_step(title),
        method="GET",
        path=path,
        status_code=r.status_code,
        response_body=body if note is None else None,
        response_note=note,
        detail=DETAIL,
    )
    return r


def _put_log(
    client: httpx.Client,
    path: str,
    payload: dict[str, Any],
    title: str,
    *,
    expected: int = 200,
) -> httpx.Response:
    r = client.put(path, json=payload)
    print(f"OK {r.status_code}  PUT     {path}")
    assert r.status_code == expected, f"{path} -> {r.status_code}: {r.text}"
    log_api_call(
        test_case=_CURRENT_CASE,
        step=_next_step(title),
        method="PUT",
        path=path,
        status_code=r.status_code,
        request=payload,
        response_body=r.json() if r.status_code == expected and expected != 204 else None,
        detail=DETAIL,
    )
    return r


def _delete_log(client: httpx.Client, path: str, title: str) -> None:
    r = client.delete(path)
    print(f"OK {r.status_code}  DELETE  {path}")
    assert r.status_code == 204, f"{path} -> {r.status_code}: {r.text}"
    log_api_call(
        test_case=_CURRENT_CASE,
        step=_next_step(title),
        method="DELETE",
        path=path,
        status_code=r.status_code,
        response_note="no content",
        detail=DETAIL,
    )


def run_smoke_get(client: httpx.Client) -> None:
    begin_case("smoke_get")
    for path in SMOKE_PATHS:
        _get_log(client, path, f"smoke {path}")


def scenario_khoa_nganh_loc_theo_khoa_va_giam_sat(client: httpx.Client) -> None:
    begin_case("faculty_major_supervisor_chain")
    run = _rid()
    _get_log(client, "/health", "health check")

    fac = _post_ok(client, "/faculties", {"code": f"KH_{run}", "name": "Khoa Test"}, "create faculty")
    fid = fac["id"]

    mj = _post_ok(
        client,
        "/majors",
        {"faculty_id": fid, "code": f"CN_{run}", "name": "Cong nghe"},
        "create major",
    )
    mid = mj["id"]

    r_majors = _get_log(client, f"/majors?faculty_id={fid}", "list majors by faculty")
    assert f"CN_{run}" in {m["code"] for m in r_majors.json()}

    sup = _post_ok(
        client,
        "/supervisors",
        {
            "faculty_id": fid,
            "full_name": "Nguyen Van A",
            "email": f"gv.{run}@test.edu",
            "phone": "0901000000",
            "academic_title": "PGS",
        },
        "create supervisor",
    )
    sid = sup["id"]

    r_sup = _get_log(client, f"/supervisors?faculty_id={fid}", "list supervisors by faculty")
    assert any(s["id"] == sid for s in r_sup.json())

    r_one = _get_log(client, f"/supervisors/{sid}", "get supervisor by id")
    assert r_one.json()["email"] == f"gv.{run}@test.edu"

    _put_log(client, f"/supervisors/{sid}", {"phone": "0911222333"}, "update supervisor phone")

    _delete_log(client, f"/supervisors/{sid}", "delete supervisor")
    _delete_log(client, f"/majors/{mid}", "delete major")
    _delete_log(client, f"/faculties/{fid}", "delete faculty")
    print("PASS")


def scenario_de_tai_loc_query_va_dang_ky_duyet(client: httpx.Client) -> None:
    begin_case("thesis_topic_registration_approve")
    run = _rid()
    fac = _post_ok(client, "/faculties", {"code": f"F_{run}", "name": "Faculty"}, "create faculty")
    mj = _post_ok(
        client,
        "/majors",
        {"faculty_id": fac["id"], "code": f"M_{run}", "name": "Major"},
        "create major",
    )
    sup = _post_ok(
        client,
        "/supervisors",
        {
            "faculty_id": fac["id"],
            "full_name": "GV",
            "email": f"e{run}@x.edu",
            "phone": "0900000001",
            "academic_title": "TS",
        },
        "create supervisor",
    )
    st = _post_ok(
        client,
        "/students",
        {
            "student_code": f"SV{run}",
            "full_name": "Tran Van B",
            "email": f"sv.{run}@stu.edu",
            "phone": "0933000000",
            "class_name": "DI21",
            "enrollment_year": 2024,
            "major_id": mj["id"],
        },
        "create student",
    )

    topic = _post_ok(
        client,
        "/thesis-topics",
        {
            "title": "Chatbot hoc tap",
            "summary": None,
            "research_field": "NLP",
            "academic_year": "2026-2027",
            "semester": "HK2",
            "status": "open",
            "max_slots": 2,
            "supervisor_id": sup["id"],
            "major_id": mj["id"],
        },
        "create thesis topic",
    )
    tid = topic["id"]

    r_year = _get_log(client, "/thesis-topics?academic_year=2026-2027", "filter topics by academic year")
    assert any(t["id"] == tid for t in r_year.json())

    r_sup_f = _get_log(
        client,
        f"/thesis-topics?supervisor_id={sup['id']}",
        "filter topics by supervisor_id",
    )
    assert any(t["id"] == tid for t in r_sup_f.json())

    reg = _post_ok(
        client,
        "/thesis-registrations",
        {
            "thesis_topic_id": tid,
            "student_id": st["id"],
            "status": "pending",
            "note": "xin dang ky",
        },
        "create registration pending",
    )
    rid = reg["id"]

    r_list = _get_log(
        client,
        f"/thesis-registrations?student_id={st['id']}",
        "list registrations by student",
    )
    assert any(x["id"] == rid for x in r_list.json())

    r_appr = _put_log(
        client,
        f"/thesis-registrations/{rid}",
        {"status": "approved", "note": "dong y"},
        "approve registration",
    )
    assert r_appr.json()["status"] == "approved"

    _delete_log(client, f"/thesis-registrations/{rid}", "delete registration")
    _delete_log(client, f"/thesis-topics/{tid}", "delete topic")
    _delete_log(client, f"/students/{st['id']}", "delete student")
    _delete_log(client, f"/supervisors/{sup['id']}", "delete supervisor")
    _delete_log(client, f"/majors/{mj['id']}", "delete major")
    _delete_log(client, f"/faculties/{fac['id']}", "delete faculty")
    print("PASS")


def scenario_dinh_kem_download_milestone_review(client: httpx.Client) -> None:
    begin_case("attachment_milestone_review")
    run = _rid()
    fac = _post_ok(client, "/faculties", {"code": f"FX_{run}", "name": "FX"}, "create faculty")
    mj = _post_ok(
        client,
        "/majors",
        {"faculty_id": fac["id"], "code": f"MX_{run}", "name": "MX"},
        "create major",
    )
    sup = _post_ok(
        client,
        "/supervisors",
        {
            "faculty_id": fac["id"],
            "full_name": "GV2",
            "email": f"g2.{run}@x.edu",
            "phone": "0900000002",
            "academic_title": "TS",
        },
        "create supervisor",
    )
    st = _post_ok(
        client,
        "/students",
        {
            "student_code": f"S2{run}",
            "full_name": "Le Thi C",
            "email": f"s2.{run}@stu.edu",
            "phone": "0944000000",
            "class_name": "DI22",
            "enrollment_year": 2025,
            "major_id": mj["id"],
        },
        "create student",
    )
    topic = _post_ok(
        client,
        "/thesis-topics",
        {
            "title": "Web app",
            "summary": "demo",
            "research_field": "Web",
            "academic_year": "2025-2026",
            "semester": "HK1",
            "status": "open",
            "max_slots": 3,
            "supervisor_id": sup["id"],
            "major_id": mj["id"],
        },
        "create topic",
    )
    reg = _post_ok(
        client,
        "/thesis-registrations",
        {
            "thesis_topic_id": topic["id"],
            "student_id": st["id"],
            "status": "approved",
            "note": "ok",
        },
        "create registration approved",
    )
    reg_id = reg["id"]

    mp_payload = {
        "thesis_registration_id": str(reg_id),
        "note": "bao cao",
        "file": "bao_cao.pdf (bytes)",
    }
    up = client.post(
        "/thesis-attachments",
        data={"thesis_registration_id": str(reg_id), "note": "bao cao"},
        files={
            "file": (
                "bao_cao.pdf",
                io.BytesIO(b"%PDF-1.4\nfake content\n"),
                "application/pdf",
            )
        },
    )
    print(f"OK {up.status_code}  POST    /thesis-attachments")
    assert up.status_code in (200, 201)
    att_id = up.json()["id"]
    log_api_call(
        test_case=_CURRENT_CASE,
        step=_next_step("multipart upload attachment"),
        method="POST",
        path="/thesis-attachments",
        status_code=up.status_code,
        request=mp_payload,
        response_body=up.json(),
        detail=DETAIL,
    )

    r_att_list = _get_log(
        client,
        f"/thesis-attachments?thesis_registration_id={reg_id}",
        "list attachments",
    )
    assert any(a["id"] == att_id for a in r_att_list.json())

    _get_log(client, f"/thesis-attachments/{att_id}/download", "download attachment")

    ms = _post_ok(
        client,
        "/thesis-milestones",
        {
            "thesis_registration_id": reg_id,
            "title": "Bao cao tien do",
            "sort_order": 1,
            "due_date": "2026-12-01",
            "completed_at": None,
            "note": None,
        },
        "create milestone",
    )
    rv = _post_ok(
        client,
        "/thesis-reviews",
        {
            "thesis_registration_id": reg_id,
            "reviewer_name": "Hoi dong",
            "score": 7.5,
            "comment": "dat",
            "supervisor_id": sup["id"],
        },
        "create review",
    )

    r_ms = _get_log(
        client,
        f"/thesis-milestones?thesis_registration_id={reg_id}",
        "list milestones by registration",
    )
    assert any(m["id"] == ms["id"] for m in r_ms.json())

    r_rv = _get_log(
        client,
        f"/thesis-reviews?thesis_registration_id={reg_id}",
        "list reviews by registration",
    )
    assert any(x["id"] == rv["id"] for x in r_rv.json())

    _delete_log(client, f"/thesis-reviews/{rv['id']}", "delete review")
    _delete_log(client, f"/thesis-milestones/{ms['id']}", "delete milestone")
    _delete_log(client, f"/thesis-attachments/{att_id}", "delete attachment")
    _delete_log(client, f"/thesis-registrations/{reg_id}", "delete registration")
    _delete_log(client, f"/thesis-topics/{topic['id']}", "delete topic")
    _delete_log(client, f"/students/{st['id']}", "delete student")
    _delete_log(client, f"/supervisors/{sup['id']}", "delete supervisor")
    _delete_log(client, f"/majors/{mj['id']}", "delete major")
    _delete_log(client, f"/faculties/{fac['id']}", "delete faculty")
    print("PASS")


def scenario_loi_404_va_trung_ma_khoa(client: httpx.Client) -> None:
    begin_case("errors_404_and_409")
    run = _rid()
    for path, payload, title in [
        ("/faculties/999999", {"name": "X"}, "put missing faculty -> 404"),
        ("/students/999999", {"class_name": "Z"}, "put missing student -> 404"),
    ]:
        r = client.put(path, json=payload)
        print(f"OK {r.status_code}  PUT     {path}")
        assert r.status_code == 404
        log_api_call(
            test_case=_CURRENT_CASE,
            step=_next_step(title),
            method="PUT",
            path=path,
            status_code=r.status_code,
            request=payload,
            response_body=r.json() if r.headers.get("content-type", "").startswith("application/json") else None,
            detail=DETAIL,
        )

    r = client.delete("/majors/999999")
    print(f"OK {r.status_code}  DELETE  /majors/999999")
    assert r.status_code == 404
    log_api_call(
        test_case=_CURRENT_CASE,
        step=_next_step("delete missing major -> 404"),
        method="DELETE",
        path="/majors/999999",
        status_code=r.status_code,
        response_body=r.json() if "json" in r.headers.get("content-type", "") else None,
        detail=DETAIL,
    )

    fac = _post_ok(client, "/faculties", {"code": f"DUP_{run}", "name": "Once"}, "create faculty for duplicate test")
    r_dup = client.post("/faculties", json={"code": f"DUP_{run}", "name": "Twice"})
    print(f"OK {r_dup.status_code}  POST    /faculties (duplicate)")
    assert r_dup.status_code == 409
    log_api_call(
        test_case=_CURRENT_CASE,
        step=_next_step("post duplicate faculty code -> 409"),
        method="POST",
        path="/faculties",
        status_code=r_dup.status_code,
        request={"code": f"DUP_{run}", "name": "Twice"},
        response_body=r_dup.json() if "json" in r_dup.headers.get("content-type", "") else None,
        detail=DETAIL,
    )

    _delete_log(client, f"/faculties/{fac['id']}", "cleanup faculty")
    print("PASS")


def scenario_phan_trang_list_endpoint(client: httpx.Client) -> None:
    begin_case("list_pagination")
    for path in (
        "/students?skip=0&limit=5",
        "/faculties?skip=0&limit=3",
        "/majors?skip=0&limit=10",
        "/supervisors?skip=0&limit=10",
        "/thesis-topics?skip=0&limit=20",
        "/thesis-registrations?skip=0&limit=50",
    ):
        r = _get_log(client, path, f"paginated {path.split('?')[0]}")
        assert isinstance(r.json(), list)
    print("PASS")


def scenario_health(client: httpx.Client) -> None:
    begin_case("health")
    r_h = _get_log(client, "/health", "health json")
    assert r_h.json() == {"status": "ok"}
    print("PASS")


def main() -> int:
    print(f"BASE_URL = {BASE_URL}")
    print(f"API_TEST_DETAIL = {DETAIL} (set API_TEST_DETAIL=0 for shorter log)")
    with httpx.Client(base_url=BASE_URL, timeout=30.0, follow_redirects=True) as client:
        run_smoke_get(client)

        print("\n--- Full CRUD flow (api_flow) ---")
        steps = run_full_api_flow(client, verbose=True, detail=DETAIL, test_case="full_crud_flow")
        print(f"Full flow: {len(steps)} requests OK")

        scenario_khoa_nganh_loc_theo_khoa_va_giam_sat(client)
        scenario_de_tai_loc_query_va_dang_ky_duyet(client)
        scenario_dinh_kem_download_milestone_review(client)
        scenario_loi_404_va_trung_ma_khoa(client)
        scenario_phan_trang_list_endpoint(client)
        scenario_health(client)

    print("\n=== ALL TESTS PASSED ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
