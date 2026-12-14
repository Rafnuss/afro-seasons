"""Download MODIS Terra 16-day NDVI (MOD13) images for Africa from NASA GIBS, 2001-2025, and the colour legend."""
import datetime as dt, urllib.request
from concurrent.futures import ThreadPoolExecutor
from config import WORK, YEARS, W, H

out = WORK / 'gibs' / 'png'; out.mkdir(parents=True, exist_ok=True)
URL = ('https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0'
       f'&LAYERS=MODIS_Terra_L3_NDVI_16Day&STYLES=&CRS=EPSG:4326&BBOX=-36,-19,38,53&WIDTH={W}&HEIGHT={H}&FORMAT=image/png&TIME=')
urllib.request.urlretrieve('https://gibs.earthdata.nasa.gov/colormaps/v1.3/MODIS_L3_NDVI.xml', WORK / 'gibs' / 'cmap.xml')
dates = [dt.date(y, 1, 1) + dt.timedelta(days=16 * k) for y in YEARS for k in range(23)]

def get(d):
    f = out / f'{d.isoformat()}.png'
    if f.exists() and f.stat().st_size > 1000: return
    for _ in range(4):
        try: urllib.request.urlretrieve(URL + d.isoformat(), f); return
        except Exception as e: err = e
    print('failed', d, err)

with ThreadPoolExecutor(6) as ex: list(ex.map(get, dates))
print(len(list(out.glob('*.png'))), 'images in', out)
