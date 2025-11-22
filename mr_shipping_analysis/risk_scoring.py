"""Heuristic technical risk scoring using vessel metadata and PSC history."""
from __future__ import annotations

from datetime import datetime
from typing import Tuple

import numpy as np
import pandas as pd

HIGH_QUALITY_YARDS = {"korea", "south korea", "japan"}
MEDIUM_QUALITY_YARDS = {"china"}
ROBUST_ENGINES = {"man b&w", "wartsila"}


def _yard_score(yard: str | float) -> float:
    if isinstance(yard, float) and np.isnan(yard):
        return -0.5
    yard_lower = str(yard).strip().lower()
    if any(label in yard_lower for label in HIGH_QUALITY_YARDS):
        return 1.0
    if any(label in yard_lower for label in MEDIUM_QUALITY_YARDS):
        return -0.5
    return 0.0


def _engine_score(engine: str | float) -> float:
    if isinstance(engine, float) and np.isnan(engine):
        return 0.0
    engine_lower = str(engine).lower()
    if any(keyword in engine_lower for keyword in ROBUST_ENGINES):
        return 0.5
    return 0.0


def _psc_scores(psc: pd.DataFrame) -> Tuple[float, float]:
    if psc.empty:
        return 0.0, 0.0
    avg_def = psc["deficiencies"].mean()
    detentions = psc.get("detained", pd.Series(dtype=bool)).fillna(False).sum()
    return float(avg_def), float(detentions)


def compute_technical_risk_score(vessels: pd.DataFrame, psc: pd.DataFrame) -> pd.DataFrame:
    """Compute a technical risk score per vessel using simple heuristics."""

    if vessels.empty:
        return pd.DataFrame(
            columns=[
                "imo",
                "mmsi",
                "name",
                "tech_risk_score",
                "tech_risk_category",
                "age_score",
                "yard_score",
                "engine_score",
                "psc_score",
                "avg_deficiencies",
                "detentions",
            ]
        )

    current_year = datetime.utcnow().year
    psc = psc.copy()
    psc_grouped = psc.groupby("imo") if not psc.empty else None

    scores = []
    for _, vessel in vessels.iterrows():
        base_score = 5.0
        age = current_year - int(vessel.get("year_built", current_year)) if pd.notnull(vessel.get("year_built")) else None
        age_score = 0.0
        if age is not None:
            if age < 10:
                age_score = 1.0
            elif 10 <= age <= 15:
                age_score = 0.0
            elif 16 <= age <= 20:
                age_score = -1.0
            else:
                age_score = -2.0

        yard_score = _yard_score(vessel.get("yard"))
        engine_score = _engine_score(vessel.get("main_engine"))

        vessel_psc = (
            psc_grouped.get_group(vessel["imo"]) if psc_grouped is not None and vessel["imo"] in psc_grouped.groups else pd.DataFrame()
        )
        avg_def, detentions = _psc_scores(vessel_psc)
        if avg_def <= 3:
            psc_score = 1.0
        elif avg_def <= 7:
            psc_score = 0.0
        else:
            psc_score = -1.0
        if detentions > 0:
            psc_score -= 2.0

        raw_score = base_score + age_score + yard_score + engine_score + psc_score
        tech_risk_score = float(np.clip(raw_score, 0.0, 10.0))
        if tech_risk_score <= 3:
            category = "High risk"
        elif tech_risk_score <= 6:
            category = "Medium risk"
        else:
            category = "Low risk"

        scores.append(
            {
                "imo": vessel.get("imo"),
                "mmsi": vessel.get("mmsi"),
                "name": vessel.get("name"),
                "tech_risk_score": tech_risk_score,
                "tech_risk_category": category,
                "age_score": age_score,
                "yard_score": yard_score,
                "engine_score": engine_score,
                "psc_score": psc_score,
                "avg_deficiencies": avg_def,
                "detentions": detentions,
            }
        )

    return pd.DataFrame(scores)


__all__ = ["compute_technical_risk_score"]