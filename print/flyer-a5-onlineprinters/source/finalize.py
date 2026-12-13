# Recadre le PDF Chromium sur la zone 154 x 216 mm (repères magenta), convertit en CMJN, pose TrimBox/BleedBox.
import subprocess, sys, os
import numpy as np
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
src, out = sys.argv[1], sys.argv[2]
import json
MM = 72 / 25.4; DPI = 720
BLEED = float(os.environ.get('BLEED', 3))           # fond perdu voulu (mm) : 3 Vistaprint, 2 Onlineprinters
IW, IH = 154 * MM, 216 * MM                          # zone dessinée (148 x 210 + 3 mm)
W, H = (148 + 2 * BLEED) * MM, (210 + 2 * BLEED) * MM
r = PdfReader(src); boxes = []
if os.environ.get('LOADBOX'):                        # même cadrage qu'un autre PDF (masque sans repères)
    boxes = [json.load(open(os.environ['LOADBOX']))[0]] * len(r.pages)
for i, p in enumerate(r.pages if not boxes else []):
    ph = float(p.mediabox.height)
    subprocess.run(['pdftoppm', '-r', str(DPI), '-f', str(i+1), '-l', str(i+1), '-png', src, '/tmp/_mk'], check=True)
    f = [x for x in os.listdir('/tmp') if x.startswith('_mk')][0]
    a = np.asarray(Image.open('/tmp/' + f).convert('RGB')).astype(int); os.remove('/tmp/' + f)
    m = (a[:, :, 0] > 200) & (a[:, :, 1] < 60) & (a[:, :, 2] > 200)
    h, w = m.shape
    def centre(sub, ox, oy):
        ys, xs = np.nonzero(sub); return (xs.mean() + .5 + ox) * 72 / DPI, ph - (ys.mean() + .5 + oy) * 72 / DPI
    A = centre(m[: h // 4, : w // 4], 0, 0); B = centre(m[3 * h // 4 :, 3 * w // 4 :], 3 * w // 4, 3 * h // 4)
    sx = (B[0] - A[0]) / (157.5 * MM); sy = (A[1] - B[1]) / (219.5 * MM)
    x0 = A[0] + 1.75 * MM * sx; top = A[1] - 1.75 * MM * sy
    s = min(sx, sy)  # même échelle sur les 2 axes, fenêtre aux proportions exactes
    xc = x0 + IW * sx / 2; yc = top - IH * sy / 2
    box = [xc - W * s / 2, yc - H * s / 2, xc + W * s / 2, yc + H * s / 2]
    print('page', i + 1, 'scale', round(sx, 5), round(sy, 5), 'box', [round(v, 2) for v in box])
    boxes.append(box)
if os.environ.get('SAVEBOX'): json.dump(boxes, open(os.environ['SAVEBOX'], 'w'))
w = PdfWriter()
for p, box in zip(r.pages, boxes):
    p.mediabox = RectangleObject(box); p.cropbox = RectangleObject(box); w.add_page(p)
w.write(out + '.tmp.pdf')
MODE = sys.argv[3] if len(sys.argv) > 3 else 'cmyk'
RGB = MODE == 'rgb'
subprocess.run(['gs', '-q', '-o', out + '.gs.pdf', '-sDEVICE=pdfwrite', '-dCompatibilityLevel=1.6',
    *({'rgb': [], 'gray': ['-sColorConversionStrategy=Gray', '-dProcessColorModel=/DeviceGray']}.get(MODE, ['-sColorConversionStrategy=CMYK', '-dProcessColorModel=/DeviceCMYK'])),
    f'-dDEVICEWIDTHPOINTS={W:.3f}', f'-dDEVICEHEIGHTPOINTS={H:.3f}', '-dFIXEDMEDIA', '-dPDFFitPage',
    '-dDownsampleColorImages=false', '-dDownsampleGrayImages=false', '-dAutoFilterColorImages=false', '-dColorImageFilter=/DCTEncode', '-dJPEGQ=95',
    '-dEmbedAllFonts=true', *(['-dNoOutputFonts'] if MODE == 'gray' else []), out + '.tmp.pdf'], check=True)  # masque : textes vectorisés
r = PdfReader(out + '.gs.pdf'); w = PdfWriter(); b = BLEED * MM
for p in r.pages:
    x0, y0, x1, y1 = map(float, p.mediabox)
    p.bleedbox = RectangleObject([x0, y0, x1, y1]); p.trimbox = RectangleObject([x0 + b, y0 + b, x1 - b, y1 - b]); w.add_page(p)
w.add_metadata({'/Title': "Flyer A5 L'instant Gourmand", '/Author': "L'instant Gourmand"})
w.write(out); os.remove(out + '.tmp.pdf'); os.remove(out + '.gs.pdf')
