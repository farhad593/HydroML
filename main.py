#!/usr/bin/env python3
import os
from datetime import datetime, timedelta

import numpy as np
import rasterio
from rasterio.transform import from_bounds
import pandas as pd

from sentinelhub import (
    SHConfig, BBox, CRS, MimeType,
    SentinelHubRequest, DataCollection
)
# ──────────────────────────────────────────────────────────────────────────────
# 0. CONFIGURATION
# ──────────────────────────────────────────────────────────────────────────────

# Load your credentials (from config file or env vars)
config = SHConfig()
config.instance_id  = "57fe2b85-3e22-41d3-b7e6-0b701e3d33f1"
config.sh_client_id = "9554c22a-b933-455d-845f-2c9962396d84"
config.sh_client_secret = "iZ6Ozy29fKs11jDsTAZxV2UTfr7rznkP"
if not config.instance_id or not config.sh_client_id or not config.sh_client_secret:
    raise ValueError("Missing Sentinel Hub credentials in SHConfig")


# AOI: Masuria bounding box (min_lon, min_lat, max_lon, max_lat)
aoi = BBox(bbox=[20.5, 53.0, 22.5, 54.0], crs=CRS.WGS84)

# Date range (inclusive)
START_DATE = "2018-01-01"
END_DATE   = "2024-12-31"
start_dt = datetime.fromisoformat(START_DATE)
end_dt   = datetime.fromisoformat(END_DATE)

# Output locations
OUT_TIF = "./ndwi_tiffs"
OUT_CSV = "./water_extent_timeseries.csv"
os.makedirs(OUT_TIF, exist_ok=True)

# ──────────────────────────────────────────────────────────────────────────────
# 1. NDWI Evalscript v3
# ──────────────────────────────────────────────────────────────────────────────

ndwi_evalscript = """
//VERSION=3
function setup() {
  return {
    input: [{ bands: ["B03","B08"], units: "REFLECTANCE" }],
    output: { bands: 1, sampleType: "FLOAT32" }
  };
}
function evaluatePixel(sample) {
  let ndwi = (sample.B03 - sample.B08) / (sample.B03 + sample.B08);
  return [ndwi];
}
"""

# ──────────────────────────────────────────────────────────────────────────────
# 2. Date iterator
# ──────────────────────────────────────────────────────────────────────────────

def daterange(start, end):
    cur = start
    while cur <= end:
        yield cur
        cur += timedelta(days=1)

# ──────────────────────────────────────────────────────────────────────────────
# 3. Main loop: fetch, save, compute water‐extent
# ──────────────────────────────────────────────────────────────────────────────

records = []
for single_date in daterange(start_dt, end_dt):
    date_str = single_date.strftime("%Y-%m-%d")
    print(f"Processing {date_str}…")

    # Build the Process API request
    request = SentinelHubRequest(
        evalscript  = ndwi_evalscript,
        input_data  = [SentinelHubRequest.input_data(
                          DataCollection.SENTINEL2_L2A,
                          time_interval=(date_str, date_str),
                          mosaicking_order="leastCC"
                      )],
        # use "default" to match the single-band output
        responses   = [SentinelHubRequest.output_response("default", MimeType.TIFF)],
        bbox        = aoi,
        size        = (512, 512),
        config      = config
    )

    # Execute and retrieve 2D NDWI array
    ndwi_data = request.get_data()[0]
    height, width = ndwi_data.shape

    # ──────────────────────────────────────────────────────────────────────────
    # Compute the affine transform from the AOI bounds & array size
    # ──────────────────────────────────────────────────────────────────────────
    minx, miny = aoi.lower_left
    maxx, maxy = aoi.upper_right
    transform = from_bounds(minx, miny, maxx, maxy, width, height)

    # Save as GeoTIFF
    out_path = os.path.join(OUT_TIF, f"NDWI_{date_str}.tif")
    with rasterio.open(
        out_path, "w",
        driver    = "GTiff",
        height    = height,
        width     = width,
        count     = 1,
        dtype     = rasterio.float32,
        crs       = aoi.crs.pyproj_crs(),
        transform = transform
    ) as dst:
        dst.write(ndwi_data, 1)

    # Compute water‐extent proxy (% of pixels where NDWI > 0.3)
    water_frac = np.count_nonzero(ndwi_data > 0.3) / ndwi_data.size
    records.append({"date": date_str, "water_fraction": water_frac})

# ──────────────────────────────────────────────────────────────────────────────
# 4. Write out CSV time series
# ──────────────────────────────────────────────────────────────────────────────

df = pd.DataFrame(records)
df.to_csv(OUT_CSV, index=False)
print(f"Saved water‐extent series to {OUT_CSV}")
