# Boîtes L'instant Gourmand

![La gamme](visuels/0-la-gamme.jpg)

Présentation complète pour Jihene : `dossier-jihene.pdf`.

## Les formats

| Dossier | Boîte | Intérieur utile | Contenu |
|---|---|---|---|
| `1-coffret-16-pieces` | Coffret, couvercle + fond | 20 × 20 × 5 cm | 16 mignardises, caissettes de 4,5 cm maximum |
| `2-coffret-9-pieces` | Coffret, couvercle + fond | 15 × 15 × 5 cm | 9 mignardises |
| `3-box-bento-cake` | Box, couvercle + fond | 16 × 16 × 10 cm | Bento cake de 10 à 12 cm, 9 cm de haut maximum |
| `4-fourreau-boite-standard` | Fourreau | Pour une boîte blanche de 20 × 20 × 5 cm | Habille une boîte alimentaire du commerce |
| `5-sticker-sceau` | Sticker rond de 6 cm | | Grandes boîtes à gâteau, sacs, ballotins |

Il n'existe pas de dimension universelle. En France, les boîtes pâtissières courantes sont carrées (16, 18, 20, 23, 26, 28, 32 cm), en 5 ou 8 cm de haut, parfois 10 cm.

## Les fichiers

- `*-impression.pdf` : fichier pour l'imprimeur, à l'échelle 1:1.
  - CMJN, 100 % vectoriel, textes vectorisés, fond perdu de 3 mm, encrage maximum de 260 %.
  - Trois tons directs en surimpression : `foil` (dorure à chaud), `CutContour` (découpe), `Crease` (rainage).
- `*-impression-sans-dorure.pdf` et `*-dorure-seule.pdf` : les deux mêmes calques en fichiers séparés, superposables (demandé par Realisaprint). Noir = doré.
- `*-apercu.pdf` : le même que l'impression, en couleurs d'écran, pour vérifier.
- `plans-cotes.pdf` : toutes les pièces à plat avec leurs cotes.
- `visuels/` : photos 3D de chaque boîte, fermée, ouverte et face par face.
- `source/` : scripts qui génèrent tout. Les dimensions se changent dans `source/boxes.py`.

## Avant d'envoyer à l'imprimeur

**Le patron de découpe est générique.** Chaque imprimeur a le sien, avec ses languettes et ses tolérances. Il faut lui demander son gabarit pour ces dimensions, puis recaler le design dessus. Le design est construit face par face pour rendre ce recalage simple.

À compléter ou à faire valider :

1. **Gabarit** de l'imprimeur, et un exemplaire test avant la série.
2. **Contact alimentaire** : demander la déclaration de conformité (règlement CE 1935/2004). L'intérieur est laissé blanc, sans encre. Prévoir des caissettes ou un papier alimentaire.
3. **Logo Triman et consigne de tri**, obligatoires en France. La place est libre en bas à droite du dessous (44 × 16 mm). Le visuel officiel se récupère auprès de Citeo.
4. **Dorure** : traits de 0,3 mm minimum. Cela convient à la dorure à chaud classique, pas à Saxoprint, qui demande 1 mm.
5. **Fourreau** : mesurer la vraie boîte blanche avant de lancer l'impression.

## Où imprimer

Prix hors taxes relevés en ligne en décembre 2026, à confirmer par devis.

| Fournisseur | Minimum | Prix repéré | Avis |
|---|---|---|---|
| Boîte blanche 20 × 20 × 5 + fourreau imprimé | 50 boîtes blanches | Boîte 0,14 à 0,24 €. Fourreau dès 0,28 € en grande quantité (Realisaprint). | Meilleur départ en petite quantité. |
| **Realisaprint** (France) | 25 | Boîte gâteau dès 1,20 €. Tarif exact avec un compte professionnel. | Premier choix pour les coffrets : carton alimentaire de 280 g à contact direct, soft touch, dorure à chaud or, sur mesure. |
| **Arteca**, boitecloche.com (Espagne) | 100 | 1,79 € en 20 × 10 × 4 cm, hors impression | Coffrets rigides, les plus luxueux. Contact alimentaire à vérifier. |
| L'Atelier des Boîtes (France) | 150 | Sur devis | Carton rigide de 2 mm, jusqu'à 9,5 cm de haut. |
| Saxoprint | 100 | 3 335 € les 1 000 en 20 × 20 × 5 cm, sans dorure | Dorure à traits de 1 mm minimum : à écarter pour ce design. |
| Packhelp | 30 | 88,80 € les 30, en 7,4 × 22 × 7,2 cm | Autre format. |
| Vistaprint | 5 ou 25 | Non relevé | Cubes alimentaires de 3,4 à 7 cm, boîtes coulissantes jusqu'à 16 × 16 × 3 ou 15 × 15 × 8 cm. Pas de 20 × 20. |
| Alibaba | 300 à 500, parfois 100 | 1,40 à 3,50 $ hors transport et taxes | Seulement à partir de 500 boîtes. |

## Régénérer

```
pip install bpy==5.3.1 reportlab pypdf uharfbuzz fonttools segno shapely pillow numpy
export BOX_BRAND=<dépôt>/public/brand
python source/boxes.py out && python source/verif.py out      # fichiers d'impression + contrôles
python source/plans.py out out/plans-cotes.pdf
python source/textures.py out/_tex && python source/render.py out 1600 44 gamme hero16 open16 …
```
