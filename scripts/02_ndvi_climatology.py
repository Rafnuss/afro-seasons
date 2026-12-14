"""Convert the GIBS NDVI images back to NDVI values with the colour legend and average them per 16-day period."""
import re, glob, os, numpy as np
from PIL import Image
from config import WORK
D=str(WORK/"gibs")
lut=np.full(256**3, np.nan, np.float32)
for m in re.finditer(r'rgb="(\d+),(\d+),(\d+)" transparent="(\w+)" sourceValue="\[([-\d]+),([-\d]+)\)"', open(f'{D}/cmap.xml').read()):
    r,g,b=map(int,m.group(1,2,3)); lo,hi=int(m.group(5)),int(m.group(6))
    if m.group(4)=='false': lut[(r<<16)|(g<<8)|b]=(lo+hi)/2/1e4
files=sorted(glob.glob(f'{D}/png/*.png'))
H,W=1184,1152
s=np.zeros((23,H,W),np.float64); n=np.zeros((23,H,W),np.int16); unk=0
for f in files:
    d=os.path.basename(f)[:10]; y,mo,da=map(int,d.split('-'))
    import datetime as dt; k=(dt.date(y,mo,da)-dt.date(y,1,1)).days//16
    a=np.array(Image.open(f).convert('RGBA')).astype(np.uint32)
    code=(a[...,0]<<16)|(a[...,1]<<8)|a[...,2]
    v=lut[code]; v[a[...,3]==0]=np.nan
    unk+=np.sum(np.isnan(v)&(a[...,3]>0))
    ok=~np.isnan(v); s[k][ok]+=v[ok]; n[k]+=ok
clim=np.where(n>0, s/np.maximum(n,1), np.nan).astype(np.float32)
print('unmatched opaque px:',unk,'frames:',len(files),'min n over land:',np.percentile(n[n>0],[1,50]))
np.save(f'{D}/clim.npy',clim); np.save(f'{D}/count.npy',n)
print(np.nanpercentile(clim,[1,50,99]))
