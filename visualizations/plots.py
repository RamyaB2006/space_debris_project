# visualizations/plots.py
"""
Plotly visualizations for the dashboard: 3D orbit, density, timeline.[web:72][web:67][web:74]
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def build_3d_orbit_plot(df_positions: pd.DataFrame, primary_sat: str):
    """
    3D line plot of orbits for all satellites; highlight primary in red.
    """
    fig = go.Figure()

    for name, df_sat in df_positions.groupby("satellite"):
        color = "red" if name == primary_sat else "blue"
        width = 4 if name == primary_sat else 1

        fig.add_trace(
            go.Scatter3d(
                x=df_sat["x_km"],
                y=df_sat["y_km"],
                z=df_sat["z_km"],
                mode="lines",
                name=name,
                line=dict(color=color, width=width),
            )
        )

    fig.update_layout(
        title="3D Orbits (ECI frame)",
        scene=dict(
            xaxis_title="X (km)",
            yaxis_title="Y (km)",
            zaxis_title="Z (km)",
        ),
        height=600,
    )
    return fig


def build_debris_density_heatmap(df_density: pd.DataFrame):
    """
    Simple bar chart of counts vs distance bin.
    """
    if df_density.empty:
        return go.Figure()

    fig = px.bar(
        df_density,
        x="distance_bin_km",
        y="count",
        labels={"distance_bin_km": "Distance bin (km)", "count": "Count"},
        title="Debris Distance Distribution",
    )
    return fig


def build_close_approach_timeline(df_distances: pd.DataFrame, max_objects: int = 10):
    """
    Line plot of distance over time for the closest few secondary objects.
    """
    if df_distances.empty:
        return go.Figure()

    secondaries = list(df_distances["secondary"].unique())[:max_objects]
    df_plot = df_distances[df_distances["secondary"].isin(secondaries)]

    fig = px.line(
        df_plot,
        x="time_index",
        y="distance_km",
        color="secondary",
        labels={"time_index": "Time step index", "distance_km": "Distance (km)"},
        title="Close-Approach Timeline",
    )
    return fig
