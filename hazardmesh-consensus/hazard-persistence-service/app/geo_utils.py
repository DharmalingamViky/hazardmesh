from app.config import settings

def get_grid_cell_id(latitude: float, longitude: float) -> tuple[str, float, float]:
    """
    Snaps a GPS coordinate to the nearest geo-grid cell center.

    Grid cell size is configured via GEO_CELL_SIZE (default 0.0003 degrees ~ 33 meters).

    Why 33 meters?
    - Too small (e.g. 5m): Two vehicles in different lanes never group. No dedup.
    - Too large (e.g. 200m): Totally different potholes merge into one. Purpose lost.
    - 33 meters: Covers the same pothole across both lanes and minor GPS drift.

    Returns:
        grid_cell_id: Unique string key for this cell (e.g. "40.4464_-79.9497")
        cell_center_lat: The snapped latitude of the cell center
        cell_center_lon: The snapped longitude of the cell center
    """
    cell_size = settings.GEO_CELL_SIZE

    # Snap to nearest grid cell center
    snapped_lat = round(round(latitude / cell_size) * cell_size, 7)
    snapped_lon = round(round(longitude / cell_size) * cell_size, 7)

    cell_id = f"{snapped_lat}_{snapped_lon}"

    return cell_id, snapped_lat, snapped_lon

def haversine_distance_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great-circle distance in meters between two GPS points.
    Used for validation and debugging only.
    """
    import math
    R = 6_371_000  # Earth radius in meters

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2) ** 2
         + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2)

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c
