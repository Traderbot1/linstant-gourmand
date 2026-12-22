"""Outils vectoriels : tracés (mm), textes vectorisés, motifs. Tout le design est en vecteur."""
import math, os, re
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get('BOX_FONTS', os.path.join(HERE, 'fonts'))
BRAND = os.environ.get('BOX_BRAND', os.path.join(HERE, '..', '..', '..', 'public', 'brand'))

# ── affine (a,b,c,d,e,f) : x' = a x + c y + e ; y' = b x + d y + f
I = (1, 0, 0, 1, 0, 0)
def mul(m, n):  # applique n puis m
    a, b, c, d, e, f = m; A, B, C, D, E, F = n
    return (a*A + c*B, b*A + d*B, a*C + c*D, b*C + d*D, a*E + c*F + e, b*E + d*F + f)
def T(x, y): return (1, 0, 0, 1, x, y)
def S(x, y=None): return (x, 0, 0, x if y is None else y, 0, 0)
def R(deg):
    t = math.radians(deg); return (math.cos(t), math.sin(t), -math.sin(t), math.cos(t), 0, 0)
def ap(m, x, y): return (m[0]*x + m[2]*y + m[4], m[1]*x + m[3]*y + m[5])
def tr(path, m): return [(o, *[ap(m, *p) for p in pts]) for o, *pts in path]
def bbox(path):
    P = [p for _, *pts in path for p in pts]; xs = [p[0] for p in P]; ys = [p[1] for p in P]
    return min(xs), min(ys), max(xs), max(ys)

def poly(pts, close=True):
    return [('M', pts[0])] + [('L', p) for p in pts[1:]] + ([('Z',)] if close else [])
def rect(x, y, w, h): return poly([(x, y), (x+w, y), (x+w, y+h), (x, y+h)])
def rrect(x, y, w, h, r):
    k = r * 0.5523
    return [('M', (x+r, y)), ('L', (x+w-r, y)), ('C', (x+w-r+k, y), (x+w, y+r-k), (x+w, y+r)), ('L', (x+w, y+h-r)),
            ('C', (x+w, y+h-r+k), (x+w-r+k, y+h), (x+w-r, y+h)), ('L', (x+r, y+h)), ('C', (x+r-k, y+h), (x, y+h-r+k), (x, y+h-r)),
            ('L', (x, y+r)), ('C', (x, y+r-k), (x+r-k, y), (x+r, y)), ('Z',)]
def circle(cx, cy, r):
    k = r * 0.5523
    return [('M', (cx+r, cy)), ('C', (cx+r, cy+k), (cx+k, cy+r), (cx, cy+r)), ('C', (cx-k, cy+r), (cx-r, cy+k), (cx-r, cy)),
            ('C', (cx-r, cy-k), (cx-k, cy-r), (cx, cy-r)), ('C', (cx+k, cy-r), (cx+r, cy-k), (cx+r, cy)), ('Z',)]
RN = math.cos(math.pi/4) / math.cos(math.pi/8)  # rayon des creux de l'étoile à 8 branches (khatim)
def star8(cx, cy, r, rot=0, inner=RN):
    return poly([(cx + (r if k % 2 == 0 else r*inner) * math.cos(math.radians(22.5*k + rot)),
                  cy + (r if k % 2 == 0 else r*inner) * math.sin(math.radians(22.5*k + rot))) for k in range(16)])

# ── textes
class Font:
    def __init__(s, name):
        p = os.path.join(FONTS, name + '.ttf'); s.tt = TTFont(p); s.gs = s.tt.getGlyphSet(); s.upm = s.tt['head'].unitsPerEm
        s.hb = hb.Font(hb.Face(hb.Blob.from_file_path(p))); s.order = s.tt.getGlyphOrder(); s.cmap = s.tt.getBestCmap()
    def glyph(s, gname):
        rec = DecomposingRecordingPen(s.gs); s.gs[gname].draw(rec)
        out = []; cur = None
        for op, a in rec.value:
            if op == 'moveTo': out.append(('M', a[0])); cur = a[0]
            elif op == 'lineTo': out.append(('L', a[0])); cur = a[0]
            elif op == 'qCurveTo':
                pts = list(a)
                off = pts[:-1]; end = pts[-1]
                if end is None:  # contour TrueType entièrement hors courbe
                    end = cur = ((off[-1][0]+off[0][0])/2, (off[-1][1]+off[0][1])/2); out.append(('M', cur))
                for i, q in enumerate(off):
                    e = end if i == len(off)-1 else ((q[0]+off[i+1][0])/2, (q[1]+off[i+1][1])/2)
                    out.append(('C', (cur[0]+2/3*(q[0]-cur[0]), cur[1]+2/3*(q[1]-cur[1])), (e[0]+2/3*(q[0]-e[0]), e[1]+2/3*(q[1]-e[1])), e)); cur = e
            elif op == 'curveTo': out.append(('C', *a)); cur = a[-1]
            elif op in ('closePath', 'endPath'): out.append(('Z',))
        return out
    def shape(s, text):
        miss = [c for c in text if ord(c) not in s.cmap and c != ' ']
        if miss: raise ValueError(f'caractères absents de la police : {miss}')
        b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(s.hb, b)
        return [(s.order[i.codepoint], p.x_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]
F = {}
def font(n):
    if n not in F: F[n] = Font(n)
    return F[n]
PT = 25.4/72
def text(fname, s, pt, track=0, anchor='m', x=0, y=0):
    """Texte vectorisé. pt = corps en points, track = interlettrage en em. Renvoie (tracé, largeur mm)."""
    f = font(fname); k = pt*PT/f.upm; cx = 0; out = []
    g = f.shape(s)
    for i, (n, adv, ox, oy) in enumerate(g):
        out += tr(f.glyph(n), (k, 0, 0, k, (cx+ox)*k, oy*k)); cx += adv + (track*f.upm if i < len(g)-1 else 0)
    w = cx*k; dx = {'l': 0, 'm': -w/2, 'r': -w}[anchor]
    return tr(out, T(x+dx, y)), w
def text_arc(fname, s, pt, r, total_deg=360, start=180):
    """Texte sur un cercle (lecture dans le sens horaire, pieds vers le centre), réparti sur total_deg."""
    f = font(fname); k = pt*PT/f.upm; g = f.shape(s); W = sum(a for _, a, _, _ in g)*k
    gap = (math.radians(total_deg)*r - W) / len(g); out = []; pos = 0
    for n, adv, ox, oy in g:
        mid = pos + adv*k/2; ang = start - math.degrees(mid / r)
        out += tr(f.glyph(n), mul(T(r*math.cos(math.radians(ang)), r*math.sin(math.radians(ang))), mul(R(ang-90), (k, 0, 0, k, -adv*k/2, 0))))
        pos += adv*k + gap
    return out

# ── logo (public/brand/logo.svg)
def _svg_path(d):
    tok = re.findall(r'[MLCZz]|-?\d+\.?\d*(?:e-?\d+)?', d); out = []; i = 0; op = None
    while i < len(tok):
        if tok[i] in 'MLCZz': op = tok[i].upper(); i += 1
        if op == 'Z': out.append(('Z',)); continue
        n = 3 if op == 'C' else 1
        P = [(float(tok[i+2*j]), -float(tok[i+2*j+1])) for j in range(n)]; i += 2*n
        out.append((op, *P))
        if op == 'M': op = 'L'
    return out
_svg = open(os.path.join(BRAND, 'logo.svg')).read()
_P = [_svg_path(d) for d in re.findall(r'<path[^>]*d="([^"]+)"', _svg)]
assert len(_P) == 36, 'logo.svg a changé'
TAG = set(range(14)) | {34, 35}
def logo(part, width, cx=0, cy=0):
    """part : 'main' (nom + monogramme), 'tag' (Douceur & Saveur + filets), 'mono' (monogramme seul). width = largeur du logo complet."""
    k = width/464
    sel = {'main': [i for i in range(36) if i not in TAG], 'tag': sorted(TAG), 'mono': [32, 33]}[part]
    m = (k, 0, 0, k, cx - k*250, cy + k*247)
    return [seg for i in sel for seg in tr(_P[i], m)]

def cat(*ps): return [s for p in ps for s in p]
