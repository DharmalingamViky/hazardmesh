"""Per-vehicle deduplication for pothole detections.

Suppresses a detection if the same vehicle has already reported a pothole
within DEDUP_TIME_SECS AND DEDUP_DISTANCE_M of the new one.

Uses the SENSOR timestamp (not wall clock) for time comparisons, so dedup
behaves consistently whether replaying a CSV or running live.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from ml_training.streaming.config import DEDUP_DISTANCE_M, DEDUP_TIME_SECS

_EARTH_RADIUS_M = 6_371_000.0


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in meters between two lat/lon points."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return _EARTH_RADIUS_M * c


@dataclass
class LastDetection:
    sensor_ts: float
    lat: float
    lon: float


class DedupTracker:
    """Tracks the most recent published detection per vehicle.

    A new detection is suppressed only if BOTH time-close AND space-close to
    the last one (so a stopped vehicle still gets one detection, and a moving
    vehicle covering distance gets fresh detections even within the window).
    """

    def __init__(
        self,
        time_secs: float = DEDUP_TIME_SECS,
        distance_m: float = DEDUP_DISTANCE_M,
    ) -> None:
        self._time_secs = time_secs
        self._distance_m = distance_m
        self._last: dict[str, LastDetection] = {}

    def should_publish(
        self,
        vehicle_id: str,
        lat: float,
        lon: float,
        sensor_ts: float,
    ) -> bool:
        prev = self._last.get(vehicle_id)
        if prev is None:
            return True
        dt = sensor_ts - prev.sensor_ts
        if dt > self._time_secs or dt < 0:
            return True
        if haversine_m(prev.lat, prev.lon, lat, lon) > self._distance_m:
            return True
        return False

    def record(self, vehicle_id: str, lat: float, lon: float, sensor_ts: float) -> None:
        self._last[vehicle_id] = LastDetection(sensor_ts=sensor_ts, lat=lat, lon=lon)
