# Retouche premium des photos

Avant d'être publiées, les photos reçues de l'atelier sont retouchées par `premium.py` :
nettoyage (badges Instagram, captures d'écran), recadrage, **super-résolution Real-ESRGAN**,
balance des blancs, contraste local doux, couleurs et netteté. Le résultat va dans `photos/`,
puis `npm run photos` ajoute le logo et crée les fichiers WebP du site.

```bash
pip install torch opencv-contrib-python-headless pillow numpy
# modèles (non versionnés) :
#   https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth
#   https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth
python3 scripts/retouche/premium.py <dossier des zips extraits> <dossier des modèles> photos [nom ...]
npm run photos
```

Le dossier des zips extraits contient un sous-dossier par section (`bento/`, `sale/`, `tunis/`) ;
les noms de fichiers attendus et le recadrage de chaque photo sont dans la table `JOBS` de `premium.py`.
