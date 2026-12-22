"""Plans cotés (1 page par pièce, échelle 1:1) pour l'imprimeur et pour vérifier les dimensions."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import *; from canvas import Cv; import boxes as BX
NOMS = {'couvercle': 'Couvercle', 'fond': 'Fond', 'fourreau': 'Fourreau'}
def tx(cv, s, pt, x, y, a='l', f='tenor-sans', col='bordeaux', rot=0):
    t, w = text(f, s, pt, .02, a); cv.fill(tr(t, mul(T(x, y), R(rot))), col); return w
def dim(cv, a, b, off, label, vert=False):
    """Cote horizontale (a, b = (x, y)) ou verticale, décalée de off."""
    (x0, y0), (x1, y1) = a, b
    if vert: x = x0+off; L = [((x0, y0), (x+2, y0)), ((x1, y1), (x+2, y1)), ((x, y0), (x, y1))]; e = [(x, y0), (x, y1)]
    else: y = y0+off; L = [((x0, y0), (x0, y+2)), ((x1, y1), (x1, y+2)), ((x0, y), (x1, y))]; e = [(x0, y), (x1, y)]
    for p, q in L: cv.stroke(poly([p, q], False), 'bordeaux+', .18)
    for p in e: cv.fill(circle(*p, .9), 'bordeaux')
    if vert: tx(cv, label, 9, x-1.6, (y0+y1)/2, 'm', rot=90)
    else: tx(cv, label, 9, (x0+x1)/2, y+1.6, 'm')
def main(out, dest):
    cv = None
    for bid, part, nom, fc, fl in BX.items():
        x0, y0, x1, y1 = fl['box']; m = 34; hd = 34; w, h = max(x1-x0+2*m, 330), y1-y0+2*m+hd
        if cv is None: cv = Cv(dest, w, h, 'show')
        else: cv.page(w, h)
        tx(cv, f'{nom} — {NOMS[part]}', 26, 16, h-20, f='italiana')
        b = next((b for b in BX.BOXES if b['id'] == bid), None)
        inn = ' × '.join(str(v) for v in b['inn']) if b else '200 × 200 × 50'
        tx(cv, (f'Intérieur utile {inn} mm' if b else f'Pour boîte du commerce {inn} mm')+f'  ·  feuille à plat {x1-x0:.0f} × {y1-y0:.0f} mm  ·  carton 350 g, fond perdu 3 mm', 10, 16, h-28)
        ox, oy = (w-(x1-x0))/2-x0, m-y0; cv.push(T(ox, oy))
        cv.push(T(-10+x0, -10+y0)); BX.draw_sheet(cv, fl, fc); cv.pop()
        if part == 'fourreau':
            H, L, D = BX.SL['H'], BX.SL['L'], BX.SL['D']; xs = [0, H, H+L, 2*H+L, 2*H+2*L]
            for a, z in zip(xs, xs[1:]): dim(cv, (a, 0), (z, 0), -11, f'{z-a:.0f}')
            dim(cv, (x0, 0), (x0, D), -9, f'{D}', True)
        else:
            L, W, H = BX.dims(b)['lid' if part == 'couvercle' else 'base']
            dim(cv, (0, y0), (L, y0), -11, f'{L:.0f}'); dim(cv, (L, y0), (L+H, y0), -11, f'{H:.0f}')
            dim(cv, (x0, 0), (x0, W), -9, f'{W:.0f}', True); dim(cv, (x0, W), (x0, W+H), -9, f'{H:.0f}', True)
        cv.pop()
        lx = 16; ly = 9
        for col, s in ((None, 'Découpe'), ('v', 'Rainage (pli)'), ('o', 'Dorure à chaud')):
            if col == 'o': cv.stroke(poly([(lx, ly+1.2), (lx+12, ly+1.2)], False), 'or', 1)
            else: cv.tech(poly([(lx, ly+1.2), (lx+12, ly+1.2)], False), 'Crease' if col else 'CutContour', .5, [3, 2] if col else None)
            lx += 15+tx(cv, s, 9, lx+15, ly)+8
    cv.save()
main(sys.argv[1], sys.argv[2])
