"""
Luồng kiểm thử API dùng chung (httpx Client hoặc bất kỳ client nào có get/post/put/delete).
"""

from __future__ import annotations

import time
from typing import Any, Protocol

from test_api_logging import log_api_call


class HTTPClient(Protocol):
    def get(self, url: str, **kwargs: Any) -> Any: ...
    def post(self, url: str, **kwargs: Any) -> Any: ...
    def put(self, url: str, **kwargs: Any) -> Any: ...
    def delete(self, url: str, **kwargs: Any) -> Any: ...


def _assert_status(r: Any, expected: set[int], label: str) -> None:
    if r.status_code not in expected:
        body = getattr(r, "text", "") or ""
        if len(body) > 1500:
            body = body[:1500] + "...(truncated)"
        raise AssertionError(f"{label} -> {r.status_code}, expected {sorted(expected)}\n{body}")


def run_full_api_flow(
    client: HTTPClient,
    *,
    verbose: bool = True,
    detail: bool = True,
    test_case: str = "full_crud_flow",
) -> list[str]:
    """
    Tạo dữ liệu mẫu, gọi list/filter, PUT, DELETE.

    detail: log request/response (rút gọn). verbose: in dòng OK + detail.
    test_case: nhãn nhóm log (vd. full_crud_flow).
    """
    steps: list[str] = []
    created: dict[str, Any] = {}
    run_id = str(int(time.time()))
    step_no = [0]

    def _next_step(name: str) -> str:
        step_no[0] += 1
        return f"#{step_no[0]} {name}"

    def _log(
        step_name: str,
        method: str,
        path: str,
        r: Any,
        expected: set[int],
        *,
        request: Any = None,
        response_note: str | None = None,
    ) -> None:
        label = f"{method} {path}"
        _assert_status(r, expected, label)
        line = f"OK {r.status_code}  {method:6}  {path}"
        steps.append(line)
        if not verbose:
            return
        print(line)
        if not detail:
            return
        resp_body: Any | None = None
        note = response_note
        if note is None and r.status_code != 204:
            ct = (getattr(r, "headers", None) or {}).get("content-type", "")
            if path.endswith("/download"):
                note = f"file stream content-type={ct!r}"
            elif "application/json" in ct or path in ("/health",):
                try:
                    resp_body = r.json()
                except Exception:
                    note = (getattr(r, "text", "") or "")[:300]

        log_api_call(
            test_case=test_case,
            step=_next_step(step_name),
            method=method,
            path=path,
            status_code=r.status_code,
            request=request,
            response_body=resp_body,
            response_note=note,
            detail=detail,
        )

    _log("health", "GET", "/health", client.get("/health"), {200})

    fac_payload = {"code": f"CNTT_{run_id}", "name": "Cong nghe thong tin"}
    r = client.post("/faculties", json=fac_payload)
    _log("create faculty", "POST", "/faculties", r, {200, 201}, request=fac_payload)
    faculty = r.json()
    created["faculty_id"] = faculty["id"]

    maj_payload = {
        "faculty_id": created["faculty_id"],
        "code": f"SE_{run_id}",
        "name": "Software Engineering",
    }
    r = client.post("/majors", json=maj_payload)
    _log("create major", "POST", "/majors", r, {200, 201}, request=maj_payload)
    created["major_id"] = r.json()["id"]

    sup_payload = {
        "faculty_id": created["faculty_id"],
        "full_name": "GVHD Test",
        "email": f"gvhd.test.{run_id}@example.com",
        "phone": "0900000000",
        "academic_title": "TS",
    }
    r = client.post("/supervisors", json=sup_payload)
    _log("create supervisor", "POST", "/supervisors", r, {200, 201}, request=sup_payload)
    created["supervisor_id"] = r.json()["id"]

    st_payload = {
        "student_code": f"SV_{run_id}",
        "full_name": "Student Test",
        "email": f"student.test.{run_id}@example.com",
        "phone": "0911111111",
        "class_name": "CTK42",
        "enrollment_year": 2024,
        "major_id": created["major_id"],
    }
    r = client.post("/students", json=st_payload)
    _log("create student", "POST", "/students", r, {200, 201}, request=st_payload)
    created["student_id"] = r.json()["id"]

    topic_payload = {
        "title": "De tai test",
        "summary": "Mo ta",
        "research_field": "AI",
        "academic_year": "2025-2026",
        "semester": "HK1",
        "status": "open",
        "max_slots": 1,
        "supervisor_id": created["supervisor_id"],
        "major_id": created["major_id"],
    }
    r = client.post("/thesis-topics", json=topic_payload)
    _log("create thesis topic", "POST", "/thesis-topics", r, {200, 201}, request=topic_payload)
    created["topic_id"] = r.json()["id"]

    reg_payload = {
        "thesis_topic_id": created["topic_id"],
        "student_id": created["student_id"],
        "status": "pending",
        "note": "dang ky",
    }
    r = client.post("/thesis-registrations", json=reg_payload)
    _log("create registration", "POST", "/thesis-registrations", r, {200, 201}, request=reg_payload)
    created["registration_id"] = r.json()["id"]

    mp_req = {
        "thesis_registration_id": str(created["registration_id"]),
        "note": "file test",
        "file": f"report_{run_id}.pdf (multipart)",
    }
    r = client.post(
        "/thesis-attachments",
        data={
            "thesis_registration_id": str(created["registration_id"]),
            "note": "file test",
        },
        files={
            "file": (
                f"report_{run_id}.pdf",
                b"%PDF-1.4\n%fake pdf content\n",
                "application/pdf",
            )
        },
    )
    _log(
        "upload attachment",
        "POST",
        "/thesis-attachments (multipart)",
        r,
        {200, 201},
        request=mp_req,
    )
    created["attachment_id"] = r.json()["id"]

    ms_payload = {
        "thesis_registration_id": created["registration_id"],
        "title": "Milestone 1",
        "sort_order": 1,
        "due_date": "2026-06-01",
        "completed_at": None,
        "note": "todo",
    }
    r = client.post("/thesis-milestones", json=ms_payload)
    _log("create milestone", "POST", "/thesis-milestones", r, {200, 201}, request=ms_payload)
    created["milestone_id"] = r.json()["id"]

    rev_payload = {
        "thesis_registration_id": created["registration_id"],
        "reviewer_name": "Reviewer",
        "score": 8.5,
        "comment": "ok",
        "supervisor_id": created["supervisor_id"],
    }
    r = client.post("/thesis-reviews", json=rev_payload)
    _log("create review", "POST", "/thesis-reviews", r, {200, 201}, request=rev_payload)
    created["review_id"] = r.json()["id"]

    list_steps = [
        ("list students", "/students"),
        ("list faculties", "/faculties"),
        ("list majors", "/majors"),
        ("list majors by faculty", f"/majors?faculty_id={created['faculty_id']}"),
        ("list supervisors", "/supervisors"),
        ("list supervisors by faculty", f"/supervisors?faculty_id={created['faculty_id']}"),
        ("list thesis topics", "/thesis-topics"),
        ("list topics by year", "/thesis-topics?academic_year=2025-2026"),
        ("list registrations", "/thesis-registrations"),
        ("list reg by student", f"/thesis-registrations?student_id={created['student_id']}"),
        ("list milestones", "/thesis-milestones"),
        ("list reviews", "/thesis-reviews"),
        (
            "list attachments",
            f"/thesis-attachments?thesis_registration_id={created['registration_id']}",
        ),
    ]
    for name, p in list_steps:
        rr = client.get(p)
        _log(name, "GET", p, rr, {200}, response_note=f"count={len(rr.json())} items")

    sid = created["supervisor_id"]
    aid = created["attachment_id"]
    rr = client.get(f"/supervisors/{sid}")
    _log("get supervisor by id", "GET", f"/supervisors/{sid}", rr, {200})
    rr = client.get(f"/thesis-attachments/{aid}/download")
    _log("download attachment", "GET", f"/thesis-attachments/{aid}/download", rr, {200})

    fid = created["faculty_id"]
    mid = created["major_id"]
    put_fac = {"name": "CNTT Updated"}
    rr = client.put(f"/faculties/{fid}", json=put_fac)
    _log("update faculty", "PUT", f"/faculties/{fid}", rr, {200}, request=put_fac)
    put_maj = {"name": "SE Updated"}
    rr = client.put(f"/majors/{mid}", json=put_maj)
    _log("update major", "PUT", f"/majors/{mid}", rr, {200}, request=put_maj)
    put_sup = {"phone": "0999999999"}
    rr = client.put(f"/supervisors/{sid}", json=put_sup)
    _log("update supervisor", "PUT", f"/supervisors/{sid}", rr, {200}, request=put_sup)
    put_st = {"class_name": "CTK43"}
    rr = client.put(f"/students/{created['student_id']}", json=put_st)
    _log("update student", "PUT", f"/students/{created['student_id']}", rr, {200}, request=put_st)
    put_top = {"summary": "Mo ta updated"}
    rr = client.put(f"/thesis-topics/{created['topic_id']}", json=put_top)
    _log("update topic", "PUT", f"/thesis-topics/{created['topic_id']}", rr, {200}, request=put_top)
    rid = created["registration_id"]
    put_reg = {"status": "approved", "note": "approve"}
    rr = client.put(f"/thesis-registrations/{rid}", json=put_reg)
    _log("approve registration", "PUT", f"/thesis-registrations/{rid}", rr, {200}, request=put_reg)

    for path, del_name in [
        (f"/thesis-reviews/{created['review_id']}", "delete review"),
        (f"/thesis-milestones/{created['milestone_id']}", "delete milestone"),
        (f"/thesis-attachments/{created['attachment_id']}", "delete attachment"),
        (f"/thesis-registrations/{created['registration_id']}", "delete registration"),
        (f"/thesis-topics/{created['topic_id']}", "delete topic"),
        (f"/students/{created['student_id']}", "delete student"),
        (f"/supervisors/{created['supervisor_id']}", "delete supervisor"),
        (f"/majors/{created['major_id']}", "delete major"),
        (f"/faculties/{created['faculty_id']}", "delete faculty"),
    ]:
        dr = client.delete(path)
        _log(del_name, "DELETE", path, dr, {204}, response_note="no content")

    if verbose:
        print(f"\n--- Total {len(steps)} APIs checked OK (case={test_case}) ---")

    return steps
