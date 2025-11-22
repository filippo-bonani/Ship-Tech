"""Analytical metrics derived from AIS positions."""
from __future__ import annotations

import pandas as pd


def compute_ballast_ratio(positions: pd.DataFrame, freq: str = "W") -> pd.DataFrame:
    """Calculate ballast ratios by region and time period."""

    required = {"timestamp", "region_name", "status"}
    missing = required - set(positions.columns)
    if missing:
        raise ValueError(f"positions DataFrame missing columns: {missing}")
    if positions.empty:
        return pd.DataFrame(columns=["region_name", "period", "ballast_count", "total_count", "ballast_ratio"])

    positions = positions.copy()
    positions["timestamp"] = pd.to_datetime(positions["timestamp"], utc=True)

    grouper = ["region_name", pd.Grouper(key="timestamp", freq=freq, label="left")]
    aggregated = (
        positions
        .groupby(grouper)
        .agg(
            ballast_count=("status", lambda s: (s == "ballast").sum()),
            total_count=("status", "count"),
        )
    )
    aggregated["ballast_ratio"] = aggregated["ballast_count"] / aggregated["total_count"].replace(0, pd.NA)
    aggregated = aggregated.reset_index().rename(columns={"timestamp": "period"})
    return aggregated


def compute_region_fleet_share(
    positions: pd.DataFrame, total_fleet_size: int, freq: str = "M"
) -> pd.DataFrame:
    """Share of fleet present in each region within the period."""

    required = {"timestamp", "region_name", "mmsi"}
    missing = required - set(positions.columns)
    if missing:
        raise ValueError(f"positions DataFrame missing columns: {missing}")
    if total_fleet_size <= 0:
        raise ValueError("total_fleet_size must be positive")
    if positions.empty:
        return pd.DataFrame(columns=["period", "region_name", "vessel_count", "fleet_share"])

    positions = positions.copy()
    positions["timestamp"] = pd.to_datetime(positions["timestamp"], utc=True)
    grouper = [pd.Grouper(key="timestamp", freq=freq, label="left"), "region_name"]

    vessel_counts = (
        positions
        .dropna(subset=["mmsi"])
        .groupby(grouper)["mmsi"]
        .nunique()
        .rename("vessel_count")
        .reset_index()
    )
    vessel_counts["fleet_share"] = vessel_counts["vessel_count"] / total_fleet_size
    vessel_counts = vessel_counts.rename(columns={"timestamp": "period"})
    return vessel_counts


__all__ = ["compute_ballast_ratio", "compute_region_fleet_share"]