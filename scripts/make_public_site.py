"""Build the public page from the private version of the app (which can show embargoed tracks): removes the embargo setting and notes, and sets the public title."""
import sys, re, os
# usage: python make_public_site.py PRIVATE_index.html OUT_index.html
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
s = re.sub(r" Embargoed tracks add [^.']*\.", "", s)
s = s.replace('      <label class="chk"><input type="checkbox" id="s_emb"> Include embargoed tracks (white ring)</label>\n', '')
s = s.replace('Restricted version of the <a href="https://doi.org/10.5281/zenodo.18187092">Master GeoLocator Data Package</a>',
              'Public <a href="https://doi.org/10.5281/zenodo.18187092">Master GeoLocator Data Package</a>')
a = s.index('<p><b>Embargoed tracks are included</b>'); b = s.index('</p>', a) + 4
s = s[:a] + '<p>Only openly published tracks are shown; tracks still under embargo are not included.</p>' + s[b:]
s = re.sub(r"fetch\('data/tracks\.json\?v=[^']*'", "fetch('data/tracks.json?v=1'", s)
s = s.replace('<title>Africa NDVI, rainfall and bird tracks</title>', '<title>Afro-Seasons: migratory birds and the seasonal cycle of Africa</title>')
s = s.replace('<h1>Africa NDVI, rainfall and bird tracks</h1>', '<h1>Afro-Seasons</h1>')
assert '<h1>Afro-Seasons</h1>' in s
assert 'Embargoed tracks add' not in s and 'id="s_emb"' not in s
open(dst, 'w').write(s)
print(dst, 'written')
