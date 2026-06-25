import math
from typing import Generator

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.geo_utils import haversine_distance_meters
from app.models import HazardCell, Ticket
from app.schemas import (
    HazardListResponse, HazardNearbyOut, HazardNearbyResponse, HazardOut,
    TicketCreateRequest, TicketListResponse, TicketOut,
)

# Top-level router — api_server.py imports this
router = APIRouter()

hazards_router = APIRouter(prefix="/hazards", tags=["hazards"])
tickets_router = APIRouter(prefix="/tickets", tags=["tickets"])


# ── Dependency ─────────────────────────────────────────────────────────────

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── GET /hazards ───────────────────────────────────────────────────────────

@hazards_router.get("", response_model=HazardListResponse, summary="Return all confirmed hazards")
def list_hazards(
    severity: str | None = Query(None, description="Filter by severity: LOW, MEDIUM, HIGH"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(HazardCell).filter(HazardCell.status == "CONFIRMED")
    if severity:
        query = query.filter(HazardCell.severity == severity.upper())
    total = query.count()
    hazards = query.order_by(HazardCell.last_updated_at.desc()).offset(offset).limit(limit).all()
    return HazardListResponse(total=total, hazards=[HazardOut.model_validate(h) for h in hazards])


# ── GET /hazards/nearby ────────────────────────────────────────────────────

@hazards_router.get("/nearby", response_model=HazardNearbyResponse, summary="Hazards within a radius of a given lat/lon")
def hazards_nearby(
    lat: float = Query(..., ge=-90.0, le=90.0, description="Latitude of the query point"),
    lon: float = Query(..., ge=-180.0, le=180.0, description="Longitude of the query point"),
    radius_m: float = Query(500.0, gt=0, le=50_000, description="Search radius in metres"),
    db: Session = Depends(get_db),
):
    deg_lat = radius_m / 111_000
    deg_lon = radius_m / (111_000 * math.cos(math.radians(lat))) if math.cos(math.radians(lat)) != 0 else 180

    candidates = (
        db.query(HazardCell)
        .filter(
            HazardCell.status == "CONFIRMED",
            HazardCell.center_lat.between(lat - deg_lat, lat + deg_lat),
            HazardCell.center_lon.between(lon - deg_lon, lon + deg_lon),
        )
        .all()
    )

    results: list[HazardNearbyOut] = []
    for h in candidates:
        dist = haversine_distance_meters(lat, lon, h.center_lat, h.center_lon)
        if dist <= radius_m:
            results.append(HazardNearbyOut(**HazardOut.model_validate(h).model_dump(), distance_meters=round(dist, 1)))

    results.sort(key=lambda x: x.distance_meters)
    return HazardNearbyResponse(total=len(results), hazards=results)


# ── GET /hazards/{id} ──────────────────────────────────────────────────────

@hazards_router.get("/{hazard_id}", response_model=HazardOut, summary="Details for a single hazard")
def get_hazard(hazard_id: int, db: Session = Depends(get_db)):
    hazard = db.query(HazardCell).filter(HazardCell.id == hazard_id).first()
    if not hazard:
        raise HTTPException(status_code=404, detail=f"Hazard {hazard_id} not found")
    return HazardOut.model_validate(hazard)


# ── POST /tickets ──────────────────────────────────────────────────────────

@tickets_router.post("", response_model=TicketOut, status_code=201, summary="Raise a ticket for a HIGH severity hazard")
def create_ticket(body: TicketCreateRequest, db: Session = Depends(get_db)):
    hazard = db.query(HazardCell).filter(HazardCell.id == body.hazard_id).first()
    if not hazard:
        raise HTTPException(status_code=404, detail=f"Hazard {body.hazard_id} not found")
    if hazard.severity != "HIGH":
        raise HTTPException(
            status_code=422,
            detail=f"Tickets can only be raised for HIGH severity hazards. Current severity: {hazard.severity}",
        )

    # Idempotency: return existing ticket if one already exists for this cell
    existing = db.query(Ticket).filter(Ticket.grid_cell_id == hazard.grid_cell_id).first()
    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"Ticket {existing.ticket_ref} already exists for cell {hazard.grid_cell_id}",
        )

    # Generate a sequential, human-readable reference
    count = db.query(Ticket).count()
    ticket_ref = f"TKT-{count + 1:05d}"

    ticket = Ticket(
        ticket_ref=ticket_ref,
        grid_cell_id=hazard.grid_cell_id,
        center_lat=hazard.center_lat,
        center_lon=hazard.center_lon,
        severity=hazard.severity,
        report_count=hazard.report_count,
        unique_vehicle_count=hazard.unique_vehicle_count,
        status="OPEN",
    )

    try:
        db.add(ticket)
        # Back-fill ticket info onto the hazard cell
        hazard.ticket_raised = True
        hazard.ticket_id = ticket_ref
        db.commit()
        db.refresh(ticket)
    except IntegrityError:
        db.rollback()
        existing = db.query(Ticket).filter(Ticket.grid_cell_id == hazard.grid_cell_id).first()
        raise HTTPException(
            status_code=409,
            detail=f"Ticket {existing.ticket_ref} already exists for cell {hazard.grid_cell_id}",
        )

    return TicketOut.model_validate(ticket)


# ── GET /tickets ───────────────────────────────────────────────────────────

@tickets_router.get("", response_model=TicketListResponse, summary="Return all tickets")
def list_tickets(
    status: str | None = Query(None, description="Filter by status: OPEN, RESOLVED"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Ticket)
    if status:
        query = query.filter(Ticket.status == status.upper())
    total = query.count()
    tickets = query.order_by(Ticket.created_at.desc()).offset(offset).limit(limit).all()
    return TicketListResponse(total=total, tickets=[TicketOut.model_validate(t) for t in tickets])


# ── Wire sub-routers into the top-level router ─────────────────────────────
router.include_router(hazards_router)
router.include_router(tickets_router)
