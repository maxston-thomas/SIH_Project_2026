import uuid
from typing import Optional, List
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine
from app.models import Base, Report
from app.services.analysis_service import analyze_report


app = FastAPI(
    title="SIH SIF Safety Intelligence API",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


class SafetyReportRequest(BaseModel):
    report_id: Optional[str] = Field(default=None, description="Optional custom report ID. Auto-generated if omitted.")
    description: str = Field(..., description="Raw safety report description text.")
    report_type: Optional[str] = Field(default="Hazard Observation", description="Category or type of safety report.")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _serialize_report(r: Report) -> dict:
    return {
        "report_id": r.report_id,
        "description": r.description,
        "sif_prediction": r.sif_prediction,
        "sif_probability": r.sif_probability,
        "activity": r.activity,
        "location": r.location,
        "hazard": r.hazard,
        "exposure": r.exposure,
        "barrier": r.barrier,
        "barrier_failure": r.barrier_failure,
        "root_cause": r.root_cause,
        "life_saving_rule": r.life_saving_rule,
        "mapping_confidence": r.mapping_confidence,
        "report_type": r.report_type
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/reports", status_code=status.HTTP_201_CREATED)
def create_report(
    payload: SafetyReportRequest,
    db: Session = Depends(get_db)
):
    # Step 1: Input Validation
    if not payload.description or not payload.description.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Report description text must be a non-empty string."
        )

    report_text = payload.description.strip()

    # Step 2: Execute Central Orchestration Pipeline (SIF + Extraction + LSR Mapping)
    try:
        analysis_result = analyze_report(report_text)
    except ValueError as val_err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(val_err))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis pipeline error: {str(e)}"
        )

    # Step 3: Construct & Persist Database Entity
    report_id = payload.report_id or f"REP-{uuid.uuid4().hex[:6].upper()}"

    try:
        new_report = Report(
            report_id=report_id,
            description=report_text,
            sif_prediction=analysis_result["sif_prediction"],
            sif_potential=bool(analysis_result["sif_prediction"] == 1),
            sif_probability=analysis_result["sif_probability"],
            activity=analysis_result["activity"],
            location=analysis_result["location"],
            hazard=analysis_result["hazard"],
            exposure=analysis_result["exposure"],
            barrier=analysis_result["barrier"],
            barrier_failure=analysis_result["barrier_failure"],
            root_cause=analysis_result["root_cause"],
            life_saving_rule=analysis_result["life_saving_rule"],
            mapping_confidence=analysis_result["mapping_confidence"],
            report_type=payload.report_type or "Hazard Observation"
        )

        db.add(new_report)
        db.commit()
        db.refresh(new_report)

    except Exception as db_err:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database storage failed: {str(db_err)}"
        )

    # Step 4: Return JSON Response
    return {
        "message": "Report analyzed and saved successfully",
        "report": _serialize_report(new_report)
    }


@app.get("/reports")
def get_all_reports(db: Session = Depends(get_db)):
    reports = db.query(Report).all()
    return [_serialize_report(r) for r in reports]


@app.get("/reports/{report_id}")
def get_report_by_id(report_id: str, db: Session = Depends(get_db)):
    report = db.query(Report).filter(Report.report_id == report_id).first()
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Report with ID '{report_id}' not found."
        )
    return {
        "report": _serialize_report(report)
    }
