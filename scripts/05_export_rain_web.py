"""Write the rainfall climatology as 8-bit PNGs (1 + sqrt(mm/day, max 25)*50, 0 = no data), using the NDVI land mask."""
import numpy as np, json, os
from PIL import Image
from config import WORK, DATA
OUT=str(DATA)
r=np.load(WORK/'chirps'/'rain_clim.npy')   # (36,H,W) mm/day
mask=np.array(Image.open(OUT+'/p00.png'))>0   # same Africa/lake mask as NDVI
q=np.where(mask[None]&np.isfinite(r),1+np.round(np.sqrt(np.clip(np.nan_to_num(r),0,25))*50),0).astype(np.uint8)
print('masked px w/o rain:',int((mask&~np.isfinite(r).all(0)).sum()))
for k in range(36): Image.fromarray(q[k],'L').save(f'{OUT}/r{k:02d}.png',optimize=True)
m=json.load(open(OUT+'/meta.json')); m['rsizes']=[os.path.getsize(f'{OUT}/r{k:02d}.png') for k in range(36)]
json.dump(m,open(OUT+'/meta.json','w')); print('rain MB',sum(m['rsizes'])/1e6)
