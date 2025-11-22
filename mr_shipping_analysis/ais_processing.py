"""Utilities for cleansing and enriching AIS data with vessel metadata."""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from .config import DRAFT_LADEN_THRESHOLD_RATIO, MR_VESSEL_TYPES


def filter_mr1_vessels(vessels: pd.DataFrame, dwt_min: float, dwt_max: float) -> pd.DataFrame:
    """Filter MR1-size product tankers.

    Args:
        vessels: Vessel metadata DataFrame.
        dwt_min: Minimum deadweight threshold.
        dwt_max: Maximum deadweight threshold.

    Returns:
        DataFrame subset of MR1 vessels.
    """

    if vessels.empty:
        return vessels.copy()

    type_mask = vessels["vessel_type"].isin(MR_VESSEL_TYPES)
    dwt_mask = vessels["dwt"].between(dwt_min, dwt_max, inclusive="both")
    return vessels[type_mask & dwt_mask].copy()


def attach_vessel_metadata(ais: pd.DataFrame, vessels: pd.DataFrame) -> pd.DataFrame:
    """Merge AIS positions with vessel metadata on MMSI.

    Rows without a matching vessel are dropped to keep analyses consistent.
    """

    if ais.empty or vessels.empty:
        return pd.DataFrame(columns=ais.columns.union(vessels.columns))

    merged = ais.merge(vessels, on="mmsi", how="left", suffixes=("", "_vessel"))
    missing = merged["imo"].isna()
    if missing.any():
        warnings.warn(
            "Dropping AIS rows without vessel metadata",
            stacklevel=2,
        )
        merged = merged[~missing]
    return merged.reset_index(drop=True)


def _compute_draft_thresholds(ais: pd.DataFrame) -> pd.Series:
    """Compute per-vessel draft threshold for laden status."""

    max_draft = ais.groupby("mmsi")["draft"].transform("max")
    threshold = max_draft * DRAFT_LADEN_THRESHOLD_RATIO
    return threshold


def estimate_ballast_status(ais: pd.DataFrame) -> pd.DataFrame:
    """Classify AIS points as ballast or laden based on draft observations."""

    if "draft" not in ais.columns:
        raise ValueError("AIS DataFrame must include a 'draft' column")

    result = ais.copy()
    result["draft"] = result["draft"].astype(float)
    result["max_draft_threshold"] = _compute_draft_thresholds(result)

    status = np.full(len(result), "unknown", dtype=object)
    known_draft = result["draft"].notna() & result["max_draft_threshold"].notna()
    status[known_draft & (result["draft"] >= result["max_draft_threshold"])] = "laden"
    status[known_draft & (result["draft"] < result["max_draft_threshold"])] = "ballast"
    result["status"] = status
    return result.drop(columns=["max_draft_threshold"])


__all__ = [
    "filter_mr1_vessels",
    "attach_vessel_metadata",
    "estimate_ballast_status",
]