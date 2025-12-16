# core/risk_classification.py
"""
Classify collision risk based on closest approach distances.
"""

from typing import Dict, Tuple

from config import SAFE_DISTANCE_KM, LOW_RISK_DISTANCE_KM, HIGH_RISK_DISTANCE_KM


def classify_distance(distance_km: float) -> str:
    """
    Return "Safe", "Low Risk", or "High Risk (Collision Warning)".
    """
    if distance_km <= HIGH_RISK_DISTANCE_KM:
        return "High Risk (Collision Warning)"
    if distance_km <= LOW_RISK_DISTANCE_KM:
        return "Low Risk"
    if distance_km <= SAFE_DISTANCE_KM:
        return "Safe"
    return "Safe"


def overall_risk_from_min_distances(min_distances: Dict[str, float]) -> Tuple[str, float]:
    """
    Given {sat_name: min_distance_km}, compute global min distance and label.
    """
    if not min_distances:
        return "Safe", float("inf")

    global_min = min(min_distances.values())
    return classify_distance(global_min), global_min
