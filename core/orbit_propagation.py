# core/orbit_propagation.py
"""
Use Skyfield to propagate satellite orbits over a time grid.[web:8][web:17][web:69]
"""

from typing import Dict, List
import numpy as np
import pandas as pd
from skyfield.api import Loader, EarthSatellite

from config import PREDICTION_HOURS, TIME_STEP_MINUTES

load = Loader("skyfield_data")


def build_time_grid(hours: int = PREDICTION_HOURS, step_minutes: int = TIME_STEP_MINUTES):
    """
    Build a Skyfield Time array from t0 to t0 + hours, sampled every step_minutes.
    """
    ts = load.timescale()
    num_steps = int(hours * 60 / step_minutes) + 1
    minutes = np.linspace(0, hours * 60, num_steps)
    # Fixed reference date; relative spacing is what matters.
    time = ts.utc(2025, 1, 1, 0, minutes)
    return time


def propagate_orbits(
    satellites: Dict[str, EarthSatellite],
    selected_names: List[str],
    hours: int = PREDICTION_HOURS,
    step_minutes: int = TIME_STEP_MINUTES,
) -> pd.DataFrame:
    """
    Propagate positions for the given satellites and return a table of x,y,z in km.

    Safely filters names to avoid KeyError.
    """
    valid_names = [n for n in selected_names if n is not None and n in satellites]

    if not valid_names:
        return pd.DataFrame(columns=["satellite", "time_index", "x_km", "y_km", "z_km"])

    time = build_time_grid(hours=hours, step_minutes=step_minutes)
    records = []

    for name in valid_names:
        sat = satellites[name]
        geocentric = sat.at(time)
        x, y, z = geocentric.position.km

        for i in range(len(time)):
            records.append(
                {
                    "satellite": name,
                    "time_index": i,
                    "x_km": x[i],
                    "y_km": y[i],
                    "z_km": z[i],
                }
            )

    return pd.DataFrame.from_records(records)
