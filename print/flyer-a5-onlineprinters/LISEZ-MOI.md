# Carte A5 avec dorure à chaud, L'instant Gourmand (Onlineprinters)

![Aperçu avec simulation de la dorure](apercu-dorure.png)

## Le fichier à envoyer

**`carte-A5-dorure-onlineprinters.pdf`**, un seul fichier qui contient tout :

- **page 1 :** le recto, avec la dorure intégrée selon la consigne Onlineprinters :
  - couleur spéciale (ton direct) nommée **`foil`** ;
  - valeur 100 % cyan ;
  - en **surimpression** ;
  - vectorielle.
- **page 2 :** le verso.

Onlineprinters détecte la couleur `foil` et applique la dorure à ces endroits. Sur son aperçu, les zones dorées apparaissent en **cyan** : c'est normal. Le cyan n'est pas imprimé, il est remplacé par la dorure.

## Produit à choisir

Sur Onlineprinters, prendre **« Cartes postales avec dorure à chaud sélective, A5 »** ou **« Flyers avec dorure à chaud sélective, A5 »**. Le produit « Cartes postales, A5 » simple n'a pas de dorure.

- Dorure **or**, au **recto** (la dorure n'est possible que sur une face).
- Orientation **portrait**.

## Caractéristiques

- **Format des données :** 152 × 214 mm, soit le format final 148 × 210 mm plus 2 mm de fond perdu, comme demandé par Onlineprinters.
- **Marge de sécurité :** textes et éléments importants à 4 mm minimum de la coupe. Ici, ils sont à 6 mm ou plus.
- **Couleurs :** CMJN.
- **Impression :** chaque face est une seule image CMJN à 800 dpi.
  - Il n'y a plus d'ombre ni de transparence vectorielle, ce qui évite l'alerte « résolution trop faible » d'Onlineprinters.
  - Les textes restent nets à 800 dpi.
- **Dorure :** vectorielle, posée par-dessus l'image.
- **Dorure :**
  - **Éléments :** le sceau « Fait maison · Sur commande · Sur mesure » (32 mm) et le logo (monogramme et « L'instant Gourmand »).
  - **Traits :** 0,25 mm minimum, sauf aux toutes petites pointes. Les déliés du logo sont légèrement épaissis pour la dorure à chaud.
  - **Surface :** environ 1 % du recto, loin de la limite de 20 %.
  - **Sous la dorure :** le fond bordeaux, pour qu'un léger décalage de calage reste invisible.
- **QR code :** testé, il ouvre https://linstantg.com.

## Régénérer

```
node source/build.mjs <dossier> op
BLEED=2 SAVEBOX=<dossier>/box.json python3 source/finalize.py <dossier>/flyer-rgb.pdf <dossier>/print-cmyk.pdf
BLEED=2 LOADBOX=<dossier>/box.json python3 source/finalize.py <dossier>/dorure-masque-rgb.pdf <dossier>/masque-gray.pdf gray
python3 source/flatten.py <dossier>/print-cmyk.pdf <dossier>/print-flat.pdf
python3 source/spot.py <dossier>/print-flat.pdf <dossier>/masque-gray.pdf carte-A5-dorure-onlineprinters.pdf
```
