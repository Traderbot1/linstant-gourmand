"""Dossier de présentation (PDF A4 paysage) à partir des rendus. python dossier.py <out>"""
import base64, io, os, subprocess, sys
from PIL import Image
out = os.path.abspath(sys.argv[1]); R = out+'/rendus/'; W = out+'/_web'; os.makedirs(W, exist_ok=True)
FN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
def im(n, w=1500):
    a = Image.open(R+n+'.png').convert('RGB'); a.thumbnail((w, w)); p = f'{W}/{n}.jpg'; a.save(p, quality=88, subsampling=0); return 'file://'+p
FACES = [('dessus', 'Dessus'), ('avant', 'Avant'), ('arriere', 'Arrière'), ('dessous', 'Dessous'), ('gauche', 'Côté gauche'), ('droite', 'Côté droit')]
def faces(bid, titre, note):
    f = {k: im(f'face-{bid}-{k}', 1100) for k, _ in FACES}
    return f'''<section class="p faces"><header><h2>{titre}</h2><p>Toutes les faces</p></header>
    <div class="g"><figure class="big"><img src="{f['dessus']}"><figcaption>Dessus</figcaption></figure><figure class="big"><img src="{f['dessous']}"><figcaption>Dessous</figcaption></figure>
    {''.join(f'<figure class="s"><img src="{f[k]}"><figcaption>{l}</figcaption></figure>' for k, l in FACES if k not in ('dessus', 'dessous'))}</div><p class="note">{note}</p></section>'''
def duo(titre, sub, a, b, pts):
    return f'''<section class="p duo"><header><h2>{titre}</h2><p>{sub}</p></header><div class="d"><img src="{im(a, 1600)}"><img src="{im(b, 1600)}"></div><ul>{''.join(f'<li><b>{x}</b>{y}</li>' for x, y in pts)}</ul></section>'''
html = f'''<!doctype html><html lang="fr"><meta charset="utf-8"><style>
@font-face{{font-family:It;src:url(file://{FN}/italiana.ttf)}}@font-face{{font-family:Te;src:url(file://{FN}/tenor-sans.ttf)}}@font-face{{font-family:Pi;src:url(file://{FN}/pinyon-script.ttf)}}
@page{{size:297mm 210mm;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}body{{font:10.5pt/1.5 Te;color:#4c1212;-webkit-print-color-adjust:exact}}
.p{{position:relative;width:297mm;height:210mm;overflow:hidden;break-after:page;background:#fdf7ec;padding:13mm 16mm}}.p:last-child{{break-after:auto}}
h2{{font:400 25pt/1.1 It}}header{{display:flex;align-items:baseline;gap:6mm;border-bottom:.3mm solid #d9b26a;padding-bottom:3mm;margin-bottom:6mm}}header p{{color:#89564c;font-size:11pt}}
.cover{{padding:0;background:#4c1212}}.cover img{{width:100%;height:100%;object-fit:cover}}.cover div{{position:absolute;left:16mm;top:15mm}}.cover h1{{font:400 38pt/1.05 It}}.cover p{{font:22pt/1.2 Pi;color:#89564c;margin-top:1mm}}
.d{{display:grid;grid-template-columns:1fr 1fr;gap:6mm}}.d img{{width:100%;height:112mm;object-fit:cover;border-radius:2mm}}.duo ul{{list-style:none;display:grid;grid-template-columns:repeat(4,1fr);gap:7mm;margin-top:8mm}}.duo li{{font-size:11.5pt;line-height:1.45}}.duo b{{display:block;font:400 13pt/1.2 It;margin-bottom:1.2mm;color:#4c1212}}
.g{{display:grid;grid-template-columns:repeat(12,1fr);gap:4mm 5mm}}.g .big{{grid-column:span 6}}.g .s{{grid-column:span 3}}.g .big img{{height:86mm}}.g .s img{{height:auto}}.g img{{width:100%;object-fit:cover;border-radius:2mm;display:block}}figcaption{{font-size:9.5pt;color:#89564c;margin-top:1.2mm;text-align:center}}.note{{position:absolute;left:16mm;right:16mm;bottom:9mm;font-size:9.5pt;color:#69302c}}
table{{width:100%;border-collapse:collapse;font-size:10.8pt;line-height:1.42}}th{{text-align:left;font:400 12pt It;padding:2mm 3mm;border-bottom:.4mm solid #d9b26a}}td{{padding:2.5mm 3mm;border-bottom:.2mm solid #ead2b0;vertical-align:top}}td:first-child{{font:400 12.5pt/1.25 It;white-space:nowrap}}tr.r td{{background:#f6e5cc}}
.c{{display:grid;grid-template-columns:1fr 1fr;gap:8mm 14mm}}.c li{{list-style:none;padding-left:9mm;position:relative;font-size:12pt}}.c li:before{{content:"";position:absolute;left:0;top:.8mm;width:4.4mm;height:4.4mm;border:.35mm solid #4c1212;border-radius:.6mm}}.c b{{font:400 13pt/1.3 It;display:block}}
</style>
<section class="p cover"><img src="{im('0-la-gamme', 2000)}"><div><h1>Les boîtes<br>L’instant Gourmand</h1><p>projet pour Jihene</p></div></section>
<section class="p"><header><h2>La gamme</h2><p>Une seule identité, quatre formats</p></header><table>
<tr><th>Boîte</th><th>Dimensions utiles</th><th>Pour quoi</th><th>Pourquoi ce format</th></tr>
<tr><td>Coffret 16 pièces</td><td>20 × 20 × 5 cm</td><td>16 mignardises (4 × 4) en caissettes de 4,5 cm maximum</td><td>Format courant de la pâtisserie française : caissettes, papier et sacs faciles à trouver.</td></tr>
<tr><td>Coffret 9 pièces</td><td>15 × 15 × 5 cm</td><td>9 mignardises (3 × 3), cadeau d’invité, découverte</td><td>Même hauteur et même design que le grand coffret.</td></tr>
<tr><td>Box bento cake</td><td>16 × 16 × 10 cm</td><td>Bento cake de 10 à 12 cm de diamètre, 9 cm de haut maximum, décor compris</td><td>Taille la plus courante du marché pour ce gâteau.</td></tr>
<tr><td>Fourreau</td><td>Pour une boîte blanche de 20 × 20 × 5 cm</td><td>Habille une boîte alimentaire du commerce</td><td>La solution la moins chère pour commencer en petite quantité.</td></tr>
<tr><td>Sticker sceau</td><td>6 cm de diamètre</td><td>Grandes boîtes à gâteau blanches, sacs, ballotins</td><td>Une grande boîte à gâteau imprimée coûte cher ; un ruban et le sceau doré suffisent.</td></tr>
</table><p class="note">Le design : bordeaux mat, dorure à chaud, étoile à huit branches et motif zellige ton sur ton, clin d’œil à la Tunisie. Le fond est crème ; l’intérieur reste blanc, sans encre au contact des pâtisseries.</p></section>
{duo('Coffret 16 pièces', '20 × 20 × 5 cm', '1-coffret-16-ferme', '1-coffret-16-ouvert', [('Couvercle', 'Bordeaux mat, logo et étoile en dorure à chaud, motif zellige ton sur ton.'), ('Fond', 'Crème, motif discret. Une bande dépasse sous le couvercle.'), ('À l’ouverture', '« Savourez l’instant » apparaît quand on soulève le couvercle.'), ('Intérieur', 'Blanc et non imprimé. 4 × 4 caissettes.')])}
{faces('1-coffret-16-pieces', 'Coffret 16 pièces', 'Dessous : lignes à remplir à la main (date, conservation, allergènes). L’espace libre en bas à droite est réservé au logo de tri Triman, obligatoire en France.')}
{duo('Coffret 9 pièces', '15 × 15 × 5 cm', '2-coffret-9-ferme', '2-coffret-9-ouvert', [('Même design', 'Mis à l’échelle du petit format.'), ('Usage', 'Cadeau d’invité, découverte, petite attention.'), ('À l’ouverture', '« Savourez l’instant », comme sur le grand coffret.'), ('Intérieur', 'Blanc et non imprimé. 3 × 3 caissettes.')])}
{faces('2-coffret-9-pieces', 'Coffret 9 pièces', 'Avec le couvercle posé, on voit 1,5 cm du fond crème.')}
{duo('Box bento cake', '16 × 16 × 10 cm', '3-box-bento-fermee', '3-box-bento-ouverte', [('Couvercle', 'Le même que les coffrets, pour une gamme cohérente.'), ('Fond haut', 'Crème à motif zellige, parois doubles à l’avant et à l’arrière.'), ('Message', '« Petit gâteau, grand instant », visible même boîte fermée.'), ('Intérieur', 'Blanc et non imprimé. Gâteau sur son support.')])}
{faces('3-box-bento-cake', 'Box bento cake', 'Hauteur totale fermée : environ 10 cm.')}
{duo('Fourreau et sticker', 'Pour démarrer sans gros budget', '4-fourreau', '5-sticker-boite-gateau', [('Fourreau', 'Glisse autour d’une boîte pâtissière blanche de 20 × 20 × 5 cm.'), ('Contact alimentaire', 'Le fourreau ne touche pas les gâteaux : c’est la boîte blanche, déjà certifiée, qui les protège.'), ('Sticker doré', '6 cm, pour les grandes boîtes à gâteau. Montré ici en 8 cm avec un ruban doré.'), ('Petites quantités', 'On adapte le stock de boîtes blanches au fil des commandes.')])}
{faces('4-fourreau-boite-standard', 'Fourreau', 'Les côtés avant et arrière laissent voir la boîte blanche.')}
<section class="p"><header><h2>Où les imprimer</h2><p>Prix relevés en ligne en décembre 2026, à confirmer par devis</p></header><table>
<tr><th>Fournisseur</th><th>Ce qu’il propose</th><th>Minimum</th><th>Prix repéré (HT)</th><th>Avis</th></tr>
<tr class="r"><td>Boîte blanche + fourreau</td><td>Boîte alimentaire 20 × 20 × 5 du commerce, fourreau imprimé chez Realisaprint</td><td>50 boîtes blanches</td><td>Boîte : 0,14 à 0,24 €<br>Fourreau : dès 0,28 € en grande quantité</td><td>Le meilleur départ : peu de stock, règle alimentaire déjà réglée.</td></tr>
<tr class="r"><td>Realisaprint (France)</td><td>Boîte gâteau et coffrets sur mesure, carton alimentaire à contact direct, soft touch, dorure à chaud or</td><td>25</td><td>Dès 1,20 €, tarif exact avec un compte professionnel</td><td>Premier choix pour les coffrets imprimés.</td></tr>
<tr class="r"><td>Arteca (Espagne)</td><td>Coffrets rigides sur mesure, couvercle et fond, marquage à chaud</td><td>100</td><td>1,79 € en 20 × 10 × 4, hors impression</td><td>Le plus luxueux. Demander un devis et vérifier le contact alimentaire.</td></tr>
<tr><td>Saxoprint</td><td>Couvercle et fond sur mesure, carton 350 g</td><td>100</td><td>3 335 € les 1 000 en 20 × 20 × 5, sans dorure</td><td>Dorure limitée aux traits de 1 mm : nos traits fins ne passent pas.</td></tr>
<tr><td>Vistaprint</td><td>Cubes alimentaires de 3,4 à 7 cm, boîtes coulissantes jusqu’à 16 × 16 × 3 ou 15 × 15 × 8 cm</td><td>5 ou 25</td><td>Non relevé</td><td>Pas de 20 × 20 et pas de dorure proposée. À garder pour les stickers.</td></tr>
<tr><td>Alibaba, AliExpress</td><td>Coffrets rigides dorés</td><td>300 à 500 (parfois 100)</td><td>1,40 à 3,50 $, hors transport et taxes</td><td>À partir de 500 boîtes seulement, avec échantillon et certificat alimentaire européen.</td></tr></table></section>
<section class="p"><header><h2>À valider avec Jihene</h2><p>Avant de lancer l’impression</p></header><ul class="c">
<li><b>Le design</b>Couleurs, étoile, motif zellige, textes des côtés.</li><li><b>Les messages</b>« Savourez l’instant », « Petit gâteau, grand instant », « Merci, et belle dégustation ».</li>
<li><b>Les dimensions</b>Mesurer ses vraies caissettes et la hauteur de ses bento cakes décorés.</li><li><b>Les quantités</b>Combien de coffrets par mois ? C’est ce qui décide entre fourreau et boîte complète.</li>
<li><b>Le dessous</b>Les lignes date, conservation et allergènes lui conviennent-elles ?</li><li><b>Le contact alimentaire</b>Demander à l’imprimeur la déclaration de conformité (règlement CE 1935/2004).</li>
<li><b>Le tri</b>Ajouter le logo Triman et la consigne de tri dans l’espace réservé.</li><li><b>Un exemplaire test</b>Toujours commander un échantillon avant la série.</li></ul></section></html>'''
open(W+'/dossier.html', 'w').write(html)
js = f'''const {{chromium}}=await import('/opt/node-tools/node_modules/playwright/index.mjs');const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{W}/dossier.html',{{waitUntil:'networkidle'}});await p.evaluate(()=>document.fonts.ready);
const o=await p.evaluate(()=>[...document.querySelectorAll('.p')].map((s,i)=>{{const r=s.getBoundingClientRect();let m=0;s.querySelectorAll('table,ul,.g,.d').forEach(e=>m=Math.max(m,e.getBoundingClientRect().bottom-r.top));return [i+1,Math.round(m/r.height*210)]}}));console.log('bas du contenu (mm sur 210) :',JSON.stringify(o));
await p.pdf({{path:'{out}/dossier-jihene.pdf',width:'297mm',height:'210mm',printBackground:true,preferCSSPageSize:true}});await b.close();'''
open(W+'/pdf.mjs', 'w').write(js); subprocess.run(['node', W+'/pdf.mjs'], check=True)
