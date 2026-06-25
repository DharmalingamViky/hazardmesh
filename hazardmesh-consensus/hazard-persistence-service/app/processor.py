import logging
from datetime import datetime, timezone

from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.config import settings
from app.models import HazardCell, HazardReport, VehicleCellReport
from app.schemas import IncomingHazardMessage, HazardCellResponse
from app.geo_utils import get_grid_cell_id

logger = logging.getLogger(__name__)

def calculate_severity(report_count: int, unique_vehicles: int) -> tuple[str, str]:
    """
    Determine severity and status based on configurable thresholds.

    BOTH report count AND unique vehicle count must meet the threshold.
    This prevents a single spammy vehicle from triggering HIGH severity.

    Returns:
        severity: PENDING / LOW / MEDIUM / HIGH
        status:   PENDING / CONFIRMED
    """
    if (report_count >= settings.HIGH_THRESHOLD_REPORTS
            and unique_vehicles >= settings.HIGH_MIN_VEHICLES):
        return "HIGH", "CONFIRMED"

    if (report_count >= settings.MEDIUM_THRESHOLD_REPORTS
            and unique_vehicles >= settings.MEDIUM_MIN_VEHICLES):
        return "MEDIUM", "CONFIRMED"

    if (report_count >= settings.LOW_THRESHOLD_REPORTS
            and unique_vehicles >= settings.LOW_MIN_VEHICLES):
        return "LOW", "CONFIRMED"

    return "PENDING", "PENDING"

def process_hazard_message(
    message: IncomingHazardMessage,
    db: Session
) -> HazardCellResponse:
    """
    Core processing logic for each incoming Kafka message.

    Steps:
        1. Filter by minimum probability threshold
        2. Calculate geo-grid cell ID
        3. Insert the raw report into hazard_reports (audit trail)
        4. Upsert vehicle_cell_reports to track unique vehicles
        5. Upsert hazard_cells with updated stats and severity
        6. Return a response object for logging

    This entire flow runs in a single DB transaction.
    """

    # ── Step 1: Probability filter ─────────────────────────────────────────
    if message.pothole_probability < settings.MIN_PROBABILITY:
        logger.info(
            f"Skipping message from {message.vehicle_id}: "
            f"probability {message.pothole_probability:.3f} below "
            f"minimum threshold {settings.MIN_PROBABILITY}"
        )
        return None

    # ── Step 2: Geo-grid cell calculation ──────────────────────────────────
    grid_cell_id, cell_lat, cell_lon = get_grid_cell_id(
        message.latitude, message.longitude
    )

    logger.debug(
        f"[{message.vehicle_id}] GPS ({message.latitude}, {message.longitude}) "
        f"→ Cell [{grid_cell_id}]"
    )

    now = datetime.now(timezone.utc)

    try:
        # ── Step 3: Insert raw report (audit trail) ─────────────────────────
        report = HazardReport(
            grid_cell_id=grid_cell_id,
            vehicle_id=message.vehicle_id,
            latitude=message.latitude,
            longitude=message.longitude,
            pothole_probability=message.pothole_probability,
            label=message.label,
            detected_at=message.detected_at,
            processed_at=now
        )
        db.add(report)
        db.flush()  # Get ID without committing

        # ── Step 4: Upsert vehicle_cell_reports (track unique vehicles) ─────
        existing_vcr = (
            db.query(VehicleCellReport)
            .filter_by(grid_cell_id=grid_cell_id, vehicle_id=message.vehicle_id)
            .first()
        )

        if existing_vcr:
            existing_vcr.report_count += 1
        else:
            new_vcr = VehicleCellReport(
                grid_cell_id=grid_cell_id,
                vehicle_id=message.vehicle_id,
                report_count=1
            )
            db.add(new_vcr)
            db.flush()

        # Get current unique vehicle count for this cell
        unique_vehicle_count = (
            db.query(VehicleCellReport)
            .filter_by(grid_cell_id=grid_cell_id)
            .count()
        )

        # ── Step 5: Upsert hazard_cells ─────────────────────────────────────
        existing_cell = (
            db.query(HazardCell)
            .filter_by(grid_cell_id=grid_cell_id)
            .first()
        )

        if existing_cell:
            # Update existing cell
            old_severity = existing_cell.severity
            old_status = existing_cell.status

            existing_cell.report_count += 1
            existing_cell.unique_vehicle_count = unique_vehicle_count
            existing_cell.last_updated_at = now

            # Running average probability
            total_prob = existing_cell.avg_probability * (existing_cell.report_count - 1)
            existing_cell.avg_probability = round(
                (total_prob + message.pothole_probability) / existing_cell.report_count, 6
            )
            existing_cell.max_probability = max(
                existing_cell.max_probability, message.pothole_probability
            )

            new_severity, new_status = calculate_severity(
                existing_cell.report_count,
                existing_cell.unique_vehicle_count
            )

            severity_escalated = (
                _severity_rank(new_severity) > _severity_rank(old_severity)
            )
            is_newly_confirmed = (
                old_status == "PENDING" and new_status == "CONFIRMED"
            )

            existing_cell.severity = new_severity
            existing_cell.status = new_status

            if is_newly_confirmed:
                existing_cell.confirmed_at = now
                logger.info(
                    f"🚨 HAZARD CONFIRMED at cell [{grid_cell_id}] "
                    f"| Severity: {new_severity} "
                    f"| Reports: {existing_cell.report_count} "
                    f"| Vehicles: {unique_vehicle_count}"
                )
            elif severity_escalated:
                logger.info(
                    f"⬆️  SEVERITY ESCALATED at [{grid_cell_id}]: "
                    f"{old_severity} → {new_severity}"
                )

            db.commit()

            return HazardCellResponse(
                grid_cell_id=existing_cell.grid_cell_id,
                center_lat=existing_cell.center_lat,
                center_lon=existing_cell.center_lon,
                report_count=existing_cell.report_count,
                unique_vehicle_count=existing_cell.unique_vehicle_count,
                avg_probability=existing_cell.avg_probability,
                max_probability=existing_cell.max_probability,
                severity=existing_cell.severity,
                status=existing_cell.status,
                is_newly_confirmed=is_newly_confirmed,
                severity_escalated=severity_escalated
            )

        else:
            # First report for this cell
            severity, status = calculate_severity(1, 1)

            new_cell = HazardCell(
                grid_cell_id=grid_cell_id,
                center_lat=cell_lat,
                center_lon=cell_lon,
                report_count=1,
                unique_vehicle_count=1,
                avg_probability=message.pothole_probability,
                max_probability=message.pothole_probability,
                severity=severity,
                status=status,
                ticket_raised=False,
                first_detected_at=now,
                last_updated_at=now,
                confirmed_at=now if status == "CONFIRMED" else None
            )
            db.add(new_cell)
            db.commit()

            logger.info(
                f"📍 NEW CELL CREATED [{grid_cell_id}] "
                f"| Status: {status} "
                f"| Vehicle: {message.vehicle_id}"
            )

            return HazardCellResponse(
                grid_cell_id=new_cell.grid_cell_id,
                center_lat=new_cell.center_lat,
                center_lon=new_cell.center_lon,
                report_count=1,
                unique_vehicle_count=1,
                avg_probability=new_cell.avg_probability,
                max_probability=new_cell.max_probability,
                severity=new_cell.severity,
                status=new_cell.status,
                is_newly_confirmed=(status == "CONFIRMED"),
                severity_escalated=False
            )

    except Exception as e:
        db.rollback()
        logger.error(f"Error processing message from {message.vehicle_id}: {e}", exc_info=True)
        raise

def _severity_rank(severity: str) -> int:
    """Maps severity strings to numeric rank for comparison."""
    return {"PENDING": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3}.get(severity, 0)
