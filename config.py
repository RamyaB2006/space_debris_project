# config.py
"""
Global configuration for the Space Debris Collision Prediction System.

All tweakable constants live here.
"""

# Celestrak TLE URLs.[web:8][web:73]
TLE_URL_PRIMARY = "https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=tle"
TLE_URL_BACKUP = "https://celestrak.org/NORAD/elements/stations.txt"

# Time horizon for orbit propagation (hours)
PREDICTION_HOURS = 24

# Time step in minutes (smaller = more accurate, slower)
TIME_STEP_MINUTES = 10

# Distance thresholds in kilometers
SAFE_DISTANCE_KM = 50.0
LOW_RISK_DISTANCE_KM = 10.0
HIGH_RISK_DISTANCE_KM = 1.0

# Max number of objects per run (for performance)
MAX_OBJECTS = 20

# Built‑in fallback TLE data so the app always works even without internet.[web:8][web:73]
FALLBACK_TLE_TEXT = """ISS (ZARYA)
1 25544U 98067A   24348.51097222  .00016717  00000+0  10270-3 0  9003
2 25544  51.6410  35.8540 0004065 119.2740  67.7250 15.50000000    18
DUMMY-DEBRIS-1
1 40930U 15052A   24348.51097222  .00000023  00000+0  25928-4 0  9992
2 40930  97.4400 100.0000 0015000 250.0000 110.0000 15.20000000    99
DUMMY-DEBRIS-2
1 40294U 14061A   24348.51097222  .00000011  00000+0  12000-4 0  9990
2 40294  97.2000 200.0000 0012000 150.0000 210.0000 15.00000000    88
"""
