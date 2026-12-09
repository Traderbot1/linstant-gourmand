# Flyer A5 recto-verso, L'instant Gourmand (Vistaprint)

![Aperçu](apercu-recto-verso.png)

## Fichiers

| Fichier | Usage |
|---|---|
| `flyer-A5-recto-verso-CMJN.pdf` | **Le fichier à envoyer.** Page 1 = recto, page 2 = verso. |
| `flyer-A5-recto-CMJN.pdf` / `flyer-A5-verso-CMJN.pdf` | Les mêmes pages en fichiers séparés, si Vistaprint demande le recto et le verso séparément. |
| `flyer-A5-recto-300dpi.jpg` / `flyer-A5-verso-300dpi.jpg` | Version image, en secours si l'import du PDF pose problème. |
| `apercu-recto-verso.png` | Aperçu pour voir le résultat après coupe, sans le fond perdu. Ne pas imprimer. |

## Caractéristiques techniques

- **Format fini :** A5, 148 × 210 mm.
- **Taille du document :** 154 × 216 mm. Le fond perdu de 3 mm par côté est celui demandé par Vistaprint.
  - Les fonds (bordeaux, crème) vont jusqu'au bord du fond perdu, donc il n'y aura pas de liseré blanc après la coupe.
- **Zone de sécurité :** tous les textes, le logo et le QR code sont au moins à 6 mm à l'intérieur de la ligne de coupe.
- **Couleurs :** CMJN. Le PDF contient aussi une TrimBox et une BleedBox.
- **Polices :** incorporées (Italiana, Tenor Sans, Pinyon Script), comme sur le site.
- **Photos :** photos retouchées du site, 350 dpi minimum à la taille d'impression.
  - Au verso, les vignettes sont en format portrait (4:5), recadrées une à une pour que chaque produit soit visible en entier.
- **QR code :** testé, il ouvre https://linstantg.com. Il mesure 2,4 cm, une taille largement lisible pour un QR code aussi simple.

## Commander sur Vistaprint

1. Allez dans **Flyers** et choisissez le format **A5 (14,8 × 21 cm)** en **recto-verso**.
2. Papier conseillé : **mat, 250 g/m² (premium)**. Le mat rend le bordeaux plus profond, évite les reflets et fait plus haut de gamme. Le 170 g/m² est un bon compromis si le budget est serré.
3. Choisissez **« Importer votre design »**, puis importez `flyer-A5-recto-verso-CMJN.pdf`.
4. Dans l'aperçu, vérifiez trois points :
   - la photo de fond remplit bien tout le cadre ;
   - aucun texte ne déborde de la ligne de sécurité ;
   - le recto est bien la face bordeaux avec le gâteau.

   N'utilisez pas les options « ajuster » ou « redimensionner » : le fichier est déjà à la bonne taille.
5. Validez la maquette, puis commandez.

## Régénérer le flyer

Les scripts sont dans `source/`.

- `build.mjs` compose le flyer en HTML, puis Chromium le convertit en PDF.
- `finalize.py` recadre le PDF au format exact, le convertit en CMJN avec Ghostscript et pose les boîtes de coupe.

Dépendances : `qrcode` (npm), Playwright, Ghostscript, `pypdf`, `numpy`, `Pillow`.
