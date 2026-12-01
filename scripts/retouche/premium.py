# Retouche « premium » des photos reçues : nettoyage, recadrage, super-résolution Real-ESRGAN,
# balance des blancs, contraste local doux, couleurs, netteté. Sortie : <out>/<nom>.jpg
# Usage : python3 -I premium.py <dossier_zips_extraits> <models> <out> [nom ...]
import sys, os
import numpy as np
import cv2
from PIL import Image, ImageOps, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esrgan

SRC, MODELS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ONLY = set(sys.argv[4:])
TARGET = 1800  # côté long final

def load(rel):
    return ImageOps.exif_transpose(Image.open(os.path.join(SRC, rel))).convert('RGB')

def frac(im, l=0, t=0, r=0, b=0):
    W, H = im.size
    return im.crop((int(W * l), int(H * t), W - int(W * r), H - int(H * b)))

def box(im, l, t, r, b):
    W, H = im.size
    return im.crop((int(W * l), int(H * t), int(W * r), int(H * b)))

def interp(im, bx, lx, rx):
    im = im.copy(); px = im.load(); x0, y0, x1, y1 = bx
    for y in range(y0, y1):
        L, R = px[lx, y], px[rx, y]
        for x in range(x0, x1):
            t = (x - lx) / (rx - lx); px[x, y] = tuple(int(L[i] * (1 - t) + R[i] * t) for i in range(3))
    return im

def fricasses(im):
    W, H = im.size
    return interp(im, (int(W * .82), int(H * .03), int(W * .97), int(H * .13)), int(W * .81), int(W * .98))

# nom -> (fichier, préparation, réglages)
T = 'tunis/'; SA = 'sale/'; B = 'bento/'
JOBS = {
    # Bento
    'bento-bleu-nuit': (B + 'IMG_4181.PNG', None, {}),
    'bento-couronne-perles': (B + 'IMG_4182.PNG', None, {}),
    'bento-nuage-blanc': (B + 'IMG_4193.PNG', None, {}),
    'bento-birthday-princess': (B + 'Screenshot_2026_1128_201013.jpg', None, {}),
    'bento-princesse-bougie': (B + 'Screenshot_2026_1128_201226.jpg', lambda im: frac(im, t=0.06), {}),
    # Salé
    'sale-plateau-bouchees': (SA + '1ddfe556-85e4-41fe-8558-499b58b67046.jpg', None, {}),
    'sale-cuilleres-aperitives': (SA + '4f461796-6703-42e3-b32d-947025daddbf.jpg', lambda im: box(im, 0, .27, 1, .7), {}),
    'sale-carres-sales': (SA + '6cf724c3-6584-4a72-9db8-1c69b9e56549.jpg', lambda im: box(im, .04, .2, .96, .66), {}),
    'sale-buffet-festif': (SA + 'Buffet festif autour d#U2019un g#U00e2teau Herm#U00e8s.png', None, {}),
    'sale-box-kraft': (SA + 'Buffet gourmand de bouch#U00e9es ap#U00e9ritives.png', None, {}),
    'sale-wraps-gourmands': (SA + 'IMG_3908.PNG', None, {}),
    'sale-carres-aperitifs': (SA + 'IMG_3909.PNG', None, {}),
    'sale-box-wraps': (SA + 'IMG_3910.PNG', None, {}),
    'sale-fricasses': (SA + 'IMG_3911.PNG', fricasses, {}),
    'sale-mini-burgers': (SA + 'IMG_3912.PNG', None, {}),
    'sale-plateau-dore': (SA + 'IMG_4154.PNG', lambda im: im.crop((0, 552, 1320, 2312)), {}),
    'sale-plateau-partage': (SA + 'IMG_4155.PNG', lambda im: im.crop((0, 758, 1320, 2078)), {}),
    'sale-grand-buffet': (SA + 'IMG_4204.PNG', None, {}),
    'sale-plateau-prestige': (SA + 'IMG_4205.PNG', lambda im: frac(im, r=0.11), {}),
    'sale-plateau-gourmand': (SA + 'IMG_4206.PNG', lambda im: frac(im, r=0.11), {}),
    'sale-coffret-mediterranee': (SA + 'IMG_4275.PNG', None, {}),
    'sale-coffret-brunch': (SA + 'IMG_4276.PNG', None, {}),
    'sale-plateau-signature': (SA + 'IMG_5061.PNG', None, {}),
    'sale-box-crevettes': (SA + 'IMG_5062.PNG', None, {}),
    'sale-box-saumon': (SA + 'IMG_5063.PNG', None, {}),
    'sale-wraps-croustillants': (SA + 'Screenshot_2026_1125_224527.jpg', None, {}),
    'sale-plateau-jardin': (SA + 'Screenshot_2026_1125_224653.jpg', None, {}),
    'sale-buffet-jardin': (SA + 'Screenshot_2026_1125_224808.jpg', None, {}),
    # Douceurs tunisiennes (photos de téléphone : recadrage sur la boîte + lumière)
    'tunis-bouchees-pistache': (T + '20260619_103738.jpg', lambda im: box(im, .04, .27, .87, .83), {'wb': 1, 'bright': 1}),
    'tunis-bouchees-amande': (T + '20260619_103750.jpg', lambda im: box(im, .13, .26, .93, .82), {'wb': 1, 'bright': 1}),
    'tunis-douceurs-rose': (T + '20260619_103811.jpg', lambda im: box(im, .08, .28, .84, .82), {'wb': 1, 'bright': 1}),
    'tunis-carres-cacao': (T + '20260619_103818.jpg', lambda im: box(im, .04, .33, .88, .89), {'wb': 1, 'bright': 1}),
}
E = 'events/'
EV = {'wb': 1}
JOBS.update({
    'event-anniversaire-mohamed': (E + 'Screenshot_20261117_214515_Gallery.jpg', lambda im: frac(im, r=0.035, b=0.21), {}),
    'event-bienvenue-amir': (E + 'b0c5d8f2-15ab-43a8-b643-1afac07657f4.jpg', None, {}),
    'event-anniversaire-pat-patrouille': (E + '20260923_201725.jpg', lambda im: frac(im, t=0.14), EV),
    'event-pique-nique-table': (E + '20260418_111540.jpg', None, EV),
    'event-pique-nique-parc': (E + '20260418_111630.jpg', None, EV),
    'event-pique-nique-buffet': (E + '20260418_111349.jpg', None, EV),
    'event-pique-nique-verrines': (E + '20260418_111502.jpg', None, EV),
    'event-pique-nique-feuilletes': (E + '20260418_111404.jpg', None, EV),
    'event-pique-nique-cake': (E + '20260418_111428.jpg', None, EV),
    'event-cupcakes-paques': (E + '20260418_111616.jpg', None, EV),
    'event-mariage-champetre': (E + '504792177_10164455708505559_1544745049794614660_n.jpg', None, {}),
    'event-longue-table': (E + '505463046_10164455708155559_1009176333613235136_n.jpg', None, {}),
    'event-plateau-bouchees': (E + '506108906_10164455707950559_8307937982284660292_n.jpg', None, {}),
    'event-carres-dores': (E + '500685069_10164455707740559_7299976918664805119_n.jpg', None, {}),
    'event-presentoir-sale': (E + 'IMG-20260511-WA0003.jpg', None, {}),
    'event-presentoir-bouchees': (E + 'IMG-20260511-WA0004.jpg', None, {}),
})
V2 = 'v2/'
JOBS.update({
    'gateau-premiere-bougie': (V2 + 'G#U00e2teau pastel Janna a 1 an nouvelle version.png', None, {}),
    'gateau-bienvenue-bebe': (V2 + 'Ga#U0302teau de bienvenue pour Amir nouvelle version.png', None, {}),
    'gateau-ninja': (V2 + 'gateau ninja nouvelle version.jpg', None, {}),
    'gateau-pat-patrouille': (V2 + 'pat patrouille nouvelle version.PNG', None, {}),
    'gateau-maison-noel': (V2 + 'maison de noel nouvelle version.PNG', None, {}),
})
TR = 'trompe2/'
cut = lambda im: im.crop((28, 28, im.width - 28, im.height - 28))  # coins arrondis de la capture
JOBS.update({
    'trompe-loeil-pistache': (TR + 'pistache.webp', cut, {}),
    'trompe-loeil-framboise': (TR + 'framboise.webp', cut, {}),
    'trompe-loeil-mangue': (TR + 'mangue.webp', cut, {}),
})
J2 = 'jus2/'
JOBS.update({
    'jus-kiwi-banane': (J2 + 'kiwi-banane.webp', None, {}),
    'jus-pistache': (J2 + 'pistache.webp', None, {}),
    'jus-orange-banane': (J2 + 'orange-banane.webp', None, {}),
    'jus-noisettes': (J2 + 'noisettes.webp', None, {}),
})
NAMES = ['coffret-bordeaux', 'tunis-baklava-pistache', 'coffret-blanc', 'coffret-prestige', None, 'tunis-pops-ramadan', 'coffret-rose',
         'tunis-carres-chocolat-pistache', 'tunis-presentoir-dore', 'tunis-nids-pistache', 'tunis-gateau-ramadan-mubarak', 'tunis-coupes-pralinees',
         'tunis-verrines-pistache', 'tunis-assortiment-mignardises', 'tunis-sables-confiture', 'tunis-coupes-fruitees', 'tunis-biscuits-aid',
         'tunis-tarte-pistache-ramadan', 'tunis-cigares-creme', 'tunis-gateau-semoule', 'tunis-triangles-gourmands', 'tunis-creme-fruits-secs',
         'tunis-croissant-de-lune', 'tunis-noix-gourmandes', 'tunis-noix-fourrees', 'tunis-rouleaux-pistache']
PREP = {14: lambda im: frac(im, b=0.08), 21: lambda im: frac(im, b=0.06), 25: lambda im: frac(im, l=0.125, t=0.13, r=0.15, b=0.06)}
for i, n in enumerate(NAMES, 1):
    if n: JOBS[n] = (T + f'IMG_{4231 + i}.PNG', PREP.get(i), {})

def superres(im):
    long = max(im.size)
    if long >= TARGET * 1.3: return im
    scale = 4 if long * 2 < TARGET else 2
    up = esrgan.upscale(im, os.path.join(MODELS, f'RealESRGAN_x{scale}plus.pth'), scale)
    # Mélange avec un agrandissement classique : garde le grain naturel, évite l'effet « peinture »
    base = im.resize(up.size, Image.LANCZOS)
    return Image.blend(base, up, 0.72)

def gray_world(a, strength):
    m = a.reshape(-1, 3).mean(0); g = m.mean()
    gain = 1 + (g / np.maximum(m, 1) - 1) * strength
    return np.clip(a * gain, 0, 255)

def grade(im, wb=0.0, bright=0):
    a = np.asarray(im, dtype=np.float32)
    if wb: a = gray_world(a, 0.55)
    if bright:  # photos sombres : exposition par la médiane de luminance
        lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])
        a = np.clip(a * min(1.45, 150 / max(np.median(lum), 1)), 0, 255)
    img = a.astype(np.uint8)
    lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
    L, A, Bc = cv2.split(lab)
    L2 = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8)).apply(L)
    L = cv2.addWeighted(L, 0.45, L2, 0.55, 0)  # contraste local doux
    lab = cv2.merge((L, A, Bc)); img = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    # Vibrance : renforce surtout les couleurs peu saturées
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV).astype(np.float32)
    s = hsv[..., 1] / 255; hsv[..., 1] = np.clip((s + (1 - s) * s * 0.22) * 255, 0, 255)
    img = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
    out = Image.fromarray(img)
    return out.filter(ImageFilter.UnsharpMask(radius=1.4, percent=55, threshold=2))

os.makedirs(OUT, exist_ok=True)
for name, (rel, prep, opts) in JOBS.items():
    if ONLY and name not in ONLY: continue
    if os.path.exists(f'{OUT}/{name}.jpg') and not ONLY: continue
    im = load(rel)
    if prep: im = prep(im)
    if max(im.size) > TARGET * 1.3:
        im.thumbnail((TARGET, TARGET), Image.LANCZOS)
    im = superres(im)
    im.thumbnail((TARGET, TARGET), Image.LANCZOS)
    im = grade(im, wb=opts.get('wb', 0), bright=opts.get('bright', 0))
    im.save(f'{OUT}/{name}.jpg', quality=94, subsampling=0)
    print('✓', name, im.size, flush=True)
