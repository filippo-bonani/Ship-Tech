"""Example end-to-end analysis for MR product tankers.

This script demonstrates how to:
    1. Load AIS, vessel metadata, PSC history, and regions.
    2. Filter MR1 vessels.
    3. Attach metadata to AIS positions and classify ballast/laden.
    4. Assign geographic regions.
    5. Compute ballast ratios and fleet shares.
    6. Compute technical risk scores.
"""
from __future__ import annotations

import matplotlib.pyplot as plt

from mr_shipping_analysis import (
    DEFAULT_AIS_PATH,
    DEFAULT_PSC_PATH,
    DEFAULT_REGIONS_PATH,
    DEFAULT_VESSELS_PATH,
    MR1_DWT_MAX,
    MR1_DWT_MIN,
    attach_vessel_metadata,
    compute_ballast_ratio,
    compute_region_fleet_share,
    compute_technical_risk_score,
    estimate_ballast_status,
    filter_mr1_vessels,
    load_ais_positions,
    load_psc_history,
    load_regions,
    load_vessels,
    assign_region,
)


def main() -> None:
    # 1) Load raw data
    vessels = load_vessels(DEFAULT_VESSELS_PATH)
    ais = load_ais_positions(DEFAULT_AIS_PATH)
    psc = load_psc_history(DEFAULT_PSC_PATH)
    regions = load_regions(DEFAULT_REGIONS_PATH)

    # 2) MR1 vessel filter
    mr1_vessels = filter_mr1_vessels(vessels, MR1_DWT_MIN, MR1_DWT_MAX)

    # 3) Attach vessel metadata to AIS and retain MR1 only
    ais_with_meta = attach_vessel_metadata(ais, mr1_vessels)

    # 4) Classify ballast vs laden
    ais_status = estimate_ballast_status(ais_with_meta)

    # 5) Assign regions
    ais_regionalized = assign_region(ais_status, regions)

    # 6) Metrics
    europe_ballast = compute_ballast_ratio(ais_regionalized[ais_regionalized["region_name"].isin(["Europe"])] , freq="W")
    usg_ballast = compute_ballast_ratio(ais_regionalized[ais_regionalized["region_name"].isin(["USG"])] , freq="W")

    fleet_share_europe = compute_region_fleet_share(
        ais_regionalized, total_fleet_size=len(mr1_vessels), freq="M"
    )
    fleet_share_europe = fleet_share_europe[fleet_share_europe["region_name"] == "Europe"]

    # 7) Technical risk
    risk_scores = compute_technical_risk_score(mr1_vessels, psc)
    top_low_risk = risk_scores.sort_values("tech_risk_score", ascending=False).head(10)
    top_high_risk = risk_scores.sort_values("tech_risk_score", ascending=True).head(10)

    # 8) Present results
    print("=== Weekly ballast ratio: Europe ===")
    print(europe_ballast.head())
    print("\n=== Weekly ballast ratio: USG ===")
    print(usg_ballast.head())

    print("\n=== Monthly MR1 fleet share: Europe ===")
    print(fleet_share_europe[["period", "vessel_count", "fleet_share"]].head())

    print("\n=== Top 10 lowest-risk MR1 vessels ===")
    print(top_low_risk[["imo", "name", "tech_risk_score", "tech_risk_category"]])

    print("\n=== Top 10 highest-risk MR1 vessels ===")
    print(top_high_risk[["imo", "name", "tech_risk_score", "tech_risk_category"]])

    try:
        fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=False)
        if not europe_ballast.empty:
            axes[0].plot(europe_ballast["period"], europe_ballast["ballast_ratio"], label="Europe")
        if not usg_ballast.empty:
            axes[0].plot(usg_ballast["period"], usg_ballast["ballast_ratio"], label="USG")
        axes[0].set_ylabel("Ballast ratio")
        axes[0].legend()
        axes[0].set_title("Weekly ballast ratio")

        if not fleet_share_europe.empty:
            axes[1].plot(
                fleet_share_europe["period"],
                fleet_share_europe["fleet_share"],
                label="Europe fleet share",
            )
        axes[1].set_ylabel("Fleet share")
        axes[1].set_title("Monthly MR1 fleet share in Europe")
        plt.tight_layout()
        plt.show()
    except Exception as exc:  # pragma: no cover - plotting optional
        print(f"Plotting skipped: {exc}")


if __name__ == "__main__":
    main()