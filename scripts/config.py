"""Shared settings. Override with environment variables:
  AFRO_WORK        cache folder for downloads and intermediate arrays (default: ./work)
  GLM_DATA         folder with the Master GeoLocator Data Package CSVs (tags.csv, staps.csv, paths.csv,
                   species.csv, datapackages.csv), e.g. downloaded from https://doi.org/10.5281/zenodo.18187092
  NGULIA_TAXONOMY  optional: taxonomy.csv of the Ngulia ringing dataset (A-Rocha-Kenya/ngulia-dataset),
                   used to flag species ringed at Ngulia
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # repository root (the web app)
DATA = ROOT / 'data'                                # files served by the web app
WORK = Path(os.environ.get('AFRO_WORK', ROOT / 'work'))
GLM_DATA = os.environ.get('GLM_DATA')
NGULIA_TAXONOMY = os.environ.get('NGULIA_TAXONOMY')

# Grid shared by every layer: 0.0625 degree, lon -19..53, lat -36..38
LON0, LAT1, RES, W, H = -19, 38, 0.0625, 1152, 1184
NGULIA = (-3.0136, 38.2110)
YEARS = range(2001, 2026)
