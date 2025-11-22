"""Data loading helpers for AIS positions, vessel metadata, PSC history, and regions."""
from __future__ import annotations

from pathlib import Path
from typing import Iterable

import geopandas as gpd
import pandas as pd

from .config import DEFAULT_AIS_PATH, DEFAULT_PSC_PATH, DEFAULT_REGIONS_PATH, DEFAULT_VESSELS_PATH

REQUIRED_AIS_COLUMNS = {"mmsi", "timestamp", "lat", "lon", "sog"}
REQUIRED_VESSEL_COLUMNS = {
    "mmsi",
    "imo",
    "name",
    "dwt",
    "vessel_type",
    "year_built",
    "yard",
    "flag",
    "main_engine",
}
REQUIRED_PSC_COLUMNS = {
    "imo",
    "inspection_date",
    "port",
    "authority",
    "deficiencies",
    "detained",
}
REQUIRED_REGION_COLUMNS = {"region_name"}


def _validate_columns(df: pd.DataFrame, required: Iterable[str], source: Path) -> None:
    missing = set(required) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns {missing} in {source}")


def load_ais_positions(path: Path | str = DEFAULT_AIS_PATH) -> pd.DataFrame:
    """Load AIS positions from CSV into a cleaned DataFrame.

    Args:
        path: CSV path containing AIS positions.

    Returns:
        DataFrame with parsed timestamps and appropriate dtypes.
    """

    path = Path(path)
    df = pd.read_csv(
        path,
        dtype={
            "mmsi": "Int64",
            "imo": "Int64",
            "lat": float,
            "lon": float,
            "sog": float,
            "draft": float,
            "heading": float,
        },
    )
    _validate_columns(df, REQUIRED_AIS_COLUMNS, path)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    df = df.dropna(subset=["timestamp", "mmsi", "lat", "lon", "sog"])
    return df


def load_vessels(path: Path | str = DEFAULT_VESSELS_PATH) -> pd.DataFrame:
    """Load vessel metadata from CSV.

    Args:
        path: CSV path containing vessel metadata.

    Returns:
        Cleaned DataFrame with enforced dtypes.
    """

    path = Path(path)
    df = pd.read_csv(
        path,
        dtype={
            "mmsi": "Int64",
            "imo": "Int64",
            "name": str,
            "dwt": float,
            "vessel_type": str,
            "year_built": "Int64",
            "yard": str,
            "flag": str,
            "main_engine": str,
            "manager": str,
        },
    )
    _validate_columns(df, REQUIRED_VESSEL_COLUMNS, path)
    return df


def load_psc_history(path: Path | str = DEFAULT_PSC_PATH) -> pd.DataFrame:
    """Load port state control inspection records."""

    path = Path(path)
    df = pd.read_csv(
        path,
        dtype={
            "imo": "Int64",
            "port": str,
            "authority": str,
            "deficiencies": "Int64",
            "detained": str,
            "defect_categories": str,
        },
    )
    _validate_columns(df, REQUIRED_PSC_COLUMNS, path)
    df["inspection_date"] = pd.to_datetime(df["inspection_date"], errors="coerce").dt.date
    df["detained"] = df["detained"].astype(str).str.lower().isin({"true", "1", "yes"})
    df = df.dropna(subset=["inspection_date", "imo"])
    return df


def load_regions(path: Path | str = DEFAULT_REGIONS_PATH) -> gpd.GeoDataFrame:
    """Load regional polygon geometries using GeoPandas."""

    path = Path(path)
    gdf = gpd.read_file(path)
    _validate_columns(gdf, REQUIRED_REGION_COLUMNS, path)
    if gdf.crs is None:
        gdf = gdf.set_crs(epsg=4326)
    elif gdf.crs.to_epsg() != 4326:
        gdf = gdf.to_crs(epsg=4326)
    return gdf


__all__ = [
    "load_ais_positions",
    "load_vessels",
    "load_psc_history",
    "load_regions",
]