# Data pipeline

These scripts rebuild everything in `../data/` from the original sources. Run them from this folder, in order.

```bash
pip install -r requirements.txt
python 01_download_ndvi.py        # MODIS NDVI images from NASA GIBS (575 PNGs, ~1 GB)
python 02_ndvi_climatology.py     # PNG colours -> NDVI, mean per 16-day period
python 03_rain_climatology.py     # CHIRPS dekadal rainfall (900 files), mean per dekad
python 04_export_ndvi_web.py      # data/p00-p22.png, geo.json, meta.json
python 05_export_rain_web.py      # data/r00-r35.png
python 06_export_tracks.py        # data/tracks.json (public tracks only)
```

Downloads and intermediate arrays go to `../work/` (or `AFRO_WORK`); that folder is not part of the site.

## Settings

Set with environment variables (see `config.py`):

| Variable | Needed by | What it is |
|---|---|---|
| `AFRO_WORK` | 01–05 | Cache folder; default `../work` |
| `GLM_DATA` | 06 | Folder with the CSVs of the public [Master GeoLocator Data Package](https://doi.org/10.5281/zenodo.18187092) (`tags.csv`, `staps.csv`, `paths.csv`, `species.csv`, `datapackages.csv`) |
| `NGULIA_TAXONOMY` | 06, optional | `taxonomy.csv` of the [Ngulia ringing dataset](https://github.com/A-Rocha-Kenya/ngulia-dataset), to mark species ringed at Ngulia |

## Encoding

All layers share one grid: 0.0625°, longitude −19 to 53, latitude −36 to 38 (1152 × 1184 px). PNGs are 8-bit grayscale; 0 means no data (outside Africa or a lake).

- NDVI: `value = 1 + round(NDVI × 250)`
- Rainfall: `value = 1 + round(sqrt(min(mm/day, 25)) × 50)`

The app interpolates between periods with a periodic Catmull-Rom curve.

## Tracks

`06_export_tracks.py` keeps every track that enters Africa (south of 34°N) or passes within 300 km of Ngulia, interpolates the most likely position per stationary period to daily steps, and labels each track by flyway group: intra-African, North Africa only, or trans-Saharan western / central / eastern by the longitude where it crosses 15–30°N.

The script can also read a restricted copy of the Master (`06_export_tracks.py restricted`), which includes embargoed tracks marked with their embargo date. **Never publish that output.** `make_public_site.py` turns the private version of the page (with the embargo setting) into this public `index.html`.

## Other

`render_video_frames.py` renders one frame per day of the NDVI climatology for a video (combine with ffmpeg).
