# core/collision_detection.py
"""
Compute distances and basic debris density metrics between satellites.[web:14][web:26]
"""

from typing import List, Dict
import numpy as np
import pandas as pd

from config import SAFE_DISTANCE_KM, LOW_RISK_DISTANCE_KM, HIGH_RISK_DISTANCE_KM


def compute_pairwise_distances(
    df_positions: pd.DataFrame,
    primary_sat: str,
    others: List[str],
) -> pd.DataFrame:
    """
    Compute Euclidean distance between primary_sat and each satellite in others
    for each time step.
    """
    df_primary = df_positions[df_positions["satellite"] == primary_sat]
    df_others = df_positions[df_positions["satellite"].isin(others)]

    primary_xyz = df_primary.set_index("time_index")[["x_km", "y_km", "z_km"]]
    records = []

    for secondary in others:
        sec_xyz = (
            df_others[df_others["satellite"] == secondary]
            .set_index("time_index")[["x_km", "y_km", "z_km"]]
        )

        combined = primary_xyz.join(sec_xyz, lsuffix="_p", rsuffix="_s", how="inner")
        if combined.empty:
            continue

        dx = combined["x_km_p"] - combined["x_km_s"]
        dy = combined["y_km_p"] - combined["y_km_s"]
        dz = combined["z_km_p"] - combined["z_km_s"]
        dist = np.sqrt(dx**2 + dy**2 + dz**2)

        for t_idx, d in dist.items():
            records.append(
                {
                    "time_index": t_idx,
                    "primary": primary_sat,
                    "secondary": secondary,
                    "distance_km": float(d),
                }
            )

    df = pd.DataFrame.from_records(records)

    # Drop any NaN distances so later plots only see valid numbers.[web:75][web:52]
    if not df.empty:
        df = df.dropna(subset=["distance_km"])

    return df


def summarize_min_distance(df_distances: pd.DataFrame) -> Dict[str, float]:
    """
    For each secondary satellite, compute its minimum distance to the primary.
    """
    if df_distances.empty:
        return {}
    return df_distances.groupby("secondary")["distance_km"].min().to_dict()


def build_debris_density_heatmap_data(
    df_distances: pd.DataFrame,
    bins: int = 20,
) -> pd.DataFrame:
    """
    Build data for a simple histogram over distance, used as a density plot.

    Safely handles cases where all distances are NaN or missing.
    """
    if df_distances.empty:
        return pd.DataFrame(columns=["distance_bin_km", "count"])

    # Remove NaN distances before computing histogram.
    distances = df_distances["distance_km"].dropna().values
    if distances.size == 0 or not np.isfinite(distances).any():
        return pd.DataFrame(columns=["distance_bin_km", "count"])

    hist, edges = np.histogram(distances, bins=bins)
    centers = 0.5 * (edges[:-1] + edges[1:])

    return pd.DataFrame({"distance_bin_km": centers, "count": hist})
