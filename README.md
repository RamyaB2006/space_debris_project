# 🚀 Space Debris Collision Prediction System  
***

## 📌 Project Overview  

The **Space Debris Collision Prediction System** is a Python-based analytical dashboard that predicts potential close approaches between operational satellites and surrounding space debris using **NASA/NORAD TLE data**. It propagates satellite orbits for the next **24 hours**, computes inter-object distances at each timestep, and classifies collision risk levels using simple, configurable thresholds.  

Built as a **laptop-friendly prototype**, the system focuses on clarity, modularity, and interactivity: a user selects a primary satellite, runs a simulation, and explores results via **3D orbit visualization**, **debris distance distribution**, and a **close-approach timeline** in a Streamlit web dashboard.  

***

## 🎯 Objectives  

- **Ingest TLE data** for active satellites and debris from public sources (with an offline fallback sample).  
- **Propagate orbits** of a selected satellite and nearby objects over a 24‑hour prediction window using Skyfield.  
- **Compute close-approach distances** between a chosen primary satellite and surrounding debris at regular time steps.  
- **Classify collision risk** into _Safe_, _Low Risk_, and _High Risk (Collision Warning)_ based on radial separation thresholds.  
- **Visualize orbital behavior** through interactive 3D plots, distance histograms, and distance-vs-time charts.  
- **Provide a modular codebase** that is easy to extend with more advanced dynamics, ML models, or additional data sources.  

***

## 🔧 System Architecture  

1. **TLE Data Ingestion Layer**  
   - Fetches TLE text from configurable Celestrak URLs (active satellites, stations, etc.).  
   - Parses 3-line TLE blocks (**Name + Line 1 + Line 2**) into a dictionary keyed by satellite name.  
   - Converts each TLE into a Skyfield `EarthSatellite` object.  
   - Includes a **built-in fallback TLE sample** (e.g., ISS + dummy debris) for offline use or when network fetching fails.  

2. **Orbit Propagation Layer**  
   - Builds a **time grid** covering the next 24 hours with a configurable step size (e.g., every 10 minutes).  
   - Uses Skyfield to propagate each satellite’s state across this time grid in an Earth-Centered Inertial (ECI) frame.  
   - Stores results in a **Pandas DataFrame** with columns:  
     - `satellite` – satellite name  
     - `time_index` – discrete time step index  
     - `x_km`, `y_km`, `z_km` – position in kilometers in ECI coordinates  

3. **Collision / Conjunction Detection Layer**  
   - User selects a **primary satellite** from a dropdown list in the dashboard.  
   - Remaining objects in the sampled set are treated as **candidate debris**.  
   - For each time step and each debris object:  
     - Retrieves primary and debris position vectors.  
     - Computes Euclidean distance: √(Δx² + Δy² + Δz²).  
   - Aggregates results into a distance table with columns:  
     - `time_index`, `primary`, `secondary`, `distance_km`.  

4. **Risk Classification Layer**  
   - Derives **minimum distance per debris object** across all time steps.  
   - Determines **global minimum distance** for the scenario.  
   - Applies threshold-based rules:  
     - `distance ≤ HIGH_RISK_DISTANCE_KM` → **High Risk (Collision Warning)**  
     - `HIGH_RISK_DISTANCE_KM < distance ≤ LOW_RISK_DISTANCE_KM` → **Low Risk**  
     - `LOW_RISK_DISTANCE_KM < distance ≤ SAFE_DISTANCE_KM` → **Safe (close but acceptable)**  
     - `distance > SAFE_DISTANCE_KM` → **Safe**  
   - Exposes both the **overall risk label** and **minimum separation value** to the UI.  

5. **Visualization & Dashboard Layer (Streamlit + Plotly)**  

   - **3D Orbit Visualization**  
     - Uses Plotly `Scatter3d` to plot each satellite’s trajectory in (x, y, z) km.  
     - Highlights the primary satellite in **red** with a thicker line.  
     - Plots debris orbits in **blue** with thinner lines for visual contrast.  

   - **Debris Distance Distribution (Histogram “Heatmap”)**  
     - Builds a histogram over `distance_km` for all primary–debris pairs and timesteps.  
     - Uses the histogram bin centers as “distance bins” and counts as “density”.  
     - Renders as a bar chart to show how often debris is near or far from the primary orbit.  

   - **Close-Approach Timeline**  
     - Selects the closest few debris objects (by minimum distance).  
     - Plots **distance vs. time_index** for each of these objects using Plotly line charts.  
     - Makes it easy to identify at which time intervals the primary satellite experiences the smallest separations.  

   - **Risk Summary & Raw Data**  
     - Displays a **metric card** with:  
       - Overall risk label (Safe / Low Risk / High Risk).  
       - Minimum distance in kilometers.  
     - Shows the primary satellite name and number of debris objects used.  
     - Provides an expandable table with a preview of raw close-approach records for deeper inspection.  

6. **Configuration & Utilities Layer**  

   - **`config.py`** centralizes:  
     - TLE URLs (primary and backup).  
     - Prediction horizon in hours.  
     - Time step in minutes.  
     - Distance thresholds for each risk level.  
     - Fallback TLE text sample.  
   - Helper utilities handle:  
     - Caching TLE text locally for faster repeated runs.  
     - Sampling a manageable subset of satellites for laptop performance.  
     - Defensive checks (e.g., handling missing data, NaNs, or malformed lines).  

***

## 🧠 Analytical Approach  

- **Orbit Modeling**  
  - Uses **Skyfield** with SGP4 propagation to interpret TLEs and compute satellite positions in an Earth-centered inertial reference frame.  
  - Positions are sampled at discrete, regular intervals over a future time window, forming a time‑series for each object.  

- **Conjunction Estimation**  
  - Approximates conjunction risk with **radial separation**: straight-line distance between primary and debris objects.  
  - The smaller the minimum distance across the prediction window, the higher the potential risk.  
  - Uses configurable thresholds to trade off sensitivity vs. false alerts.  

- **Robustness Considerations**  
  - Filters out NaN or non‑finite distances before computing histograms or min values.  
  - Uses an offline TLE sample so the system remains demonstrable even with no internet connectivity.  
  - Wraps TLE parsing and satellite creation in try/except blocks to skip invalid entries without breaking the entire pipeline.  

***

## ⚙️ Tools & Technologies  

- **Language & Core Libraries**  
  - 🐍 **Python 3.x** – main programming language.  
  - 🛰️ **Skyfield** – satellite orbit propagation and TLE handling.  
  - 🔢 **NumPy** – vectorized math and distance computations.  
  - 🧮 **Pandas** – table‑based storage and analysis of orbit and distance data.  

- **Visualization & Dashboard**  
  - 🖥️ **Streamlit** – lightweight web app framework for building interactive dashboards directly from Python scripts.  
  - 📊 **Plotly** – interactive plotting library used for:  
    - 3D orbit trajectories.  
    - Distance histograms / debris density plots.  
    - Close‑approach timelines.  

- **Networking & Utilities**  
  - 🌐 **Requests** – retrieves TLE text from online Celestrak endpoints.  
  - 📁 **Virtualenv / venv** – isolates dependencies for reproducible environments.  

- **Version Control & Collaboration**  
  - 🗂️ **Git** – local version control.  
  - ☁️ **GitHub** – remote repository hosting, issue tracking, and collaboration.  

***

## 📊 Capabilities & Example Outputs  

- **Interactive risk summary** for a chosen primary satellite, including minimum separation distance and qualitative risk label.  
- **3D orbit visualization** that allows rotation, zoom, and inspection of relative orbit geometry in the browser.  
- **Debris distance distribution** charts that reveal how “crowded” the environment is near the primary orbit over the prediction window.  
- **Close‑approach timeline plots** showing when, during the next 24 hours, the primary experiences its closest passes with specific debris objects.  

***

## 🔭 Future Scope  

- Integrate **probability-of-collision (Pc)** calculations using covariance data when available, moving beyond simple threshold-based distances.  
- Add **ground-track maps** and altitude‑vs‑time visualizations to complement the current ECI 3D plots.  
- Support **multiple primaries** and full‑constellation analysis against large debris catalogs.  
- Introduce **machine learning models** to learn typical distance patterns and highlight unusual conjunction behavior or long‑term risk trends.  
- Package the system as a **Docker image** and/or Python library for easier deployment in educational labs, workshops, and small mission‑analysis teams.  

***

## 🚧 Current Status  

- Core modules for TLE loading, orbit propagation, distance computation, and risk classification are **implemented and running on a local laptop**.  
- Streamlit dashboard with 3D orbit plot, debris distance histogram, and close‑approach timeline is **fully functional**.  
- GitHub repository initialized; next steps include adding sample datasets, notebook-style tutorials, and more advanced analytical features.
