from sqlalchemy import Boolean, Float, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Report(Base):
    __tablename__ = "reports"

    report_id: Mapped[str] = mapped_column(String, primary_key=True)
    sif_potential: Mapped[bool] = mapped_column(Boolean)
    sif_probability: Mapped[float] = mapped_column(Float)
    report_type: Mapped[str] = mapped_column(String)
    activity: Mapped[str] = mapped_column(String)
    location: Mapped[str] = mapped_column(String)
    hazard: Mapped[str] = mapped_column(String)
    exposure: Mapped[str] = mapped_column(String)
    barrier: Mapped[str] = mapped_column(String)
    barrier_failure: Mapped[str] = mapped_column(String)
    life_saving_rule: Mapped[str] = mapped_column(String)