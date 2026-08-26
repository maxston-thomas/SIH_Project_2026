from sqlalchemy import Boolean, Float, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Report(Base):
    __tablename__ = "reports"

    report_id: Mapped[str] = mapped_column(String, primary_key=True)
    description: Mapped[str] = mapped_column(String, nullable=True)
    sif_prediction: Mapped[int] = mapped_column(Integer, nullable=True)
    sif_potential: Mapped[bool] = mapped_column(Boolean, nullable=True)
    sif_probability: Mapped[float] = mapped_column(Float, nullable=True)
    activity: Mapped[str] = mapped_column(String, nullable=True)
    location: Mapped[str] = mapped_column(String, nullable=True)
    hazard: Mapped[str] = mapped_column(String, nullable=True)
    exposure: Mapped[str] = mapped_column(String, nullable=True)
    barrier: Mapped[str] = mapped_column(String, nullable=True)
    barrier_failure: Mapped[str] = mapped_column(String, nullable=True)
    root_cause: Mapped[str] = mapped_column(String, nullable=True)
    life_saving_rule: Mapped[str] = mapped_column(String, nullable=True)
    mapping_confidence: Mapped[float] = mapped_column(Float, nullable=True)
    report_type: Mapped[str] = mapped_column(String, nullable=True)