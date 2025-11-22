"""Configuration defaults and constants for the MR shipping analysis package.

Assumptions:
    - Default file paths point to CSV/shapefile names expected in a working directory.
    - Users can override these paths when calling loader functions.
"""
from __future__ import annotations

from pathlib import Path

# Default data locations (can be overridden by callers)
DEFAULT_AIS_PATH: Path = Path("ais_positions.csv")
DEFAULT_VESSELS_PATH: Path = Path("vessels.csv")
DEFAULT_PSC_PATH: Path = Path("psc_history.csv")
DEFAULT_REGIONS_PATH: Path = Path("regions.shp")

# Vessel class constants
MR1_DWT_MIN: float = 35_000
MR1_DWT_MAX: float = 45_000
DRAFT_LADEN_THRESHOLD_RATIO: float = 0.60

# Allowed vessel type labels considered as MR product tankers
MR_VESSEL_TYPES = {
    "Chemical/Oil Products Tanker",
    "Oil Products Tanker",
    "Oil/Chemical Tanker",
}

__all__ = [
    "DEFAULT_AIS_PATH",
    "DEFAULT_VESSELS_PATH",
    "DEFAULT_PSC_PATH",
    "DEFAULT_REGIONS_PATH",
    "MR1_DWT_MIN",
    "MR1_DWT_MAX",
    "DRAFT_LADEN_THRESHOLD_RATIO",
    "MR_VESSEL_TYPES",
]