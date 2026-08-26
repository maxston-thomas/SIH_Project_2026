from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine
from app.models import Base, Report


app = FastAPI(
    title="SIH SIF Safety Intelligence API",
    version="0.1.0",
)

Base.metadata.create_all(bind=engine)


class SafetyReport(BaseModel):
    report_id: str
    sif_potential: bool
    sif_probability: float
    report_type: str
    activity: str
    location: str
    hazard: str
    exposure: str
    barrier: str
    barrier_failure: str
    life_saving_rule: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/reports")
def create_report(
    report: SafetyReport,
    db: Session = Depends(get_db)
):
    new_report = Report(**report.model_dump())

    db.add(new_report)
    db.commit()
    db.refresh(new_report)

    return {
        "message": "Report saved successfully",
        "report": report
    }


@app.get("/reports")
def get_reports(db: Session = Depends(get_db)):
    reports = db.query(Report).all()

    return {
        "count": len(reports),
        "reports": reports
    }


@app.get("/reports/{report_id}")
def get_report(
    report_id: str,
    db: Session = Depends(get_db)
):
    report = (
        db.query(Report)
        .filter(Report.report_id == report_id)
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Report not found"
        )

    return report