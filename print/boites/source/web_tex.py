"""Textures de la page 3D : couleur (dorure à plat) + carte métal/rugosité pour les faces dorées."""
import glob, os, sys, numpy as np
from PIL import Image
out, dst = sys.argv[1:3]
for f in glob.glob(out+'/_tex/*-rgb.png'):
    k = os.path.basename(f)[:-8]; a = Image.open(f).convert('RGB'); m = Image.open(f.replace('-rgb', '-foil')).convert('L'); n = (1024 if k.endswith(('dessus', 'dessous')) else 900)/max(a.size); s = (round(a.width*n), round(a.height*n))
    a = np.asarray(a.resize(s, Image.LANCZOS)).astype(float); m = 1-np.asarray(m.resize(s, Image.LANCZOS)).astype(float)/255; g = np.array([236, 190, 104.])
    Image.fromarray((a*(1-m[..., None])+g*m[..., None]).clip(0, 255).astype('uint8')).save(f'{dst}/{k}.jpg', quality=88, subsampling=0)
    if m.max() > .5:
        mr = np.zeros((*m.shape, 3)); mr[..., 1] = 185*(1-m)+70*m; mr[..., 2] = 165*m; Image.fromarray(mr.astype('uint8')).save(f'{dst}/{k}-mr.jpg', quality=88, subsampling=0)
