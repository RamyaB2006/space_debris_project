# core/tle_loader.py
"""
Download and parse TLE data into Skyfield EarthSatellite objects.[web:8][web:10][web:73]
"""

from typing import Dict, Tuple
import os
import requests
from skyfield.api import Loader, EarthSatellite

from config import TLE_URL_PRIMARY, TLE_URL_BACKUP, FALLBACK_TLE_TEXT

load = Loader("skyfield_data")


def _try_download(url: str) -> str:
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return response.text


def download_tle_text() -> str:
    """
    Try primary Celestrak URL, then backup; if both fail, raise.[web:8][web:73]
    """
    try:
        return _try_download(TLE_URL_PRIMARY)
    except Exception:
        pass

    try:
        return _try_download(TLE_URL_BACKUP)
    except Exception as e:
        raise RuntimeError(f"Failed to download TLE data: {e}") from e


def parse_tle_text(tle_text: str) -> Dict[str, Tuple[str, str]]:
    """
    Parse 3‑line TLE blocks (name, line1, line2) into a dict.

    Skips malformed entries.[web:73][web:75]
    """
    if not tle_text:
        return {}

    lines = [line.strip() for line in tle_text.splitlines() if line.strip()]
    tle_dict: Dict[str, Tuple[str, str]] = {}

    for i in range(0, len(lines), 3):
        if i + 2 >= len(lines):
            break

        name = lines[i]
        line1 = lines[i + 1]
        line2 = lines[i + 2]

        if not line1.startswith("1 ") or not line2.startswith("2 "):
            continue

        tle_dict[name] = (line1, line2)

    return tle_dict


def get_satellites_from_tle(
    tle_dict: Dict[str, Tuple[str, str]]
) -> Dict[str, EarthSatellite]:
    """
    Convert parsed TLEs into EarthSatellite objects.[web:8][web:10]
    """
    ts = load.timescale()
    satellites: Dict[str, EarthSatellite] = {}

    for name, (line1, line2) in tle_dict.items():
        try:
            sat = EarthSatellite(line1, line2, name, ts)
            satellites[name] = sat
        except Exception:
            continue

    return satellites


def load_tle_satellites(use_cache: bool = True) -> Dict[str, EarthSatellite]:
    """
    Load satellites with caching, network fallback, and built‑in sample.

    Always returns a dict (possibly small but never None).[web:45][web:50]
    """
    cache_path = os.path.join("data", "tle_cache.txt")
    os.makedirs("data", exist_ok=True)

    tle_text = ""

    if use_cache and os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                tle_text = f.read()
        except Exception:
            tle_text = ""

    if not tle_text:
        try:
            tle_text = download_tle_text()
            with open(cache_path, "w", encoding="utf-8") as f:
                f.write(tle_text)
        except Exception:
            tle_text = FALLBACK_TLE_TEXT

    tle_dict = parse_tle_text(tle_text)
    satellites = get_satellites_from_tle(tle_dict)

    if not satellites:
        tle_dict = parse_tle_text(FALLBACK_TLE_TEXT)
        satellites = get_satellites_from_tle(tle_dict)

    return satellites or {}
