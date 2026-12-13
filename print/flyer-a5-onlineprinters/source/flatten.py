# Aplatit chaque page du PDF CMJN en une seule image CMJN 800 dpi (aucune transparence ni ombre vectorielle :
# le contrôle de résolution d'Onlineprinters ne signale plus rien), au format exact 152 x 214 mm.
import re, subprocess, sys
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, RectangleObject
src, out = sys.argv[1:3]
DPI = 800; MM = 72 / 25.4; W, H = 152 * MM, 214 * MM; b = 2 * MM
n = len(PdfReader(src).pages)
subprocess.run(['gs', '-q', '-o', out + '-%d.tif', '-sDEVICE=tiff32nc', f'-r{DPI}', src], check=True)
ims = [Image.open(f'{out}-{i}.tif') for i in range(1, n + 1)]
ims[0].save(out + '.tmp.pdf', save_all=True, append_images=ims[1:], resolution=DPI, quality=95, subsampling=0)
w = PdfWriter(clone_from=out + '.tmp.pdf')
for p in w.pages:
    c = p.get_contents().get_data().decode('latin1'); name = re.findall(r'/(\w+) Do', c)[0]
    s = DecodedStreamObject(); s.set_data(f'q {W:.4f} 0 0 {H:.4f} 0 0 cm /{name} Do Q'.encode()); p.replace_contents(s)
    for k in ('mediabox', 'cropbox', 'bleedbox'): setattr(p, k, RectangleObject([0, 0, W, H]))
    p.trimbox = RectangleObject([b, b, W - b, H - b])
w.write(out)
import os
for i in range(1, n + 1): os.remove(f'{out}-{i}.tif')
os.remove(out + '.tmp.pdf')
