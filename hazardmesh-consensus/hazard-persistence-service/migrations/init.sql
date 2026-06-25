-- HazardMesh: Database Initialization Script
-- This script is idempotent — safe to re-run on every startup.

-- ─── hazard_cells ─────────────────────────────────────────────────────────────
-- One row per unique geographic grid cell. Source of truth for confirmed hazards.
CREATE TABLE IF NOT EXISTS hazard_cells (
    id                  SERIAL PRIMARY KEY,
    grid_cell_id        VARCHAR(60)   NOT NULL UNIQUE,
    center_lat          DOUBLE PRECISION NOT NULL,
    center_lon          DOUBLE PRECISION NOT NULL,
    report_count        INTEGER       NOT NULL DEFAULT 0,
    unique_vehicle_count INTEGER      NOT NULL DEFAULT 0,
    avg_probability     DOUBLE PRECISION DEFAULT 0.0,
    max_probability     DOUBLE PRECISION DEFAULT 0.0,
    severity            VARCHAR(20)   NOT NULL DEFAULT 'PENDING',
    status              VARCHAR(20)   NOT NULL DEFAULT 'PENDING',
    ticket_raised       BOOLEAN       NOT NULL DEFAULT FALSE,
    ticket_id           VARCHAR(100),
    first_detected_at   TIMESTAMPTZ   NOT NULL,
    last_updated_at     TIMESTAMPTZ   NOT NULL,
    confirmed_at        TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_hazard_cells_grid_cell_id ON hazard_cells (grid_cell_id);
CREATE INDEX IF NOT EXISTS idx_hazard_cells_status       ON hazard_cells (status);
CREATE INDEX IF NOT EXISTS idx_hazard_cells_severity     ON hazard_cells (severity);

-- ─── hazard_reports ───────────────────────────────────────────────────────────
-- Full audit trail — every validated vehicle report.
CREATE TABLE IF NOT EXISTS hazard_reports (
    id                  SERIAL PRIMARY KEY,
    grid_cell_id        VARCHAR(60)   NOT NULL,
    vehicle_id          VARCHAR(100)  NOT NULL,
    latitude            DOUBLE PRECISION NOT NULL,
    longitude           DOUBLE PRECISION NOT NULL,
    pothole_probability DOUBLE PRECISION NOT NULL,
    label               VARCHAR(50),
    detected_at         TIMESTAMPTZ,
    processed_at        TIMESTAMPTZ   NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_hazard_reports_grid_cell_id ON hazard_reports (grid_cell_id);
CREATE INDEX IF NOT EXISTS idx_hazard_reports_vehicle_id   ON hazard_reports (vehicle_id);

-- ─── vehicle_cell_reports ─────────────────────────────────────────────────────
-- Tracks unique vehicles per grid cell to prevent single-vehicle spam.
CREATE TABLE IF NOT EXISTS vehicle_cell_reports (
    id           SERIAL PRIMARY KEY,
    grid_cell_id VARCHAR(60)  NOT NULL,
    vehicle_id   VARCHAR(100) NOT NULL,
    report_count INTEGER      NOT NULL DEFAULT 1,
    CONSTRAINT uq_cell_vehicle UNIQUE (grid_cell_id, vehicle_id)
);

CREATE INDEX IF NOT EXISTS idx_vcr_grid_cell_id ON vehicle_cell_reports (grid_cell_id);

-- ─── tickets ──────────────────────────────────────────────────────────────────
-- One ticket per unique high-severity hazard cell.
-- Deduplication is enforced by the UNIQUE constraint on grid_cell_id.
CREATE TABLE IF NOT EXISTS tickets (
    id                   SERIAL PRIMARY KEY,
    ticket_ref           VARCHAR(20)      NOT NULL UNIQUE,
    grid_cell_id         VARCHAR(60)      NOT NULL UNIQUE REFERENCES hazard_cells(grid_cell_id),
    center_lat           DOUBLE PRECISION NOT NULL,
    center_lon           DOUBLE PRECISION NOT NULL,
    severity             VARCHAR(20)      NOT NULL,
    report_count         INTEGER          NOT NULL,
    unique_vehicle_count INTEGER          NOT NULL,
    status               VARCHAR(20)      NOT NULL DEFAULT 'OPEN',
    created_at           TIMESTAMPTZ      NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_tickets_grid_cell_id ON tickets (grid_cell_id);
CREATE INDEX IF NOT EXISTS idx_tickets_status       ON tickets (status);
