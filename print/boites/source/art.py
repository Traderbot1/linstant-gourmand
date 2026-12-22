"""Le design, face par face. Chaque fonction dessine une face à l'endroit, origine en bas à gauche, en mm."""
import math
import segno
from geom import *

HAIR = .30   # contour ajouté au logo doré : aucun trait sous 0,3 mm

def lattice(cv, x0, y0, nx, ny, p, col, w=.32):
    """Motif khatim (étoiles et croix), hommage aux zelliges tunisiens. nx × ny étoiles de pas p."""
    for i in range(nx):
        for j in range(ny):
            cx, cy = x0 + (i+.5)*p, y0 + (j+.5)*p
            cv.stroke(star8(cx, cy, p/2), col, w)
            cv.stroke(star8(cx, cy, p*.285, 22.5), col, w*.85)
            cv.fill(circle(cx, cy, p*.045), col)

def medallion(L, W): return min(L, W) * .385

def lid_top(cv, L, W, n=9, logo_k=.52):
    m = 8.5; p = (L-2*m)/n; R0 = medallion(L, W); cx, cy = L/2, W/2; ny = round((W-2*m)/p)
    fr = rect(m, m, L-2*m, W-2*m)
    cv.push(clip=cat(fr, star8(cx, cy, R0)), eo=True); lattice(cv, m, m, n, ny, p, 'bordeaux+'); cv.pop()
    cv.foil(fr, .5, fill=False)
    cv.foil(star8(cx, cy, R0), 1.0, fill=False)
    cv.foil(star8(cx, cy, R0-3.1), .35, fill=False)
    w = L*logo_k
    cv.foil(logo('main', w, cx, cy-w*.004), HAIR)
    t, _ = text('tenor-sans', 'DOUCEUR & SAVEUR', 7.2*L/205, .34, x=cx, y=cy-w*.185); cv.fill(t, 'creme')

def side(cv, w, h, s, pt=8.4, col='or', track=.34):
    t, _ = text('tenor-sans', s, pt, track, x=w/2, y=h/2 - pt*PT*.35); cv.fill(t, col)

def lid_sides(L, H):
    k = L/205
    return {
        'avant': lambda cv, w, h: side(cv, w, h, 'PÂTISSERIE SUR MESURE', 9.6*k),
        'arriere': lambda cv, w, h: side(cv, w, h, 'LINSTANTG.COM', 9.6*k),
        'gauche': lambda cv, w, h: side(cv, w, h, 'FAIT MAISON', 9.6*k),
        'droite': lambda cv, w, h: side(cv, w, h, 'LA GARENNE-COLOMBES', 9.6*k),
    }

def base_wall(cv, w, h, hide, msg=None, n=10, msg_pt=27):
    """Paroi basse (coffrets) : motif ton sur ton ; le message, caché par le couvercle, se révèle à l'ouverture."""
    p = w/n; ny = math.ceil(h/p)+1; zone = rect(0, 0, w, h)
    if msg:
        t, tw = text('pinyon-script', msg, msg_pt, 0, x=w/2, y=0); x0, y0, x1, y1 = bbox(t); cy = h-hide/2+.5; hh = 9.5; hw = tw/2+7
        car = poly([(w/2-hw-hh, cy), (w/2-hw, cy+hh), (w/2+hw, cy+hh), (w/2+hw+hh, cy), (w/2+hw, cy-hh), (w/2-hw, cy-hh)])
        cv.push(clip=cat(zone, car), eo=True)
    else: cv.push(clip=zone)
    lattice(cv, 0, 0, n, ny, p, 'creme+', .32); cv.pop()
    if msg: cv.stroke(car, 'or', .35); cv.fill(tr(t, T(0, cy-(y0+y1)/2)), 'bordeaux')

def base_wall_tall(cv, w, h, lid, msg, n, pt):
    """Paroi haute (bento) : le message est centré dans la partie visible sous le couvercle."""
    p = w/n; ny = math.ceil(h/p)+1; vis = h-lid; cy = vis/2; zone = rect(0, 0, w, h)
    if msg:
        t, tw = text('pinyon-script', msg, pt, 0, x=w/2, y=0); x0, y0, x1, y1 = bbox(t); hh = 11; hw = tw/2+5
        car = poly([(w/2-hw-hh, cy), (w/2-hw, cy+hh), (w/2+hw, cy+hh), (w/2+hw+hh, cy), (w/2+hw, cy-hh), (w/2-hw, cy-hh)])
        cv.push(clip=cat(zone, car), eo=True)
    else: cv.push(clip=zone)
    lattice(cv, 0, cy - (math.floor(ny/2)+.5)*p, n, ny+1, p, 'creme+', .32); cv.pop()
    if msg: cv.stroke(car, 'or', .35); cv.fill(tr(t, T(0, cy-(y0+y1)/2)), 'bordeaux')

def qr(cv, x, y, s, col='bordeaux'):
    M = [list(r) for r in segno.make('https://linstantg.com', error='m', micro=False).matrix]; n = len(M); u = s/n; out = []
    for j, r in enumerate(M):
        i = 0
        while i < n:
            if r[i]:
                k = i
                while k < n and r[k]: k += 1
                out += rect(x+i*u, y+s-(j+1)*u, (k-i)*u, u); i = k
            else: i += 1
    cv.fill(out, col)

def under(cv, L, W):
    """Dessous : infos à compléter à la main + zone laissée libre pour Triman / Info-tri (bas droite)."""
    k = min(1, L/200); cx = L/2; top = W-14*k
    w = 78*k; m = logo('main', w, cx, top-13*k); cv.fill(m, 'bordeaux'); cv.stroke(m, 'bordeaux', .12)
    y = top-37*k
    t, _ = text('pinyon-script', 'Merci, et belle dégustation', 20*k, 0, x=cx, y=y); cv.fill(t, 'or')
    x0, x1 = 22*k, L-22*k; y -= 20*k
    for lab in (('PRÉPARÉ LE', 'À DÉGUSTER AVANT LE'), ('CONSERVATION',), ('COMPOSITION & ALLERGÈNES',), None):
        if lab is None: cv.stroke(poly([(x0, y-1), (x1, y-1)], False), 'bordeaux+', .2); break
        seg = (x1-x0-(6*k)*(len(lab)-1))/len(lab)
        for i, l in enumerate(lab):
            a = x0+i*(seg+6*k); t, tw = text('tenor-sans', l, 7*k, .16, 'l', a, y); cv.fill(t, 'bordeaux')
            cv.stroke(poly([(a+tw+2, y-1), (a+seg, y-1)], False), 'bordeaux+', .2)
        y -= 12.5*k
    q = 26*k; yq = 17*k; qr(cv, x0, yq, q)
    for i, l in enumerate(('LINSTANTG.COM', '06 59 15 00 66', '@l_instant_gourmand9', 'La Garenne-Colombes')):
        t, _ = text('tenor-sans', l, 7.6*k, .08, 'l', x0+q+5*k, yq+q-2.9*k - i*7.2*k); cv.fill(t, 'bordeaux')

RESERVE = (44, 16)  # mm : zone Triman / Info-tri, en bas à droite du dessous

def seal(cv, D):
    r = D/2; k = D/60
    cv.foil(circle(0, 0, r-3.2*k), .8*k, fill=False)
    cv.foil(circle(0, 0, r-13.2*k), .5*k, fill=False)
    cv.foil(text_arc('tenor-sans', 'FAIT MAISON • SUR COMMANDE • SUR MESURE • ', 9.4*k, r-10*k, 360, 180), .13)
    m = logo('mono', 118*k); x0, y0, x1, y1 = bbox(m)
    g, _ = text('pinyon-script', 'iG', 46*k, 0, x=0, y=0); a, b, c, d = bbox(g); cv.foil(tr(g, T(-(a+c)/2, -(b+d)/2)), .12)
