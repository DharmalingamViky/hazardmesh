from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import List, Optional

class IncomingHazardMessage(BaseModel):
    """
    Validates each message consumed from the confirmed_hazards Kafka topic.
    """
    vehicle_id: str = Field(..., min_length=1)
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    pothole_probability: float = Field(..., ge=0.0, le=1.0)
    label: str = "pothole"
    detected_at: datetime

    @field_validator("detected_at", mode="before")
    @classmethod
    def parse_detected_at(cls, v):
        if isinstance(v, str):
            return datetime.fromisoformat(v.replace("Z", "+00:00"))
        return v

class HazardCellResponse(BaseModel):
    """
    Returned after processing a message, used for logging and future API consumption.
    """
    grid_cell_id: str
    center_lat: float
    center_lon: float
    report_count: int
    unique_vehicle_count: int
    avg_probability: float
    max_probability: float
    severity: str
    status: str
    is_newly_confirmed: bool
    severity_escalated: bool

    class Config:
        from_attributes = True


# ── REST API schemas ───────────────────────────────────────────────────────

class HazardOut(BaseModel):
    """Public representation of a confirmed hazard cell."""
    id: int
    grid_cell_id: str
    center_lat: float
    center_lon: float
    report_count: int
    unique_vehicle_count: int
    avg_probability: float
    max_probability: float
    severity: str
    status: str
    ticket_raised: bool
    ticket_id: Optional[str]
    first_detected_at: datetime
    last_updated_at: datetime
    confirmed_at: Optional[datetime]

    class Config:
        from_attributes = True


class HazardNearbyOut(HazardOut):
    """HazardOut with an extra distance_meters field for nearby queries."""
    distance_meters: float


class HazardListResponse(BaseModel):
    total: int
    hazards: List[HazardOut]


class HazardNearbyResponse(BaseModel):
    total: int
    hazards: List[HazardNearbyOut]


# ── Ticket schemas ─────────────────────────────────────────────────────────

class TicketCreateRequest(BaseModel):
    """Request body to raise a ticket for a HIGH severity hazard."""
    hazard_id: int = Field(..., description="ID of the hazard_cell to raise a ticket for")


class TicketOut(BaseModel):
    """Public representation of a ticket."""
    id: int
    ticket_ref: str
    grid_cell_id: str
    center_lat: float
    center_lon: float
    severity: str
    report_count: int
    unique_vehicle_count: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class TicketListResponse(BaseModel):
    total: int
    tickets: List[TicketOut]
