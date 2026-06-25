from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Float, Boolean,
    DateTime, UniqueConstraint, ForeignKey
)
from sqlalchemy.orm import DeclarativeBase, relationship

class Base(DeclarativeBase):
    pass

class HazardCell(Base):
    """
    The primary deduplication table.
    One row per unique geographic grid cell.
    This is the source of truth for confirmed hazards.
    """
    __tablename__ = "hazard_cells"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # Unique identifier for this geo-grid cell
    grid_cell_id = Column(String(60), unique=True, nullable=False, index=True)

    # Geographic center of this cell (snapped coordinates)
    center_lat = Column(Float, nullable=False)
    center_lon = Column(Float, nullable=False)

    # Reporting statistics
    report_count = Column(Integer, default=0, nullable=False)
    unique_vehicle_count = Column(Integer, default=0, nullable=False)
    avg_probability = Column(Float, default=0.0)
    max_probability = Column(Float, default=0.0)

    # Severity and status
    # Severity: PENDING → LOW → MEDIUM → HIGH
    severity = Column(String(20), default="PENDING", nullable=False)
    # Status: PENDING → CONFIRMED
    status = Column(String(20), default="PENDING", nullable=False)

    # Ticket management (used by the ticket service later)
    ticket_raised = Column(Boolean, default=False, nullable=False)
    ticket_id = Column(String(100), nullable=True)

    # Timestamps
    first_detected_at = Column(DateTime(timezone=True), nullable=False)
    last_updated_at = Column(DateTime(timezone=True), nullable=False)
    confirmed_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return (
            f"<HazardCell {self.grid_cell_id} | "
            f"Severity={self.severity} | "
            f"Reports={self.report_count} | "
            f"Vehicles={self.unique_vehicle_count}>"
        )

class HazardReport(Base):
    """
    Individual raw reports from vehicles.
    Full audit trail - every message that passes validation is stored here.
    """
    __tablename__ = "hazard_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    grid_cell_id = Column(String(60), nullable=False, index=True)
    vehicle_id = Column(String(100), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    pothole_probability = Column(Float, nullable=False)
    label = Column(String(50), nullable=True)
    detected_at = Column(DateTime(timezone=True), nullable=True)
    processed_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

class VehicleCellReport(Base):
    """
    Tracks unique vehicles per grid cell.
    Prevents a single vehicle from gaming the consensus threshold.
    """
    __tablename__ = "vehicle_cell_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    grid_cell_id = Column(String(60), nullable=False)
    vehicle_id = Column(String(100), nullable=False)
    report_count = Column(Integer, default=1, nullable=False)

    __table_args__ = (
        UniqueConstraint("grid_cell_id", "vehicle_id", name="uq_cell_vehicle"),
    )


class Ticket(Base):
    """
    One ticket per unique hazard cell. Only raised for HIGH severity hazards.
    Deduplication is enforced via the unique constraint on grid_cell_id.
    """
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # Human-readable ticket reference, e.g. TKT-00042
    ticket_ref = Column(String(20), unique=True, nullable=False, index=True)

    # Links back to the hazard cell (one ticket per cell — unique)
    grid_cell_id = Column(String(60), ForeignKey("hazard_cells.grid_cell_id"), unique=True, nullable=False, index=True)

    # Snapshot of the hazard at ticket-creation time
    center_lat = Column(Float, nullable=False)
    center_lon = Column(Float, nullable=False)
    severity = Column(String(20), nullable=False)
    report_count = Column(Integer, nullable=False)
    unique_vehicle_count = Column(Integer, nullable=False)

    # Ticket lifecycle
    status = Column(String(20), default="OPEN", nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self):
        return f"<Ticket {self.ticket_ref} | Cell={self.grid_cell_id} | {self.status}>"
