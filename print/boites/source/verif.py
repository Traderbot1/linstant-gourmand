"""Contrôles d'impression : séparations, encrage, dorure, géométrie des patrons."""
import glob, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from shapely.geometry import Polygon, LineString
import boxes as BX
Image.MAX_IMAGE_PIXELS = None
out = sys.argv[1]
def seps(pdf, dpi=150):
    t = tempfile.mkdtemp(); subprocess.run(['gs', '-q', '-o', t+'/s-%d.tif', '-sDEVICE=tiffsep', f'-r{dpi}', pdf], check=True)
    return {(os.path.basename(f).split('(')[1].rstrip(').tif') if '(' in f else 'composite'): f for f in glob.glob(t+'/*')}
ok = True
def chk(c, m):
    global ok; ok &= bool(c); print(('  ok  ' if c else '  !!  ')+m)
geo = {f'{i}/{p}': (f, fl) for i, p, n, f, fl in BX.items()}
for pdf in sorted(glob.glob(out+'/*/*-impression.pdf')):
    k = os.path.relpath(pdf, out).replace('-impression.pdf', ''); print(k); s = seps(pdf); names = set(s)-{'composite'}
    inks = {n: np.asarray(Image.open(f).convert('L')).astype(float) for n, f in s.items() if n != 'composite'}
    chk({'Cyan', 'Magenta', 'Yellow', 'Black', 'CutContour'} <= names, 'séparations : '+', '.join(sorted(names)))
    tac = sum((255-inks[n])/2.55 for n in ('Cyan', 'Magenta', 'Yellow', 'Black')); chk(tac.max() <= 300, f'encrage maxi {tac.max():.0f} %')
    r = subprocess.run(['pdffonts', pdf], capture_output=True, text=True).stdout.strip().splitlines(); chk(len(r) <= 2, 'aucun texte vivant (tout est vectorisé)')
    chk(len(subprocess.run(['pdfimages', '-list', pdf], capture_output=True, text=True).stdout.strip().splitlines()) <= 2, 'aucune image : 100 % vectoriel')
    if 'foil' in inks: a = (255-inks['foil'])/255; print(f'      dorure : {a.sum()*(25.4/150)**2/100:.1f} cm²')
    if k in geo:
        fc, fl = geo[k]; P = Polygon(fl['cut'][0]); chk(P.is_valid, f'contour fermé et sans croisement ({P.area/100:.0f} cm² de carton)')
        for h in fl['holes']: chk(P.contains(Polygon([q[0] if isinstance(q[0], tuple) else q for _, *q in h if q])), 'fente dans le carton')
        for a, z in fl['creases']: 
            if not P.buffer(.6).contains(LineString([a, z])): chk(False, f'rainage hors carton {a} {z}')
        from geom import ap
        for n, m in fl['place'].items():
            w, h, *_ = fc[n]; F = Polygon([ap(m, *c) for c in ((0, 0), (w, 0), (w, h), (0, h))]); chk(P.buffer(.1).contains(F), f'face « {n} » {w:.0f} × {h:.0f} mm dans le patron')
print('TOUT EST BON' if ok else 'PROBLÈME')
