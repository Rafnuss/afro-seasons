"""Optional: render one frame per day of the NDVI climatology (for an MP4/GIF made with ffmpeg)."""
import numpy as np, datetime as dt, os, subprocess
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import cartopy.crs as ccrs, cartopy.feature as cf, cartopy.io.shapereader as shp
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy.interpolate import CubicSpline

from config import WORK
D=str(WORK/'gibs')
OUT=D+'/frames'; os.makedirs(OUT,exist_ok=True)
clim=np.load(D+'/clim.npy')          # (23,H,W), period k starts DOY 16k+1
K,H,W=clim.shape
lon0,lat1,res=-19,38,0.0625
extent=[lon0,lon0+W*res,lat1-H*res,lat1]

# fill missing periods per pixel by periodic linear interpolation
valid=np.isfinite(clim); anyv=valid.any(0)
t=np.arange(K)*16+8.0
if (~valid & anyv).any():
    idx=np.where((~valid & anyv).any(0))
    for i,j in zip(*idx):
        v=clim[:,i,j]; m=np.isfinite(v)
        clim[~m,i,j]=np.interp(t[~m],t[m],v[m],period=365)

# Africa mask from Natural Earth
recs=shp.Reader(shp.natural_earth('50m','cultural','admin_0_countries')).records()
afr=[r.geometry for r in recs if r.attributes.get('CONTINENT')=='Africa']
africa=rasterize(afr,out_shape=(H,W),transform=from_origin(lon0,lat1,res,res)).astype(bool)

# periodic cubic spline in time
tt=np.r_[t,t[0]+365]
data=np.where(anyv,clim,0).reshape(K,-1)
cs=CubicSpline(tt,np.vstack([data,data[:1]]),bc_type='periodic',axis=0)

cmap=LinearSegmentedColormap.from_list('ndvi',['#7a5230','#b8925a','#e3d08c','#c2df7c','#7fbf4d','#2e8b3a','#0b5a2a','#03331a'])
cmap.set_bad((0,0,0,0))
bg='#101418'
fig=plt.figure(figsize=(10.8,10.8),dpi=100,facecolor=bg)
ax=fig.add_axes([0.03,0.1,0.94,0.88],projection=ccrs.PlateCarree(),facecolor=bg)
ax.set_extent([-19,53,-36,38],ccrs.PlateCarree())
ax.add_feature(cf.LAND.with_scale('50m'),facecolor='#2a2f35',edgecolor='none',zorder=0)
im=ax.imshow(np.zeros((H,W)),extent=extent,origin='upper',transform=ccrs.PlateCarree(),
             cmap=cmap,vmin=0,vmax=0.9,interpolation='bilinear',zorder=1)
ax.add_feature(cf.LAKES.with_scale('50m'),facecolor=bg,edgecolor=(1,1,1,0.4),linewidth=0.3,zorder=2)
ax.add_feature(cf.BORDERS.with_scale('50m'),edgecolor=(1,1,1,0.25),linewidth=0.4,zorder=2)
ax.add_feature(cf.COASTLINE.with_scale('50m'),edgecolor=(1,1,1,0.55),linewidth=0.5,zorder=2)
for s in ax.spines.values(): s.set_visible(False)
dlabel=fig.text(0.07,0.52,'',color='w',fontsize=30,weight='bold',ha='left')
# colorbar
cax=fig.add_axes([0.07,0.2,0.025,0.25])
cb=fig.colorbar(im,cax=cax); cb.outline.set_visible(False)
cb.ax.tick_params(colors='#c8d0d8',labelsize=10,length=0); cb.set_label('NDVI',color='#c8d0d8',fontsize=11)
# timeline
tax=fig.add_axes([0.07,0.055,0.86,0.03],facecolor=bg)
tax.set_xlim(0,365); tax.set_ylim(0,1); tax.axis('off')
starts=[dt.date(2025,m,1).timetuple().tm_yday-1 for m in range(1,13)]+[365]
names='JFMAMJJASOND'
for m in range(12):
    tax.axvline(starts[m],color='#555',lw=0.8)
    tax.text((starts[m]+starts[m+1])/2,0.5,dt.date(2025,m+1,1).strftime('%b'),color='#aab',ha='center',va='center',fontsize=11)
from matplotlib.patches import Rectangle
prog=tax.add_patch(Rectangle((0,0),0,1,color='#7fbf4d',alpha=0.35,lw=0))
marker=tax.axvline(0,color='w',lw=2)
fig.text(0.95,0.015,'Data: NASA MODIS MOD13 via GIBS',color='#6a737c',fontsize=9,ha='right')

for d in range(365):
    x=d+0.5
    v=cs(x).reshape(H,W)
    v=np.where(africa&anyv,v,np.nan)
    im.set_data(v)
    dlabel.set_text((dt.date(2025,1,1)+dt.timedelta(days=d)).strftime('%-d %B'))
    prog.set_width(x)
    marker.set_xdata([x,x])
    fig.savefig(f'{OUT}/f{d:03d}.png',facecolor=bg)
print('frames done')
