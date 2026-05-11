"""
Seed nhiều dữ liệu mẫu vào PostgreSQL (SQLAlchemy).

Chạy:
  python scripts/init_db.py
  python scripts/seed_data.py

Tuỳ chỉnh số lượng (mặc định vừa phải):
  $env:SEED_FACULTIES="5"
  $env:SEED_MAJORS_PER_FACULTY="4"
  $env:SEED_SUPERVISORS="20"
  $env:SEED_STUDENTS="200"
  $env:SEED_TOPICS="120"
  $env:SEED_REGISTRATIONS="180"
  $env:SEED_MILESTONES_PER_REG="3"
  $env:SEED_REVIEWS="120"
  python scripts/seed_data.py

Ghi chú:
- Tạo dữ liệu với run_id theo thời gian để hạn chế trùng unique (code/email/name).
- Script không xoá dữ liệu cũ.
"""

from __future__ import annotations

import os
import random
import string
import sys
import time
from typing import Iterable

from sqlalchemy.orm import Session

# Ensure project root import works when running as script
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from model.database import SessionLocal  # noqa: E402
from model.enums import RegistrationStatus, ThesisTopicStatus  # noqa: E402
from model.faculty import Faculty  # noqa: E402
from model.major import Major  # noqa: E402
from model.student import Student  # noqa: E402
from model.supervisor import Supervisor  # noqa: E402
from model.thesis_milestone import ThesisMilestone  # noqa: E402
from model.thesis_registration import ThesisRegistration  # noqa: E402
from model.thesis_review import ThesisReview  # noqa: E402
from model.thesis_topic import ThesisTopic  # noqa: E402


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _rand_phone() -> str:
    return "0" + "".join(random.choice(string.digits) for _ in range(9))


def _chunks(n: int, size: int) -> Iterable[range]:
    start = 0
    while start < n:
        end = min(n, start + size)
        yield range(start, end)
        start = end


def main() -> int:
    random.seed(42)
    run_id = str(int(time.time()))

    n_faculties = _env_int("SEED_FACULTIES", 5)
    n_majors_per_faculty = _env_int("SEED_MAJORS_PER_FACULTY", 4)
    n_supervisors = _env_int("SEED_SUPERVISORS", 20)
    n_students = _env_int("SEED_STUDENTS", 200)
    n_topics = _env_int("SEED_TOPICS", 120)
    n_registrations = _env_int("SEED_REGISTRATIONS", 180)
    n_milestones_per_reg = _env_int("SEED_MILESTONES_PER_REG", 3)
    n_reviews = _env_int("SEED_REVIEWS", 120)

    academic_year = os.getenv("SEED_ACADEMIC_YEAR", "2025-2026")

    db: Session = SessionLocal()
    try:
        faculties: list[Faculty] = []
        majors: list[Major] = []
        supervisors: list[Supervisor] = []
        students: list[Student] = []
        topics: list[ThesisTopic] = []
        registrations: list[ThesisRegistration] = []

        # Faculties
        for i in range(1, n_faculties + 1):
            faculties.append(
                Faculty(code=f"K{i}_{run_id}", name=f"Khoa {i} ({run_id})")
            )
        db.add_all(faculties)
        db.commit()
        for f in faculties:
            db.refresh(f)

        # Majors
        for f in faculties:
            for j in range(1, n_majors_per_faculty + 1):
                majors.append(
                    Major(
                        faculty_id=f.id,
                        code=f"N{j}_{run_id}",
                        name=f"Nganh {j} - {f.code}",
                    )
                )
        db.add_all(majors)
        db.commit()
        for m in majors:
            db.refresh(m)

        # Supervisors
        for i in range(1, n_supervisors + 1):
            faculty = random.choice(faculties)
            supervisors.append(
                Supervisor(
                    faculty_id=faculty.id,
                    full_name=f"GVHD {i} ({run_id})",
                    email=f"gvhd{i}.{run_id}@example.com",
                    phone=_rand_phone(),
                    academic_title=random.choice(["ThS", "TS", "PGS.TS", None]),
                )
            )
        db.add_all(supervisors)
        db.commit()
        for s in supervisors:
            db.refresh(s)

        # Students
        for i in range(1, n_students + 1):
            major = random.choice(majors)
            students.append(
                Student(
                    student_code=f"SV{i:05d}_{run_id}",
                    full_name=f"Sinh vien {i} ({run_id})",
                    email=f"sv{i}.{run_id}@example.com",
                    phone=_rand_phone(),
                    class_name=random.choice(["CTK41", "CTK42", "CTK43", "KTPM01", "KTPM02"]),
                    enrollment_year=random.choice([2021, 2022, 2023, 2024]),
                    major_id=major.id,
                )
            )
        # commit in chunks for speed / memory
        for r in _chunks(len(students), 500):
            db.add_all(students[r.start : r.stop])
            db.commit()
        for st in students[: min(len(students), 10)]:
            db.refresh(st)

        # Topics
        statuses = [
            ThesisTopicStatus.DRAFT.value,
            ThesisTopicStatus.OPEN.value,
            ThesisTopicStatus.IN_PROGRESS.value,
        ]
        for i in range(1, n_topics + 1):
            sup = random.choice(supervisors)
            major = random.choice(majors)
            topics.append(
                ThesisTopic(
                    title=f"De tai {i} ({run_id})",
                    summary=f"Mo ta de tai {i}",
                    research_field=random.choice(["AI", "Web", "Mobile", "Data", "Security", None]),
                    academic_year=academic_year,
                    semester=random.choice(["HK1", "HK2", None]),
                    status=random.choice(statuses),
                    max_slots=random.choice([1, 1, 2, 3]),
                    supervisor_id=sup.id,
                    major_id=major.id,
                )
            )
        for r in _chunks(len(topics), 500):
            db.add_all(topics[r.start : r.stop])
            db.commit()

        # Load ids for sampling
        student_ids = [s.id for s in db.query(Student.id).order_by(Student.id.desc()).limit(n_students).all()]  # type: ignore[attr-defined]
        topic_rows = db.query(ThesisTopic).order_by(ThesisTopic.id.desc()).limit(n_topics).all()  # type: ignore[attr-defined]
        topic_ids = [t.id for t in topic_rows]
        topic_max_slots = {t.id: t.max_slots for t in topic_rows}

        # Registrations (try to avoid duplicates by keeping a set)
        used_pairs: set[tuple[int, int]] = set()
        approved_count: dict[int, int] = {tid: 0 for tid in topic_ids}
        reg_statuses = [
            RegistrationStatus.PENDING.value,
            RegistrationStatus.APPROVED.value,
            RegistrationStatus.REJECTED.value,
        ]

        tries = 0
        while len(registrations) < n_registrations and tries < n_registrations * 10:
            tries += 1
            sid = random.choice(student_ids)
            tid = random.choice(topic_ids)
            key = (tid, sid)
            if key in used_pairs:
                continue

            st = random.choice(reg_statuses)
            if st == RegistrationStatus.APPROVED.value:
                if approved_count.get(tid, 0) >= topic_max_slots.get(tid, 1):
                    st = RegistrationStatus.PENDING.value
                else:
                    approved_count[tid] = approved_count.get(tid, 0) + 1

            used_pairs.add(key)
            registrations.append(
                ThesisRegistration(
                    thesis_topic_id=tid,
                    student_id=sid,
                    status=st,
                    note=random.choice(["Dang ky", "Xin duyet", "Nop don", None]),
                )
            )

        for r in _chunks(len(registrations), 500):
            db.add_all(registrations[r.start : r.stop])
            db.commit()

        # Refresh a list of registration ids for milestones/reviews
        reg_rows = (
            db.query(ThesisRegistration)
            .order_by(ThesisRegistration.id.desc())
            .limit(len(registrations))
            .all()
        )  # type: ignore[attr-defined]
        reg_ids = [rr.id for rr in reg_rows]

        # Milestones
        milestones: list[ThesisMilestone] = []
        for rid in reg_ids:
            for k in range(1, n_milestones_per_reg + 1):
                milestones.append(
                    ThesisMilestone(
                        thesis_registration_id=rid,
                        title=f"Moc {k}",
                        sort_order=k,
                        due_date=None,
                        completed_at=None,
                        note=None,
                    )
                )
        for r in _chunks(len(milestones), 500):
            db.add_all(milestones[r.start : r.stop])
            db.commit()

        # Reviews (random subset of registrations)
        reviews: list[ThesisReview] = []
        sample_reg_ids = reg_ids[:]
        random.shuffle(sample_reg_ids)
        sample_reg_ids = sample_reg_ids[: min(n_reviews, len(sample_reg_ids))]
        for i, rid in enumerate(sample_reg_ids, start=1):
            reviews.append(
                ThesisReview(
                    thesis_registration_id=rid,
                    reviewer_name=f"Reviewer {i}",
                    score=random.choice([6.5, 7.0, 7.5, 8.0, 8.5, 9.0, None]),
                    comment=random.choice(["OK", "Tot", "Can cai thien", None]),
                    supervisor_id=random.choice(supervisors).id,
                )
            )
        for r in _chunks(len(reviews), 500):
            db.add_all(reviews[r.start : r.stop])
            db.commit()

        print(
            "Seed done:",
            f"faculties={len(faculties)}",
            f"majors={len(majors)}",
            f"supervisors={len(supervisors)}",
            f"students={len(students)}",
            f"topics={len(topics)}",
            f"registrations={len(registrations)}",
            f"milestones={len(milestones)}",
            f"reviews={len(reviews)}",
        )
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())

