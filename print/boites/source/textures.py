"""Rasterise les faces (300 dpi) pour la 3D ; bords nettoyés (pas de pixel blanc sur les arêtes)."""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
d = sys.argv[1]
def one(f):
    b = f[:-4]; subprocess.run(['pdftoppm', '-r', '300', '-png', '-singlefile', f, b], check=True)
    a = np.asarray(Image.open(b+'.png').convert('RGB')).copy(); e = 3
    a[:e] = a[e]; a[-e:] = a[-e-1]; a[:, :e] = a[:, e:e+1]; a[:, -e:] = a[:, -e-1:-e]
    Image.fromarray(a).save(b+'.png')
with ThreadPoolExecutor(4) as ex: list(ex.map(one, glob.glob(d+'/*.pdf')))
