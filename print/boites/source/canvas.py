"""Surface de dessin en mm. Modes : print (CMJN + tons directs), rgb (couleurs écran, dorure à part), foil (masque dorure), show (rgb + dorure à plat)."""
from reportlab.pdfgen import canvas as rl
from reportlab.lib.colors import CMYKColor, CMYKColorSep, Color, HexColor
from geom import I, mul, T, R
MM = 72/25.4
CMYK = {  # composés à la main (jamais convertis) : encrage maxi 262 %
    'bordeaux': (.28, .95, .75, .62), 'bordeaux+': (.26, .92, .70, .47), 'bordeaux-': (.34, .95, .78, .72),
    'creme': (.02, .06, .15, 0), 'creme+': (.05, .15, .27, .02), 'or': (.17, .31, .68, .05), 'blanc': (0, 0, 0, 0),
}
RGB = {'bordeaux': '#4c1212', 'bordeaux+': '#6a2420', 'bordeaux-': '#380c0c', 'creme': '#fbefdc', 'creme+': '#ead2b0', 'or': '#cfa75f', 'blanc': '#ffffff'}
class Cv:
    def __init__(s, path, w, h, mode='print', foil_name='foil'):
        s.c = rl.Canvas(path, pagesize=(w*MM, h*MM), pageCompression=1); s.mode = mode; s.w, s.h = w, h; s.foil_name = foil_name
        s.c._preamble = '1 0 0 1 0 0 cm'  # pas de police Helvetica par défaut (non incorporée) dans le PDF
        s.c.setTitle("L'instant Gourmand"); s.c.setAuthor("L'instant Gourmand"); s._scale()
    def _scale(s): s.c.scale(MM, MM); s.c.setLineJoin(1)
    def page(s, w=None, h=None):
        s.c.showPage()
        if w: s.c.setPageSize((w*MM, h*MM)); s.w, s.h = w, h; s.c._preamble = '1 0 0 1 0 0 cm'
        s._scale()
    def save(s):
        s.c.save()
        if s.mode != 'rgb' and s.mode != 'foil':  # retire la référence Helvetica (vide) ajoutée par reportlab
            from pypdf import PdfWriter
            f = s.c._filename; w = PdfWriter(clone_from=f)
            for p in w.pages: p['/Resources'].get_object().pop('/Font', None)
            w.compress_identical_objects(remove_orphans=True); w.write(f)
    def col(s, n):
        if s.mode == 'mask': return None
        if s.mode == 'print-sans': return CMYKColor(*CMYK[n])
        if s.mode == 'print': return CMYKColor(*CMYK[n])
        if s.mode == 'foil': return None
        return HexColor(RGB[n])
    def _p(s, path):
        p = s.c.beginPath()
        for o, *a in path:
            if o == 'M': p.moveTo(*a[0])
            elif o == 'L': p.lineTo(*a[0])
            elif o == 'C': p.curveTo(*a[0], *a[1], *a[2])
            else: p.close()
        return p
    def fill(s, path, col, eo=False):
        c = s.col(col)
        if c is None: return
        s.c.setFillColor(c); s.c.drawPath(s._p(path), stroke=0, fill=1, fillMode=0 if eo else 1)
    def stroke(s, path, col, w, dash=None):
        c = s.col(col)
        if c is None: return
        s.c.saveState(); s.c.setStrokeColor(c); s.c.setLineWidth(w); s.c.setLineCap(1)
        if dash: s.c.setDash(dash)
        s.c.drawPath(s._p(path), stroke=1, fill=0); s.c.restoreState()
    def foil(s, path, w=0, fill=True):
        """Élément doré. w = contour (mm) ajouté pour garantir l'épaisseur mini."""
        if s.mode in ('rgb', 'print-sans'): return
        s.c.saveState()
        c = {'print': CMYKColorSep(1, 0, 0, 0, spotName=s.foil_name), 'foil': Color(0, 0, 0), 'mask': CMYKColor(0, 0, 0, 1), 'show': HexColor('#d9b26a')}[s.mode]
        if s.mode == 'print': s.c.setFillOverprint(True); s.c.setStrokeOverprint(True); s.c.setOverprintMask(1)
        s.c.setFillColor(c); s.c.setStrokeColor(c); s.c.setLineWidth(w or .01); s.c.setLineCap(1)
        s.c.drawPath(s._p(path), stroke=1 if w else 0, fill=1 if fill else 0, fillMode=1); s.c.restoreState()
    def tech(s, path, name, w=.25, dash=None):
        """Trait technique en ton direct surimprimé : CutContour (découpe) / Crease (rainage)."""
        c = CMYKColorSep(0, 1, 0, 0, spotName=name) if name == 'CutContour' else CMYKColorSep(1, 0, 1, 0, spotName=name)
        s.c.saveState()
        if s.mode.startswith('print'): s.c.setStrokeOverprint(True); s.c.setOverprintMask(1)
        else: c = HexColor('#ff2d9b' if name == 'CutContour' else '#25b36a')
        s.c.setStrokeColor(c); s.c.setLineWidth(w)
        if dash: s.c.setDash(dash)
        s.c.drawPath(s._p(path), stroke=1, fill=0); s.c.restoreState()
    def push(s, m=I, clip=None, eo=False):
        s.c.saveState()
        s.c.transform(*m)
        if clip: s.c.clipPath(s._p(clip), stroke=0, fill=0, fillMode=0 if eo else 1)
    def pop(s): s.c.restoreState()
