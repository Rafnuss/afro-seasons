"""Write the NDVI climatology as 8-bit PNGs (1 + NDVI*250, 0 = no data; Africa only, lakes masked), plus borders (geo.json) and grid (meta.json)."""
import numpy as np, json
from PIL import Image
import cartopy.io.shapereader as shp
from shapely.geometry import box, mapping
from shapely.ops import unary_union
from rasterio.features import rasterize
from rasterio.transform import from_origin
import os
from config import WORK, DATA
DATA.mkdir(exist_ok=True)
clim=np.load(WORK/'gibs'/'clim.npy'); K,H,W=clim.shape
lon0,lat1,res=-19,38,0.0625
tr=from_origin(lon0,lat1,res,res)
valid=np.isfinite(clim); anyv=valid.any(0); t=np.arange(K)*16+8.0
for i,j in zip(*np.where((~valid&anyv).any(0))):
    v=clim[:,i,j]; m=np.isfinite(v); clim[~m,i,j]=np.interp(t[~m],t[m],v[m],period=365)
recs=list(shp.Reader(shp.natural_earth('50m','cultural','admin_0_countries')).records())
afr=[r.geometry for r in recs if r.attributes.get('CONTINENT')=='Africa']
lakes=[g for g in shp.Reader(shp.natural_earth('50m','physical','lakes')).geometries()]
mask=rasterize(afr,out_shape=(H,W),transform=tr).astype(bool)&anyv
mask&=~rasterize(lakes,out_shape=(H,W),transform=tr).astype(bool)
q=np.where(mask[None],1+np.round(np.clip(clim,0,1)*250),0).astype(np.uint8)
for k in range(K): Image.fromarray(q[k],'L').save(DATA/f'p{k:02d}.png',optimize=True)
bb=box(-19,-36,53,38)
def gj(geoms,tol,clip=bb,nd=3):
    feats=[]
    for g in geoms:
        g=g.intersection(clip).simplify(tol,preserve_topology=True)
        if g.is_empty: continue
        m=json.loads(json.dumps(mapping(g)),parse_float=lambda x: round(float(x),nd))
        feats.append({'type':'Feature','properties':{},'geometry':m})
    return {'type':'FeatureCollection','features':feats}
bbo=box(-30,-40,100,75)   # wider frame for the grey neighbouring land
other=[r.geometry for r in recs if r.attributes.get('CONTINENT')!='Africa' and r.geometry.intersects(bbo)]
out={'africa':gj(afr,0.02),'other':gj(other,0.05,bbo,2),'lakes':gj([l for l in lakes if l.intersects(bb)],0.02)}
json.dump(out,open(DATA/'geo.json','w'),separators=(',',':'))
m=json.load(open(DATA/'meta.json')) if (DATA/'meta.json').exists() else {}
m.update({'lon0':lon0,'lat1':lat1,'res':res,'W':W,'H':H,'K':K,'scale':250,'sizes':[os.path.getsize(DATA/f'p{k:02d}.png') for k in range(K)]})
json.dump(m,open(DATA/'meta.json','w'))
print('ok')
