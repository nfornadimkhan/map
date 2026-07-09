#!/usr/bin/env python3
"""Digitize page 4 Figure 1 from main.pdf into approximate GeoJSON cells.

The PDF stores the figure as a raster image, not as vector polygons. This script
uses manually chosen geographic control points, samples the printed 0.5 degree
grid, matches colours to the legend, and writes WGS84 GeoJSON polygons.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
IMAGE_PATH = ROOT / "page4_map_crop.png"
GEOJSON_PATH = ROOT / "page4_european_environmental_classes_approx.geojson"
PREVIEW_PATH = ROOT / "page4_digitized_preview.png"

# Manually selected control points from recognizable coastline/extreme points.
# Format: (longitude, latitude, image_x, image_y)
GCPS = [
    (-9.50, 36.90, 105, 1545),   # SW Portugal
    (-9.30, 38.70, 145, 1460),   # Lisbon coast
    (-8.00, 43.40, 170, 1320),   # NW Iberia
    (-5.00, 48.50, 290, 1045),   # Brittany
    (-4.50, 50.30, 315, 990),    # Cornwall
    (-10.20, 51.80, 165, 825),   # SW Ireland
    (-6.20, 55.00, 290, 760),    # N Ireland / W Scotland
    (-3.20, 58.70, 405, 675),    # N Scotland
    (5.30, 52.20, 645, 1020),    # Netherlands
    (9.70, 54.60, 760, 925),     # Denmark
    (14.50, 55.90, 900, 885),    # S Sweden
    (18.00, 59.30, 960, 735),    # Stockholm area
    (24.90, 60.20, 1115, 705),   # S Finland
    (25.50, 69.70, 1040, 135),   # N Norway/Finland
    (10.50, 63.50, 825, 510),    # Central Norway
    (2.30, 41.40, 480, 1400),    # NE Spain
    (7.50, 43.70, 610, 1345),    # SE France / Liguria
    (12.50, 42.00, 760, 1460),   # Central Italy
    (18.50, 40.20, 920, 1540),   # SE Italy
    (23.70, 38.00, 1120, 1580),  # Greece
    (25.00, 35.20, 1270, 1720),  # Crete
    (29.00, 41.00, 1240, 1505),  # NW Turkey
    (37.50, 45.00, 1360, 1270),  # Black Sea north
    (40.00, 55.00, 1290, 940),   # W Russia
    (35.00, 60.00, 1240, 690),   # NW Russia
]

# Legend layout read from the printed figure.
LEGEND_ROWS = [
    [2, 7, 12, 18, 23, 28, 34, 40, 48, 55, 60],
    [3, 8, 13, 19, 24, 29, 35, 41, 50, 56, 61],
    [4, 9, 14, 20, 25, 30, 36, 45, 51, 57, 53],
    [5, 10, 15, 21, 26, 32, 38, 46, 52, 58],
    [6, 11, 16, 22, 27, 33, 39, 47, 54, 59],
]
LEGEND_X = [70, 185, 318, 448, 578, 710, 841, 971, 1102, 1233, 1364]
LEGEND_Y = [1863, 1934, 2004, 2075, 2146]


def design_matrix(lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """Second-order polynomial terms for lon/lat -> image pixels."""
    return np.column_stack(
        [
            np.ones_like(lon),
            lon,
            lat,
            lon * lat,
            lon * lon,
            lat * lat,
        ]
    )


def fit_transform() -> tuple[np.ndarray, np.ndarray]:
    gcps = np.array(GCPS, dtype=float)
    a = design_matrix(gcps[:, 0], gcps[:, 1])
    xcoef, *_ = np.linalg.lstsq(a, gcps[:, 2], rcond=None)
    ycoef, *_ = np.linalg.lstsq(a, gcps[:, 3], rcond=None)
    return xcoef, ycoef


def project(lon: float, lat: float, xcoef: np.ndarray, ycoef: np.ndarray) -> tuple[float, float]:
    a = design_matrix(np.array([lon]), np.array([lat]))[0]
    return float(a @ xcoef), float(a @ ycoef)


def sample_rgb(arr: np.ndarray, x: float, y: float, radius: int = 5) -> tuple[int, int, int]:
    xi, yi = int(round(x)), int(round(y))
    h, w = arr.shape[:2]
    x0, x1 = max(0, xi - radius), min(w, xi + radius + 1)
    y0, y1 = max(0, yi - radius), min(h, yi + radius + 1)
    pixels = arr[y0:y1, x0:x1].reshape(-1, 3)
    bright = pixels.mean(axis=1)
    saturation = pixels.max(axis=1) - pixels.min(axis=1)
    usable = pixels[(bright > 90) & (bright < 245) & (saturation > 8)]
    if len(usable) == 0:
        usable = pixels
    return tuple(int(v) for v in np.median(usable, axis=0))


def legend_colours(arr: np.ndarray) -> dict[int, np.ndarray]:
    colours: dict[int, np.ndarray] = {}
    for row_i, row in enumerate(LEGEND_ROWS):
        for col_i, class_id in enumerate(row):
            if col_i >= len(LEGEND_X):
                continue
            x, y = LEGEND_X[col_i], LEGEND_Y[row_i]
            colours[class_id] = np.array(sample_rgb(arr, x, y, radius=12), dtype=float)
    return colours


def nearest_class(rgb: tuple[int, int, int], colours: dict[int, np.ndarray]) -> tuple[int | None, float]:
    sample = np.array(rgb, dtype=float)
    saturation = float(sample.max() - sample.min())
    brightness = float(sample.mean())
    if saturation < 8 or brightness < 90 or brightness > 238:
        return None, 999.0
    distances = {
        class_id: float(np.linalg.norm(sample - colour))
        for class_id, colour in colours.items()
    }
    class_id, distance = min(distances.items(), key=lambda item: item[1])
    if sample.mean() > 238:
        return None, distance
    if distance > 80:
        return None, distance
    return class_id, distance


def cell_polygon(lon: float, lat: float) -> list[list[float]]:
    west, south = lon, lat
    east, north = lon + 0.5, lat + 0.5
    return [
        [west, south],
        [east, south],
        [east, north],
        [west, north],
        [west, south],
    ]


def main() -> None:
    image = Image.open(IMAGE_PATH).convert("RGB")
    arr = np.array(image)
    colours = legend_colours(arr)
    xcoef, ycoef = fit_transform()

    features = []
    preview = image.copy()
    draw = ImageDraw.Draw(preview, "RGBA")

    # The figure only covers the wider European window. The sampling range is
    # intentionally generous; white/ocean samples are discarded.
    for lon_i in range(-24, 90):  # -12.0 to 44.5
        lon = lon_i / 2
        for lat_i in range(68, 145):  # 34.0 to 72.0
            lat = lat_i / 2
            cx, cy = project(lon + 0.25, lat + 0.25, xcoef, ycoef)
            if not (0 <= cx < arr.shape[1] and 80 <= cy < 1800):
                continue
            if (cy < 150 and cx < 760) or cy > 1740 or cx > 1450:
                continue
            rgb = sample_rgb(arr, cx, cy)
            class_id, distance = nearest_class(rgb, colours)
            if class_id is None:
                continue

            corners = [
                project(lon, lat, xcoef, ycoef),
                project(lon + 0.5, lat, xcoef, ycoef),
                project(lon + 0.5, lat + 0.5, xcoef, ycoef),
                project(lon, lat + 0.5, xcoef, ycoef),
            ]
            draw.line(corners + [corners[0]], fill=(255, 0, 0, 110), width=1)

            confidence = max(0.0, min(1.0, 1.0 - distance / 80.0))
            features.append(
                {
                    "type": "Feature",
                    "properties": {
                        "class_id": class_id,
                        "sample_rgb": list(rgb),
                        "colour_distance": round(distance, 2),
                        "confidence": round(confidence, 3),
                        "source": "main.pdf page 4 Figure 1",
                        "method": "approximate raster georeference; 0.5 degree cell sampling",
                    },
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [cell_polygon(lon, lat)],
                    },
                }
            )

    geojson = {
        "type": "FeatureCollection",
        "name": "page4_european_environmental_classes_approx",
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"},
        },
        "metadata": {
            "warning": "Approximate digitization from a printed raster figure, not authoritative source GIS.",
            "cell_size_degrees": 0.5,
            "control_points": [
                {"lon": lon, "lat": lat, "x": x, "y": y}
                for lon, lat, x, y in GCPS
            ],
        },
        "features": features,
    }
    GEOJSON_PATH.write_text(json.dumps(geojson, indent=2), encoding="utf-8")
    preview.save(PREVIEW_PATH)
    print(f"features={len(features)}")
    print(GEOJSON_PATH)
    print(PREVIEW_PATH)


if __name__ == "__main__":
    main()
