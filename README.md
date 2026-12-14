# Afro-Seasons

An interactive map of the average seasonal cycle of vegetation greenness (NDVI) and rainfall across Africa, played day by day, with the positions of birds tracked with geolocators on the same calendar day.

**Open the map:** https://raphaelnussbaumer.com/afro-seasons/

- Play the year (July to June) and switch between NDVI and rainfall.
- Click the map to drop pins and compare the yearly curves; the chart also shades how many tracked birds are near each pin.
- Filter birds by flyway group (intra-African, eastern, central or western trans-Saharan) or species in Settings.
- Four default pins follow the flyway of birds passing the Ngulia ringing station (Tsavo West, Kenya), from the Sudan–Ethiopia border to the Kalahari, with the evidence from tracks and literature.

## Data

| Layer | Source | Processing |
|---|---|---|
| NDVI | NASA MODIS Terra 16-day NDVI (MOD13) via [GIBS](https://www.earthdata.nasa.gov/engage/open-data-services-software/earthdata-developer-portal/gibs-api), 2001–2025 | Colours converted back to NDVI with the GIBS legend, averaged per 16-day period, 0.0625° grid |
| Rainfall | [CHIRPS v2.0](https://www.chc.ucsb.edu/data/chirps) Africa dekadal, 2001–2025 | Averaged per dekad as mm/day, resampled to the same grid |
| Bird tracks | Public [Master GeoLocator Data Package](https://doi.org/10.5281/zenodo.18187092) (CC BY 4.0) | Most likely position per stationary period, daily interpolation; only openly published tracks |
| Borders, lakes | [Natural Earth](https://www.naturalearthdata.com/) | — |

Each bird's popup links to its source data package; please cite those packages when using the tracks. Daily values are a smooth periodic curve through the period means. Geolocator positions carry errors of tens to a few hundred kilometres.

## Rebuilding the data

The scripts in [`scripts/`](scripts/) download the sources and rebuild everything in `data/`; see [scripts/README.md](scripts/README.md).

## Files

`index.html` is the whole app (Leaflet 1.9.4 from cdnjs). `data/` holds the NDVI (`p00–p22.png`) and rainfall (`r00–r35.png`) climatologies as lossless 8-bit PNGs, `meta.json` (grid), `geo.json` (borders) and `tracks.json` (bird positions).
