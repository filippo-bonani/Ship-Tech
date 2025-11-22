"""Geospatial helpers for assigning AIS positions to regions."""
from __future__ import annotations

import geopandas as gpd
import pandas as pd


OTHER_REGION = "Other"


def assign_region(positions: pd.DataFrame, regions_gdf: gpd.GeoDataFrame) -> pd.DataFrame:
    """Attach a ``region_name`` to AIS points via spatial join."""

    if positions.empty:
        return positions.copy()

    geo_positions = gpd.GeoDataFrame(
        positions.copy(),
        geometry=gpd.points_from_xy(positions["lon"], positions["lat"]),
        crs="EPSG:4326",
    )
    if regions_gdf.crs is None:
        regions_gdf = regions_gdf.set_crs(epsg=4326)
    elif regions_gdf.crs.to_epsg() != 4326:
        regions_gdf = regions_gdf.to_crs(epsg=4326)

    joined = gpd.sjoin(geo_positions, regions_gdf[["region_name", "geometry"]], how="left", predicate="within")
    joined["region_name"] = joined["region_name"].fillna(OTHER_REGION)
    return pd.DataFrame(joined.drop(columns=["geometry", "index_right"]))


def filter_region(positions: pd.DataFrame, region_name: str) -> pd.DataFrame:
    """Return AIS positions limited to a specific region label."""

    if "region_name" not in positions.columns:
        raise ValueError("positions DataFrame must include 'region_name'")
    return positions[positions["region_name"] == region_name].copy()


__all__ = ["assign_region", "filter_region", "OTHER_REGION"]