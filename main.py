import logging

from fastapi import FastAPI
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from controller.faculty_controller import router as faculty_router
from controller.major_controller import router as major_router
from controller.student_controller import router as student_router
from controller.supervisor_controller import router as supervisor_router
from controller.thesis_milestone_controller import router as thesis_milestone_router
from controller.thesis_attachment_controller import router as thesis_attachment_router
from controller.thesis_registration_controller import router as thesis_registration_router
from controller.thesis_review_controller import router as thesis_review_router
from controller.thesis_topic_controller import router as thesis_topic_router
from model.database import Base, engine
from model.faculty import Faculty

_logger = logging.getLogger("students.api")

app = FastAPI(
    title="Student & thesis API",
    description="REST API for faculties, majors, students, supervisors, and thesis workflow. Interactive docs: `/docs`, OpenAPI JSON: `/openapi.json`.",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


@app.get("/health", tags=["default"])
def health():
    return {"status": "ok"}


@app.on_event("startup")
def on_startup():
    # Sample BE: tự tạo bảng. Production nên dùng Alembic migrations.
    from model import faculty as _faculty  # noqa: F401
    from model import major as _major  # noqa: F401
    from model import student as _student  # noqa: F401
    from model import supervisor as _supervisor  # noqa: F401
    from model import thesis_milestone as _thesis_milestone  # noqa: F401
    from model import thesis_attachment as _thesis_attachment  # noqa: F401
    from model import thesis_registration as _thesis_registration  # noqa: F401
    from model import thesis_review as _thesis_review  # noqa: F401
    from model import thesis_topic as _thesis_topic  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _logger.info(
        "Using database %s",
        engine.url.render_as_string(hide_password=True),
    )
    with Session(engine) as session:
        n_fac = session.execute(select(func.count()).select_from(Faculty)).scalar_one()
    _logger.info("Startup: faculties row count = %s (if 0 but you expect data, wrong DB name?)", n_fac)


app.include_router(student_router, prefix="/students", tags=["Students"])
app.include_router(faculty_router, prefix="/faculties", tags=["Faculties"])
app.include_router(major_router, prefix="/majors", tags=["Majors"])
app.include_router(supervisor_router, prefix="/supervisors", tags=["Supervisors"])
app.include_router(thesis_topic_router, prefix="/thesis-topics", tags=["Thesis topics"])
app.include_router(
    thesis_registration_router, prefix="/thesis-registrations", tags=["Thesis registrations"]
)
app.include_router(
    thesis_milestone_router, prefix="/thesis-milestones", tags=["Thesis milestones"]
)
app.include_router(
    thesis_attachment_router, prefix="/thesis-attachments", tags=["Thesis attachments"]
)
app.include_router(thesis_review_router, prefix="/thesis-reviews", tags=["Thesis reviews"])

