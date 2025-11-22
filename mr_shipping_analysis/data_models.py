"""Typed containers describing AIS, vessel, and PSC records."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional


@dataclass
class Vessel:
    """Metadata for a single vessel."""

    mmsi: int
    imo: int
    name: str
    dwt: float
    vessel_type: str
    year_built: int
    yard: str
    flag: str
    main_engine: str
    manager: Optional[str] = None


@dataclass
class AISPosition:
    """Single AIS position report."""

    mmsi: int
    imo: Optional[int]
    timestamp: datetime
    lat: float
    lon: float
    sog: float
    draft: Optional[float] = None
    heading: Optional[float] = None
    nav_status: Optional[str] = None


@dataclass
class PSCInspection:
    """Port State Control inspection record."""

    imo: int
    inspection_date: date
    port: str
    authority: str
    deficiencies: int
    detained: bool
    defect_categories: Optional[str] = None


__all__ = ["Vessel", "AISPosition", "PSCInspection"]
