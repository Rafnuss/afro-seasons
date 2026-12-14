"""Download CHIRPS v2.0 Africa dekadal rainfall, 2001-2025, resample to the map grid and average per dekad (mm/day)."""
import os, gzip, urllib.request, numpy as np, calendar, threading
from concurrent.futures import ThreadPoolExecutor
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from config import WORK, YEARS
D=str(WORK/'chirps'); os.makedirs(D,exist_ok=True)
URL='https://data.chc.ucsb.edu/products/CHIRPS/v2.0/africa_dekad/tifs/'
H,W=1184,1152; dst_tr=from_origin(-19,38,0.0625,0.0625)
S=np.zeros((36,H,W)); C=np.zeros((36,H,W),np.int16); lock=threading.Lock(); done=[0]
def job(name):
    _,_,y,m,d=name.split('.')[:5]; y,m,d=int(y),int(m),int(d)
    ndays=10 if d<3 else calendar.monthrange(y,m)[1]-20
    p=f'{D}/{name[:-3]}'
    for attempt in range(4):
        try:
            with urllib.request.urlopen(URL+name,timeout=120) as r: raw=gzip.decompress(r.read())
            break
        except Exception as e:
            if attempt==3: print('FAIL',name,e,flush=True); return
    open(p,'wb').write(raw)
    with rasterio.open(p) as src:
        a=src.read(1).astype(np.float32); a[a<0]=np.nan
        out=np.full((H,W),np.nan,np.float32)
        reproject(a,out,src_transform=src.transform,src_crs='EPSG:4326',dst_transform=dst_tr,dst_crs='EPSG:4326',
                  src_nodata=np.nan,dst_nodata=np.nan,resampling=Resampling.average)
    os.remove(p)
    k=(m-1)*3+d-1; ok=np.isfinite(out)
    with lock:
        S[k][ok]+=out[ok]/ndays; C[k]+=ok; done[0]+=1
        if done[0]%50==0: print('done',done[0],flush=True)
names=[f'chirps-v2.0.{y}.{m:02d}.{d}.tif.gz' for y in YEARS for m in range(1,13) for d in (1,2,3)]
with ThreadPoolExecutor(8) as ex: list(ex.map(job,names))
clim=np.where(C>0,S/np.maximum(C,1),np.nan).astype(np.float32)
np.save(f'{D}/rain_clim.npy',clim); np.save(f'{D}/rain_count.npy',C)
print('FINISHED', done[0], np.nanpercentile(clim,[50,99,100]))
