# Carte A5 avec dorure, L'instant Gourmand (Vistaprint, cartes postales premium)

![Aperçu avec simulation de la dorure](apercu-dorure.png)

L'aperçu simule l'effet doré ; le vrai rendu dépend de la lumière et du papier.

## Zones dorées (recto uniquement)

- **Le sceau** « Fait maison · Sur commande · Sur mesure » :
  - agrandi à 32 mm ;
  - posé sur un médaillon bordeaux ;
  - anneaux, texte et monogramme « iG » en or.
- **Le logo :** le monogramme et « L'instant Gourmand ».
  - Le petit slogan « Douceur & Saveur » et ses filets restent imprimés en crème : ils sont trop fins pour la dorure.
- **Surface dorée :** 0,7 % du recto. Vistaprint conseille de doser la dorure (le relief est limité à 25 % du recto).
- **Sous la dorure :** les zones dorées sont aussi imprimées en or dans le fichier couleur.
  - Vistaprint donne à la dorure la couleur du dessin.
  - Si un délié très fin n'accroche pas la dorure, il reste quand même doré à l'impression.

## Fichiers

| Fichier | Usage |
|---|---|
| `carte-A5-dorure-recto-verso-CMJN.pdf` | **Fichier principal à importer.** Page 1 = recto, page 2 = verso. |
| `carte-A5-dorure-recto-CMJN.pdf` / `-verso-CMJN.pdf` | Recto et verso séparés, si demandé. |
| `dorure-masque-recto.pdf` | **Masque de dorure** vectoriel. Noir = doré, blanc = rien. Même taille que le recto, aligné au micron près. |
| `dorure-masque-recto-1200dpi.png` | Même masque en image noir et blanc, 1200 dpi. |
| `dorure-calque-recto-600dpi.png` | Seulement les éléments dorés, en or sur fond transparent. Pour un import « par calque ». |
| `carte-A5-dorure-*-300dpi.jpg` | Versions image, en secours. |
| `apercu-dorure.png` | Aperçu de contrôle. Ne pas imprimer. |

## Caractéristiques techniques

- **Format fini :** A5, 148 × 210 mm.
  - Le document fait 154 × 216 mm, avec un fond perdu de 3 mm par côté.
  - Choisir l'orientation **verticale**.
- **Couleurs :** CMJN. Le masque de dorure est en niveaux de gris, avec un noir pur.
- **Polices :** incorporées.
- **Photos :** 350 dpi minimum.
- **Traits dorés :** environ 0,2 à 0,4 mm.
  - Le masque déborde d'environ 0,04 mm par côté, pour que les déliés les plus fins accrochent la dorure.
- **Texte du sceau :** environ 8 pt en capitales.
  - Vistaprint conseille 10 pt pour la lisibilité, mais ce texte reste lisible car il est court, en capitales et en or sur fond sombre.
- **QR code :** testé, il ouvre https://linstantg.com.

## Commander sur Vistaprint

1. Allez dans **Cartes postales premium** et choisissez :
   - l'orientation **Verticale** ;
   - le format **A5 (148 × 210 mm)** ;
   - la finition **effet métallisé** (dorure), couleur **or**.
2. Papier :
   - **Soft touch** si la dorure est proposée sur ce papier ;
   - sinon **Mat premium**.
3. Importez `carte-A5-dorure-recto-verso-CMJN.pdf`.
4. Vistaprint demande ensuite où mettre la dorure. Selon ce qu'il propose :
   - **Fichier de dorure ou masque :** importez `dorure-masque-recto.pdf` ou `dorure-masque-recto-1200dpi.png`.
   - **Calque séparé :** importez `dorure-calque-recto-600dpi.png`.
   - **Choix « texte / images / les deux » :** demandez un réglage manuel, ou importez le masque si l'option existe. La détection automatique dorerait trop d'éléments.
5. Dans l'aperçu, vérifiez que **seuls le sceau et le logo** sont dorés.

## Régénérer

Lancez `node source/build.mjs <dossier> dorure`, puis `python3 source/finalize.py` :
- avec le PDF couleur, sans option, pour le fichier CMJN ;
- avec le masque et l'option `gray` pour le masque de dorure.
