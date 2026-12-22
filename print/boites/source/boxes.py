"""Boîtes L'instant Gourmand : dimensions, patrons de découpe et fichiers d'impression.
   python boxes.py <dossier de sortie>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import *; from canvas import Cv; import art
TH = .5         # carton 350 g/m² GC1
BLEED = 3
BOXES = [       # dimensions INTÉRIEURES utiles, en mm
    dict(id='1-coffret-16-pieces', nom='Coffret 16 pièces', inn=(200, 200, 50), lid=35, n=9, nb=10, msg='Savourez l’instant', pt=27),
    dict(id='2-coffret-9-pieces', nom='Coffret 9 pièces', inn=(150, 150, 50), lid=35, n=7, nb=8, msg='Savourez l’instant', pt=25),
    dict(id='3-box-bento-cake', nom='Box bento cake', inn=(160, 160, 100), lid=35, n=7, nb=8, msg='Petit gâteau, grand instant', pt=28),
]
def dims(b):
    l, w, h = b['inn']; Lb, Wb = l+2, w+2                 # fond : de rainage à rainage
    return dict(base=(Lb, Wb, h+1), lid=(Lb+3, Wb+3, b['lid']))  # couvercle : jeu de 1 mm par côté environ

# ── faces : nom → (largeur, hauteur, fond, dessin). Dessinées à l'endroit.
def faces_lid(b):
    L, W, H = dims(b)['lid']; s = art.lid_sides(L, H)
    f = {'dessus': (L, W, 'bordeaux', lambda cv, w, h: art.lid_top(cv, w, h, b['n']))}
    for k in ('avant', 'arriere', 'gauche', 'droite'): f[k] = (L if k in ('avant', 'arriere') else W, H, 'bordeaux', s[k])
    return f
def faces_base(b):
    L, W, H = dims(b)['base']; tall = H > 80
    hide = (H-b['lid']) if tall else b['lid']
    f = {'dessous': (L, W, 'creme', lambda cv, w, h: art.under(cv, w, h))}
    for k in ('avant', 'arriere', 'gauche', 'droite'):
        msg = b['msg'] if k in ('avant', 'arriere') else None
        if tall: fn = lambda cv, w, h, m=msg: art.base_wall_tall(cv, w, h, b['lid'], m, b['nb'], b['pt'])
        else: fn = lambda cv, w, h, m=msg: art.base_wall(cv, w, h, b['lid'], m, b['nb'], b['pt'])
        f[k] = (L if k in ('avant', 'arriere') else W, H, 'creme', fn)
    return f

# ── patrons à plat, face imprimée vers soi. Renvoie contour, rainages, ajours, zones de fond, placements des faces.
def flat_lid(b, hem=15, g=15):
    L, W, H = dims(b)['lid']; c = hem*.8+.5
    cut = [(0, 0), (0, -H), (c, -H-hem), (L-c, -H-hem), (L, -H), (L, 0), (L+1, -g), (L+H-3, -g), (L+H-.5, 0), (L+H, 0),
           (L+H+hem, c), (L+H+hem, W-c), (L+H, W), (L+H-.5, W), (L+H-3, W+g), (L+1, W+g), (L, W), (L, W+H), (L-c, W+H+hem), (c, W+H+hem),
           (0, W+H), (0, W), (-1, W+g), (-H+3, W+g), (-H+.5, W), (-H, W), (-H-hem, W-c), (-H-hem, c), (-H, 0), (-H+.5, 0), (-H+3, -g), (-1, -g)]
    cr = [((0, 0), (L, 0)), ((0, W), (L, W)), ((0, 0), (0, W)), ((L, 0), (L, W)), ((0, -H), (L, -H)), ((0, W+H), (L, W+H)), ((-H, 0), (-H, W)), ((L+H, 0), (L+H, W)),
          ((-H+.5, 0), (0, 0)), ((L, 0), (L+H-.5, 0)), ((-H+.5, W), (0, W)), ((L, W), (L+H-.5, W))]
    e = BLEED; o = H+hem+e
    bg = [rect(-e, -o, L+2*e, W+2*o), rect(-o, -2, L+2*o, W+4)]
    pl = {'dessus': I, 'avant': T(0, -H), 'arriere': mul(T(L, W+H), R(180)), 'droite': mul(T(L+H, 0), R(90)), 'gauche': mul(T(-H, W), R(-90))}
    return dict(cut=[cut], creases=cr, holes=[], bg=bg, col='bordeaux', place=pl, box=(-H-hem, -H-hem, L+H+hem, W+H+hem))
def flat_base(b, s=1.5, tab=30, td=7):
    L, W, H = dims(b)['base']; f = min(55, .3*W); q = 1.5; y1 = -(2*H+s-1)
    def tabs(sign):   # bord bas de la paroi intérieure, de gauche à droite
        P = []
        for cx in (L*.27, L*.73): P += [(cx-tab/2, y1), (cx-tab/2+2, y1-td), (cx+tab/2-2, y1-td), (cx+tab/2, y1)]
        return P
    front = [(0, 0), (0, -H-s), (q, -H-s-.5), (q, y1)] + tabs(1) + [(L-q, y1), (L-q, -H-s-.5), (L, -H-s), (L, 0)]
    right = [(L+1.2, -6), (L+2, -f), (L+H-9, -f), (L+H-2, -8), (L+H-1.2, 0), (L+H, 0), (L+H, W), (L+H-1.2, W), (L+H-2, W+8), (L+H-9, W+f), (L+2, W+f), (L+1.2, W+6)]
    back = [(L-x, W-y) for x, y in front]; left = [(L-x, W-y) for x, y in right]
    cut = front + right + back + left
    holes = [rect(cx-tab/2-.5, y, tab+1, 1.3) for cx in (L*.27, L*.73) for y in (1, W-2.3)]
    cr = [((0, 0), (L, 0)), ((0, W), (L, W)), ((0, 0), (0, W)), ((L, 0), (L, W))]
    for y in (-H, -H-s): cr += [((0, y), (L, y)), ((0, W-y), (L, W-y))]
    cr += [((-H+1.2, 0), (0, 0)), ((L, 0), (L+H-1.2, 0)), ((-H+1.2, W), (0, W)), ((L, W), (L+H-1.2, W))]
    e = BLEED; v = H+s+4   # l'encre s'arrête 4 mm après le pli : parois intérieures non imprimées (contact alimentaire)
    bg = [rect(-e, -v, L+2*e, W+2*v), rect(-H-e, -2, L+2*H+2*e, W+4)]
    pl = {'dessous': I, 'avant': mul(T(L, 0), R(180)), 'arriere': T(0, W), 'droite': mul(T(L, W), R(-90)), 'gauche': mul(T(0, 0), R(90))}
    return dict(cut=[cut], creases=cr, holes=holes, bg=bg, col='creme', place=pl, box=(-H, y1-td, L+H, W-y1+td))

SL = dict(id='4-fourreau-boite-standard', nom='Fourreau pour boîte 20 × 20 × 5', L=203, H=53, D=200, g=15)
def faces_sleeve():
    L, H, D = SL['L'], SL['H'], SL['D']; s = art.lid_sides(205, H)
    return {'dessus': (L, D, 'bordeaux', lambda cv, w, h: art.lid_top(cv, w, h, 9)), 'dessous': (L, D, 'creme', lambda cv, w, h: art.under(cv, w, h)),
            'gauche': (D, H, 'bordeaux', s['avant']), 'droite': (D, H, 'bordeaux', s['arriere'])}
def flat_sleeve():
    L, H, D, g = SL['L'], SL['H'], SL['D'], SL['g']; X = H+L+H+L
    cut = [(-g, 5), (0, 0), (X, 0), (X, D), (0, D), (-g, D-5)]; e = BLEED
    cr = [((x, 0), (x, D)) for x in (0, H, H+L, 2*H+L)]
    pl = {'gauche': mul(T(0, D), R(-90)), 'dessus': T(H, 0), 'droite': mul(T(2*H+L, 0), R(90)), 'dessous': T(2*H+L, 0)}
    return dict(cut=[cut], creases=cr, holes=[], bg=[rect(-2, -e, H+L+H+2, D+2*e)], bg2=(rect(2*H+L, -e, L+e, D+2*e), 'creme'), col='bordeaux', place=pl, box=(-g, 0, X, D))

def draw_sheet(cv, fl, faces, tech=True, margin=10):
    x0, y0, x1, y1 = fl['box']; cv.push(T(margin-x0, margin-y0))
    cut = cat(*[poly(p) for p in fl['cut']])
    for r in fl['bg']: cv.fill(r, fl['col'])
    if 'bg2' in fl: cv.fill(*fl['bg2'])
    for n, m in fl['place'].items():
        w, h, col, fn = faces[n]; cv.push(m); fn(cv, w, h); cv.pop()
    if tech:
        for a, z in fl['creases']: cv.tech(poly([a, z], False), 'Crease', .25, [3, 2])
        cv.tech(cut, 'CutContour', .25)
        for h in fl['holes']: cv.tech(h, 'CutContour', .25)
    cv.pop()
def page(fl, margin=10): x0, y0, x1, y1 = fl['box']; return x1-x0+2*margin, y1-y0+2*margin

def items():
    for b in BOXES:
        yield b['id'], 'couvercle', b['nom'], faces_lid(b), flat_lid(b)
        yield b['id'], 'fond', b['nom'], faces_base(b), flat_base(b)
    yield SL['id'], 'fourreau', SL['nom'], faces_sleeve(), flat_sleeve()

def main(out):
    for bid, part, nom, fc, fl in items():
        d = f'{out}/{bid}'; os.makedirs(d, exist_ok=True); w, h = page(fl)
        cv = Cv(f'{d}/{part}-impression.pdf', w, h, 'print'); draw_sheet(cv, fl, fc); cv.save()
        if part in ('couvercle', 'fourreau'):  # imprimeurs qui veulent la dorure à part (Realisaprint) : 2 fichiers superposables
            cv = Cv(f'{d}/{part}-impression-sans-dorure.pdf', w, h, 'print-sans'); draw_sheet(cv, fl, fc); cv.save()
            cv = Cv(f'{d}/{part}-dorure-seule.pdf', w, h, 'mask'); draw_sheet(cv, fl, fc, tech=False); cv.save()
        cv = Cv(f'{d}/{part}-apercu.pdf', w, h, 'show'); draw_sheet(cv, fl, fc); cv.save()
        print(f'{bid}/{part}: feuille {w-20:.0f} × {h-20:.0f} mm')
        os.makedirs(f'{out}/_tex', exist_ok=True)
        for n, (fw, fh, col, fn) in fc.items():
            for mode in ('rgb', 'foil', 'show'):
                cv = Cv(f'{out}/_tex/{bid}-{part}-{n}-{mode}.pdf', fw, fh, mode); cv.fill(rect(0, 0, fw, fh), col); fn(cv, fw, fh); cv.save()
    D = 60; d = f'{out}/5-sticker-sceau'; os.makedirs(d, exist_ok=True)
    for name, mode in (('sticker-60mm-impression', 'print'), ('sticker-60mm-dorure-seule', 'mask'), ('sticker-60mm-apercu', 'show')):
        cv = Cv(f'{d}/{name}.pdf', D+2*BLEED, D+2*BLEED, mode); cv.push(T(D/2+BLEED, D/2+BLEED)); cv.fill(rect(-33, -33, 66, 66), 'bordeaux'); art.seal(cv, D)
        if mode != 'mask': cv.tech(circle(0, 0, D/2), 'CutContour', .25)
        cv.pop(); cv.save()
    for mode in ('rgb', 'foil', 'show'):
        cv = Cv(f'{out}/_tex/sticker-{mode}.pdf', D, D, mode); cv.fill(rect(0, 0, D, D), 'bordeaux'); cv.push(T(D/2, D/2)); art.seal(cv, D); cv.pop(); cv.save()
if __name__ == '__main__': main(sys.argv[1])
