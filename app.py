# app.py
"""
Streamlit dashboard for the Space Debris Collision Prediction System.

Run with:
    streamlit run app.py
"""

import random
from typing import Dict, List

import streamlit as st

from core.tle_loader import load_tle_satellites
from core.orbit_propagation import propagate_orbits
from core.collision_detection import (
    compute_pairwise_distances,
    summarize_min_distance,
    build_debris_density_heatmap_data,
)
from core.risk_classification import overall_risk_from_min_distances
from visualizations.plots import (
    build_3d_orbit_plot,
    build_debris_density_heatmap,
    build_close_approach_timeline,
)
from config import MAX_OBJECTS, PREDICTION_HOURS


def pick_random_satellites(
    satellites: Dict[str, object],
    max_objects: int = MAX_OBJECTS,
) -> List[str]:
    """
    Pick up to max_objects string keys from the satellites dict.[web:34]
    """
    if not isinstance(satellites, dict):
        return []

    names = [k for k in satellites.keys() if isinstance(k, str)]

    if len(names) <= max_objects:
        return names

    return random.sample(names, max_objects)


def main():
    st.set_page_config(
        page_title="Space Debris Collision Prediction System",
        layout="wide",
    )

    st.title("Space Debris Collision Prediction System")
    st.markdown(
        """
This educational dashboard:

- Loads NASA/NORAD TLE data (or a small offline sample).
- Propagates orbits for 24 hours using Skyfield.
- Finds close approaches between a chosen satellite and nearby objects.
- Classifies collision risk and shows interactive visualizations.
"""
    )

    # Sidebar: load data and configuration
    st.sidebar.header("Configuration")

    st.sidebar.write("Loading TLE data...")
    satellites = load_tle_satellites(use_cache=True)

    if not isinstance(satellites, dict) or len(satellites) == 0:
        st.sidebar.error("No satellite data loaded.")
        st.error("No satellite data available. Check TLE URLs and fallback configuration.")
        return

    st.sidebar.success(f"Loaded {len(satellites)} objects from TLE sources.")

    limited_names = pick_random_satellites(satellites, max_objects=MAX_OBJECTS)

    if not limited_names:
        st.error("No valid satellite names parsed from TLE data.")
        return

    primary_sat_name = st.sidebar.selectbox(
        "Select primary satellite",
        options=limited_names,
    )

    debris_names = [n for n in limited_names if n != primary_sat_name]
    st.sidebar.write(f"Using {len(debris_names)} debris objects.")

    if st.sidebar.button("Run Prediction"):
        selected_names = [
            n for n in [primary_sat_name] + debris_names
            if n is not None and n in satellites
        ]

        if primary_sat_name is None or primary_sat_name not in satellites:
            st.error("Selected satellite not found in loaded data.")
            return

        if len(selected_names) <= 1:
            st.warning("Need at least one debris object to compare against.")
            return

        with st.spinner("Propagating orbits and computing distances..."):
            df_positions = propagate_orbits(
                satellites, selected_names, hours=PREDICTION_HOURS
            )

            if df_positions.empty:
                st.error("No positions computed. Try again or choose another satellite.")
                return

            debris_for_dist = [n for n in selected_names if n != primary_sat_name]
            df_distances = compute_pairwise_distances(
                df_positions, primary_sat=primary_sat_name, others=debris_for_dist
            )

            if df_distances.empty:
                st.warning("No distance data available for this selection.")
                return

            min_distances = summarize_min_distance(df_distances)
            risk_label, global_min = overall_risk_from_min_distances(min_distances)

        st.success("Prediction complete.")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Collision Risk Level")
            st.metric("Risk classification", risk_label)
            if global_min != float("inf"):
                st.write(f"Minimum distance: {global_min:.2f} km")
            else:
                st.write("No distances computed.")

        with col2:
            st.subheader("Primary Satellite")
            st.write(primary_sat_name)

        st.subheader("3D Orbit Visualization")
        fig_orbit = build_3d_orbit_plot(df_positions, primary_sat=primary_sat_name)
        # use_container_width=True -> width='stretch'[web:72]
        st.plotly_chart(fig_orbit, width="stretch")

        st.subheader("Debris Distance Distribution")
        df_density = build_debris_density_heatmap_data(df_distances, bins=20)
        fig_density = build_debris_density_heatmap(df_density)
        st.plotly_chart(fig_density, width="stretch")

        st.subheader("Close-Approach Timeline (Next 24 Hours)")
        fig_timeline = build_close_approach_timeline(df_distances, max_objects=10)
        st.plotly_chart(fig_timeline, width="stretch")

        with st.expander("Raw close-approach data"):
            st.dataframe(df_distances.head(200))
    else:
        st.info("Use the sidebar to choose a satellite, then click 'Run Prediction'.")


if __name__ == "__main__":
    main()
