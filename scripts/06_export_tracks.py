"""Export GeoLocator tracks for the web map.

Usage: python 06_export_tracks.py [public|restricted] [OUT.json]

GLM_DATA must point to the Master GeoLocator Data Package CSVs (public by default).
Only the public export is meant for this site: never publish a restricted export.

Selection: every tag with a path that enters Africa (a position south of 34N
between 20W and 52E), plus any tag passing within 300 km of Ngulia.
Each segment carries:
  n  1 if the tag passes within 300 km of Ngulia
  f  flyway group of the tag: i = intra-African (never north of 20N), o = stays north of 22N (North Africa),
     e / c / w = trans-Saharan eastern / central / western (longitude where it
     crosses 15-30N, split at 25E and 5E), o = other
  e  embargo end date (restricted export only)
"""
import sys, json, os
import numpy as np, pandas as pd

from config import GLM_DATA, NGULIA_TAXONOMY, NGULIA as NG, DATA
MODE = sys.argv[1] if len(sys.argv) > 1 else 'public'
OUT = sys.argv[2] if len(sys.argv) > 2 else str(DATA / 'tracks.json')
if not GLM_DATA: sys.exit('Set GLM_DATA to the folder with the Master GeoLocator Data Package CSVs')
D = os.path.join(GLM_DATA, '')
if NGULIA_TAXONOMY:
    tx = pd.read_csv(NGULIA_TAXONOMY); ngsp = set(tx[tx.n_ring_events.fillna(0) > 0].scientific_name)
else:
    ngsp = set(); print('NGULIA_TAXONOMY not set: no species flagged as ringed at Ngulia')
t = pd.read_csv(D + 'tags.csv'); s = pd.read_csv(D + 'staps.csv', parse_dates=['start', 'end']); p = pd.read_csv(D + 'paths.csv')
sp = pd.read_csv(D + 'species.csv'); eng = dict(zip(sp.scientific_name_input, sp.English_name_AviList))
dp = pd.read_csv(D + 'datapackages.csv')
emb = dict(zip(dp.datapackage_id, dp.embargo.where(dp.access_status == 'embargoed')))
if MODE == 'public':
    t = t[~t.datapackage_id.map(lambda d: isinstance(emb.get(d), str))]

p = p[p.type != 'simulation'].copy(); p['rank'] = (p.type != 'most_likely').astype(int)
p = p.sort_values('rank').drop_duplicates(['tag_id', 'stap_id'])
def km(la, lo, a0=NG[0], o0=NG[1]):
    la, lo, a0, o0 = map(np.radians, (la, lo, a0, o0))
    h = np.sin((la - a0) / 2) ** 2 + np.cos(la) * np.cos(a0) * np.sin((lo - o0) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(h))
p['km'] = km(p.lat, p.lon)
g = p.groupby('tag_id')
near = g.km.min()
africa = p[(p.lat < 34) & (p.lon > -20) & (p.lon < 52)].tag_id.unique()
t = t[t.tag_id.isin(p.tag_id)]
sel = t[t.tag_id.isin(africa) | t.tag_id.isin(near[near < 300].index)]

def flyway(tag):
    q = p[p.tag_id == tag]
    if q.lat.max() < 20: return 'i'
    if q.lat.min() > 22: return 'o'
    band = q[(q.lat > 15) & (q.lat < 30)]
    lo = band.lon.median() if len(band) else q.lon.median()
    return 'e' if lo >= 25 else 'w' if lo < 5 else 'c'
fw = {tg: flyway(tg) for tg in sel.tag_id}

ents = []
species = sorted(sel.scientific_name.unique(), key=lambda x: -sum(sel.scientific_name == x))
for _, tg in sel.iterrows():
    st = s[s.tag_id == tg.tag_id].merge(p[p.tag_id == tg.tag_id][['stap_id', 'lat', 'lon']], on='stap_id').dropna(subset=['lat']).sort_values('start')
    if len(st) < 2: continue
    kt, kla, klo = [], [], []
    for _, r in st.iterrows():
        for tt in (r.start, r.end): kt.append(tt.timestamp()); kla.append(r.lat); klo.append(r.lon)
    kt = np.array(kt)
    t0 = pd.Timestamp(st.start.min()).normalize() + pd.Timedelta(hours=12)
    days = pd.date_range(t0, st.end.max(), freq='D')
    if len(days) < 2: continue
    ts = days.map(lambda x: x.timestamp()).values
    lat = np.interp(ts, kt, kla); lon = np.interp(ts, kt, np.unwrap(np.radians(klo)) * 180 / np.pi)
    for c in range(0, len(days), 365):
        sl = slice(c, c + 365); d0 = min(days[c].day_of_year - 1, 364)
        e = {'s': species.index(tg.scientific_name), 'id': tg.tag_id, 'y': int(days[c].year), 'd0': int(d0),
             'la': [round(v, 2) for v in lat[sl]], 'lo': [round(v, 2) for v in lon[sl]],
             'n': int(near.get(tg.tag_id, 1e9) < 300), 'f': fw[tg.tag_id], 'dp': tg.datapackage_id}
        if isinstance(emb.get(tg.datapackage_id), str): e['e'] = emb[tg.datapackage_id]
        ents.append(e)

def spinfo(x):
    q = sel[sel.scientific_name == x]
    fs = pd.Series([fw[i] for i in q.tag_id]).value_counts()
    return {'sci': x, 'en': eng.get(x, x), 'ng': x in ngsp, 'n': len(q), 'f': fs.index[0],
            'ne': int(q.datapackage_id.map(lambda d: isinstance(emb.get(d), str)).sum())}
out = {'restricted': MODE == 'restricted', 'ngulia': NG, 'species': [spinfo(x) for x in species], 'tracks': ents}
json.dump(out, open(OUT, 'w'), separators=(',', ':'))
print(MODE, len(sel), 'tags', len(ents), 'segments', round(os.path.getsize(OUT) / 1e3), 'KB')
print(pd.Series(list(fw.values())).value_counts().to_dict())
for x in out['species']: print(x['f'], x['n'], x['ne'], x['en'])
