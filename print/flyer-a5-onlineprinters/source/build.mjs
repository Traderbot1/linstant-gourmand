// Flyer A5 recto-verso L'instant Gourmand — fichier d'impression Vistaprint.
// Format fini 148 × 210 mm, fond perdu 3 mm par côté → document 154 × 216 mm.
import { mkdirSync, readFileSync, writeFileSync, copyFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
const require = createRequire(import.meta.url);
const QR = require('qrcode');
const REPO = '/home/user/linstant-gourmand';
const sharp = (await import(`${REPO}/node_modules/sharp/lib/index.js`)).default;
const { chromium } = await import('/opt/node-tools/node_modules/playwright/index.mjs');

const OUT = resolve(process.argv[2]);
// '' = flyer simple · 'dorure' = or imprimé sous la dorure + masque séparé (Vistaprint)
// 'op' = Onlineprinters : rien d'imprimé sous la dorure, masque fusionné ensuite en couleur spéciale « foil »
const MODE = process.argv[3] || '';
const FOIL = MODE === 'dorure' || MODE === 'op';
const A = `${OUT}/assets`;
mkdirSync(A, { recursive: true });

const DPI = 350;
const px = (mm) => Math.round((mm * DPI) / 25.4);

// Photos sources (sans filigrane), recadrées à la taille d'impression exacte, > 300 dpi
async function photo(name, wmm, hmm, position = 'centre') {
  const file = `${A}/${name}-${wmm}x${hmm}.jpg`;
  await sharp(`${REPO}/photos/${name}.jpg`)
    .resize(px(wmm), px(hmm), { fit: 'cover', position, kernel: 'lanczos3' })
    .sharpen({ sigma: 0.6 })
    .jpeg({ quality: 94, chromaSubsampling: '4:4:4' })
    .withMetadata({ density: DPI })
    .toFile(file);
  return file;
}

const HERO = { w: 94, h: 124 };
const hero = await photo('bento-couronne-perles', HERO.w, HERO.h, 'centre');
// Vignettes du verso : format portrait 4:5 pour montrer chaque produit en entier.
// crop = zone [x, y, largeur, hauteur] de la photo source (px), au même ratio que la vignette.
const TILE = { w: 41.3, img: 38.5 * 1.25 };
async function tile(src, crop, out) {
  const file = `${A}/${out}-tile.jpg`;
  await sharp(src)
    .extract({ left: crop[0], top: crop[1], width: crop[2], height: crop[3] })
    .resize(px(38.5), px(TILE.img), { fit: 'cover', kernel: 'lanczos3' })
    .sharpen({ sigma: 0.6 })
    .jpeg({ quality: 94, chromaSubsampling: '4:4:4' })
    .withMetadata({ density: DPI })
    .toFile(file);
  return file;
}
const tiles = [
  [`${REPO}/public/img/gateau-initiales-dorees-1400.webp`, [89, 0, 1142, 1428], 'Gâteaux', 'sur mesure'],
  [`${REPO}/photos/bento-nuage-blanc.jpg`, [0, 110, 1337, 1671], 'Bento cakes', 'format cadeau'],
  [`${REPO}/photos/trompe-loeil-framboise.jpg`, [61, 0, 1440, 1800], 'Trompe-l’<i class="oe">o</i>e' + 'il', 'signatures'],
  [`${REPO}/photos/tunis-presentoir-dore.jpg`, [10, 0, 1440, 1800], 'Douceurs', 'tunisiennes'],
  [`${REPO}/photos/sale-plateau-signature.jpg`, [153, 0, 1440, 1800], 'Salé', 'plateaux & buffets'],
  [`${REPO}/photos/jus-kiwi-banane.jpg`, [2, 0, 1440, 1800], 'Jus', 'frais & maison'],
];
const tileFiles = [];
for (const [src, crop] of tiles) tileFiles.push(await tile(src, crop, src.split('/').pop().split('.')[0]));

// Dégradés de fond rendus en images 300 dpi (les dégradés CSS sortent en basse résolution dans le PDF)
async function radial(file, wmm, hmm, cx, cy, rx, ry, stops) {
  const W = Math.round(wmm / 25.4 * 300), H = Math.round(hmm / 25.4 * 300);
  const buf = Buffer.alloc(W * H * 3);
  const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const st = stops.map(([t, c]) => [t, hex(c)]);
  let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647 - 0.5);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const t = Math.min(1, Math.hypot((x / W - cx) / rx, (y / H - cy) / ry));
    let k = 0; while (k < st.length - 2 && t > st[k + 1][0]) k++;
    const [t0, c0] = st[k], [t1, c1] = st[k + 1], f = (t - t0) / (t1 - t0);
    for (let c = 0; c < 3; c++) buf[(y * W + x) * 3 + c] = Math.max(0, Math.min(255, Math.round(c0[c] + (c1[c] - c0[c]) * f + rnd() * 1.2)));
  }
  await sharp(buf, { raw: { width: W, height: H, channels: 3 } }).jpeg({ quality: 92, chromaSubsampling: '4:4:4' }).withMetadata({ density: 300 }).toFile(file);
  return file;
}
// radial-gradient(120% 80% at 50% 38%) sur la page 160 × 222 mm
const gradRecto = await radial(`${A}/grad-recto.jpg`, 160, 222, 0.5, 0.38, 1.2, 0.8, [[0, '#5a1818'], [0.45, '#4c1212'], [1, '#2e0909']]);
// radial-gradient(120% 140% at 30% 0%) sur le bandeau 162 × 62,5 mm
const gradBand = await radial(`${A}/grad-band.jpg`, 162, 62.5, 0.3, 0, 1.2, 1.4, [[0, '#5a1818'], [0.55, '#4c1212'], [1, '#2e0909']]);

// QR code vectoriel (bordeaux sur crème), correction M
const qr = await QR.toString('https://linstantg.com', { type: 'svg', errorCorrectionLevel: 'M', margin: 0, color: { dark: '#4c1212', light: '#0000' } });

const svgInline = (f, color) => readFileSync(`${REPO}/public/brand/${f}`, 'utf8').replace(/<title>.*?<\/title>/, '').replace('<svg ', `<svg style="color:${color}" `);
// Logo découpé : nom + monogramme (dorés) / slogan « Douceur & Saveur » et ses filets (trop fins pour la dorure)
const logoFoil = (() => {
  const src = readFileSync(`${REPO}/public/brand/logo.svg`, 'utf8');
  const vb = src.match(/viewBox="([^"]+)"/)[1];
  const paths = [...src.matchAll(/<path[^>]*\/>/g)].map((m) => m[0]);
  const TAG = new Set([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 34, 35]);
  const tag = paths.filter((_, i) => TAG.has(i)).join('');
  const main = paths.filter((_, i) => !TAG.has(i)).join('');
  if (paths.length !== 36) throw new Error('logo.svg a changé : ' + paths.length + ' tracés');
  return `<svg viewBox="${vb}" fill="currentColor"><g class="foil">${main}</g><g class="tag">${tag}</g></svg>`;
})();
const font = (f) => `${REPO}/node_modules/@fontsource/${f}/files/${f}-latin-400-normal.woff2`;
const url = (f) => `file://${f}`;

const ICON = {
  phone: '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M6.6 10.8a15.2 15.2 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>',
  wa: '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1 2.7c.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg>',
  ig: '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 8.2a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zM17.2 5.6a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4zM21.9 7.1c-.1-1.6-.4-3-1.6-4.2S17.5 1.3 15.9 1.2C14.3 1.1 9.7 1.1 8.1 1.2 6.5 1.3 5.1 1.6 3.9 2.8S2.3 5.6 2.2 7.1c-.1 1.6-.1 6.2 0 7.8.1 1.6.4 3 1.6 4.2s2.6 1.5 4.2 1.6c1.6.1 6.2.1 7.8 0 1.6-.1 3-.4 4.2-1.6s1.5-2.6 1.6-4.2c.1-1.6.1-6.2.3-7.8zm-2.2 9.6a3.2 3.2 0 0 1-1.8 1.8c-1.3.5-4.3.4-5.7.4s-4.4.1-5.7-.4a3.2 3.2 0 0 1-1.8-1.8c-.5-1.3-.4-4.3-.4-5.7s-.1-4.4.4-5.7A3.2 3.2 0 0 1 6.5 3.5c1.3-.5 4.3-.4 5.7-.4s4.4-.1 5.7.4a3.2 3.2 0 0 1 1.8 1.8c.5 1.3.4 4.3.4 5.7s.1 4.4-.4 5.7z"/></svg>',
  fb: '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.4 2.9h-2.3v7A10 10 0 0 0 22 12z"/></svg>',
  mail: '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M20 4H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zm0 4.2-8 5-8-5V6l8 5 8-5z"/></svg>',
  web: '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm6.9 6h-2.9a15.6 15.6 0 0 0-1.4-3.6A8 8 0 0 1 18.9 8zM12 4c.8 1.2 1.5 2.5 1.9 4h-3.8c.4-1.4 1.1-2.8 1.9-4zM4.3 14a8.2 8.2 0 0 1 0-4h3.4a16.5 16.5 0 0 0 0 4zm.8 2h2.9c.3 1.3.8 2.5 1.4 3.6A8 8 0 0 1 5.1 16zM8 8H5.1a8 8 0 0 1 4.3-3.6C8.8 5.5 8.3 6.7 8 8zm4 12c-.8-1.2-1.5-2.5-1.9-4h3.8c-.4 1.4-1.1 2.8-1.9 4zm2.3-6H9.7a14.7 14.7 0 0 1 0-4h4.6a14.7 14.7 0 0 1 0 4zm.3 5.6c.6-1.1 1.1-2.3 1.4-3.6h2.9a8 8 0 0 1-4.3 3.6zm1.7-5.6a16.5 16.5 0 0 0 0-4h3.4a8.2 8.2 0 0 1 0 4z"/></svg>',
};

// Sceau circulaire (texte sur cercle + monogramme), comme sur le site
const seal = (d, color, bg) => `
<svg class="seal" viewBox="0 0 100 100" style="width:${d}mm;height:${d}mm">
  <defs><path id="c" d="M50,50 m-37,0 a37,37 0 1,1 74,0 a37,37 0 1,1 -74,0"/></defs>
  <circle cx="50" cy="50" r="49" fill="${bg}"/>
  <circle cx="50" cy="50" r="46" fill="none" stroke="${color}" stroke-width=".6"/>
  <circle cx="50" cy="50" r="28" fill="none" stroke="${color}" stroke-width=".6"/>
  <text fill="${color}" font-family="Tenor Sans" font-size="8.2"><textPath href="#c" textLength="226" lengthAdjust="spacing">FAIT MAISON • SUR COMMANDE • SUR MESURE •</textPath></text>
  <text x="50" y="58" text-anchor="middle" fill="${color}" font-family="Pinyon Script" font-size="25">iG</text>
</svg>`;

// Sceau pour la dorure : médaillon bordeaux imprimé, anneaux / texte / monogramme dorés (traits ≥ 0,2 mm)
const sealFoil = (d) => `
<div class="seal-wrap" style="width:${d}mm;height:${d}mm">
<svg class="seal" viewBox="0 0 100 100" style="width:${d}mm;height:${d}mm">
  <defs><path id="cf" d="M50,50 m-35.6,0 a35.6,35.6 0 1,1 71.2,0 a35.6,35.6 0 1,1 -71.2,0"/></defs>
  <circle class="disc" cx="50" cy="50" r="49.6"/>
  <g class="foil" fill="none" stroke="currentColor">
    <circle cx="50" cy="50" r="48.2" stroke-width="1.3"/>
    <circle cx="50" cy="50" r="30.2" stroke-width=".9"/>
  </g>
  <text class="foil" fill="currentColor" font-family="Tenor Sans" font-size="8.6"><textPath href="#cf" textLength="221" lengthAdjust="spacing">FAIT MAISON • SUR COMMANDE • SUR MESURE •</textPath></text>
  <text class="foil" x="50" y="59.5" text-anchor="middle" fill="currentColor" font-family="Pinyon Script" font-size="28">iG</text>
</svg></div>`;
const SEAL = 32;

const html = (mask = false) => `<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
@font-face{font-family:'Italiana';src:url('${url(font('italiana'))}')}
@font-face{font-family:'Tenor Sans';src:url('${url(font('tenor-sans'))}')}
@font-face{font-family:'Pinyon Script';src:url('${url(font('pinyon-script'))}')}
@page{size:160mm 222mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
:root{--b9:#4c1212;--b95:#2e0909;--b7:#69302c;--cr:#fbefdc;--cr2:#f6e5cc;--gold:#d9b26a;--gold2:#f2d59a;--cacao:#89564c}
html,body{width:160mm}
.mk{position:absolute;z-index:10;width:.5mm;height:.5mm;background:#f0f}
.in{position:absolute;left:3mm;top:3mm;width:154mm;height:216mm}
.oe{font-style:normal;letter-spacing:-.13em}
.dia{display:inline-block;width:1.5mm;height:1.5mm;background:var(--gold);transform:rotate(45deg);margin:0 1.6mm .25mm;vertical-align:middle}
body{font-family:'Tenor Sans',sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{position:relative;width:160mm;height:222mm;overflow:hidden;page-break-after:always;break-after:page}
.page:last-child{page-break-after:auto;break-after:auto}
/* ───────── RECTO ───────── */
.recto{background:#3d0e0e url('${url(gradRecto)}') 0 0/100% 100% no-repeat;color:var(--cr);text-align:center}
.recto .rule{position:absolute;left:9mm;right:9mm;top:9mm;bottom:9mm;border:.25mm solid rgba(217,178,106,.55);border-radius:2mm}
.recto .rule::after{content:'';position:absolute;inset:1.2mm;border:.12mm solid rgba(217,178,106,.35);border-radius:1.4mm}
.recto .logo{position:absolute;top:15mm;left:50%;transform:translateX(-50%);width:66mm}
.recto .logo svg{width:100%;height:auto;display:block}
.recto .kicker{position:absolute;top:37.5mm;left:0;right:0;font-size:6.6pt;letter-spacing:.32em;text-transform:uppercase;color:var(--gold2)}
.hero{position:absolute;top:44mm;left:calc(50% - ${HERO.w / 2}mm);width:${HERO.w}mm;height:${HERO.h}mm}
.hero::before{content:'';position:absolute;inset:-2.4mm;border:.3mm solid var(--gold);border-radius:4.4mm}
.hero img{width:100%;height:100%;object-fit:cover;border-radius:3mm;display:block;box-shadow:0 2mm 6mm rgba(0,0,0,.35)}
.recto .seal{position:absolute;top:${44 + HERO.h - 19}mm;left:calc(50% + ${HERO.w / 2 - 15}mm)}
.recto h1{position:absolute;top:174mm;left:0;right:0;font-family:'Italiana',serif;font-weight:400;font-size:25pt;line-height:1;letter-spacing:.02em}
.recto .script{position:absolute;top:184mm;left:0;right:0;font-family:'Pinyon Script',cursive;font-size:19pt;color:var(--gold);line-height:1}
.recto .foot{position:absolute;top:197.5mm;left:0;right:0;font-size:6.4pt;letter-spacing:.26em;text-transform:uppercase;color:var(--cr2);opacity:.92}
.recto .foot b{font-weight:400;color:var(--gold2)}
/* ───────── VERSO ───────── */
.verso{background:var(--cr);color:var(--b9)}
.verso .head{position:absolute;top:9.6mm;left:0;right:0;text-align:center}
.verso .head .s{font-family:'Pinyon Script',cursive;font-size:20pt;color:var(--cacao);letter-spacing:0;margin-right:1.2mm;vertical-align:.4mm}
.verso .head h2{font-family:'Italiana',serif;font-weight:400;font-size:24pt;letter-spacing:.04em;line-height:1}
.verso .head p{margin-top:1.6mm;font-size:6.8pt;letter-spacing:.2em;text-transform:uppercase;color:var(--b7)}
.grid{position:absolute;top:22mm;left:calc(50% - ${(3 * TILE.w + 2 * 4) / 2}mm);display:grid;grid-template-columns:repeat(3,${TILE.w}mm);gap:3.4mm 4mm}
.tile{background:#fffaf3;padding:1.4mm 1.4mm 0;border-radius:2.4mm;box-shadow:0 .5mm 2mm rgba(76,18,18,.14)}
.tile img{display:block;width:100%;height:${TILE.img}mm;object-fit:cover;border-radius:1.6mm}
.tile .t{padding:1.5mm 0 1.7mm;text-align:center;line-height:1.05}
.tile .t b{display:block;font-family:'Italiana',serif;font-weight:400;font-size:11.5pt;letter-spacing:.02em}
.tile .t span{display:block;margin-top:.5mm;font-size:5.6pt;letter-spacing:.2em;text-transform:uppercase;color:var(--cacao)}
.occ{position:absolute;top:146.6mm;left:12mm;right:12mm;text-align:center;font-size:6.9pt;letter-spacing:.06em;color:var(--b7)}

.steps{position:absolute;top:151.4mm;left:12mm;right:12mm;text-align:center;font-size:6.3pt;letter-spacing:.16em;text-transform:uppercase;color:var(--b9)}
.steps em{font-style:normal;font-family:'Italiana',serif;font-size:10pt;letter-spacing:0;color:var(--gold);margin:0 1.2mm 0 3.5mm;vertical-align:-.3mm}
.steps em:first-child{margin-left:0}
.band{position:absolute;left:-4mm;right:-4mm;bottom:-4mm;height:62.5mm;background:#4c1212 url('${url(gradBand)}') 0 0/100% 100% no-repeat;color:var(--cr)}
.band::before{content:'';position:absolute;left:0;right:0;top:0;height:.5mm;background:linear-gradient(90deg,transparent,var(--gold),transparent)}
.qr{position:absolute;left:16mm;top:7mm;width:28mm;text-align:center}
.qr .box{background:var(--cr);border-radius:2.4mm;padding:2mm;width:28mm;height:28mm}
.qr .box svg{display:block;width:100%;height:100%}
.qr p{margin-top:1.8mm;font-size:5.6pt;letter-spacing:.12em;white-space:nowrap;text-transform:uppercase;color:var(--gold2)}
.contact{position:absolute;left:51mm;right:16mm;top:6.5mm}
.contact .cta{font-family:'Italiana',serif;font-size:17pt;line-height:1}
.contact .cta2{font-family:'Pinyon Script',cursive;font-size:14pt;color:var(--gold);line-height:1;margin:.4mm 0 1.8mm}
.contact ul{list-style:none}
.contact li{display:flex;align-items:center;gap:2mm;font-size:7.6pt;line-height:1;margin-bottom:1.35mm;letter-spacing:.02em}
.contact li svg{width:3.4mm;height:3.4mm;flex:none;color:var(--gold)}
.contact li.big{font-size:10.5pt;letter-spacing:.06em}
.contact li.big svg{width:4mm;height:4mm}
.band .info{position:absolute;left:16mm;right:16mm;bottom:14mm;border-top:.2mm solid rgba(217,178,106,.45);padding-top:2mm;display:flex;justify-content:space-between;font-size:6.1pt;letter-spacing:.14em;text-transform:uppercase;color:var(--cr2)}
.band .info b{font-weight:400;color:var(--gold2)}
/* ───────── DORURE ───────── */
.recto .logo.f{width:70mm;top:14.6mm}
.recto .logo .foil{color:#ddb76e}
.recto .logo .tag{color:var(--cr2)}
.recto .kicker.f{top:38.2mm}
.seal-wrap{position:absolute;top:${44 + HERO.h - 26}mm;left:calc(50% + ${HERO.w / 2 - SEAL / 2 + 0.5}mm);border-radius:50%;box-shadow:0 1.2mm 3.5mm rgba(0,0,0,.45)}
.seal-wrap .seal{position:static;display:block}
.seal-wrap .disc{fill:#3a0c0c}
.seal-wrap .foil{color:#ddb76e}
/* Masque de dorure : noir = dorure, blanc = rien */
.mask .page{background:none!important}
.mask .page *{visibility:hidden!important;box-shadow:none!important}
.mask .foil,.mask .foil *{visibility:visible!important;color:#000!important}
.mask .mk{visibility:${MODE === 'op' ? 'hidden' : 'visible'}!important}
.op .page .foil,.op .page .foil *{visibility:hidden}
/* léger débord du masque (≈0,04 mm par côté) pour que les déliés les plus fins accrochent la dorure */
.mask .logo .foil path{stroke:#000;stroke-width:${MODE === 'op' ? 1 : .5}}
.mask .seal text.foil{stroke:#000;stroke-width:.25}
</style></head><body class="${mask ? 'mask' : MODE === 'op' ? 'op' : ''}">

<section class="page recto"><i class="mk" style="left:1mm;top:1mm"></i><i class="mk" style="left:158.5mm;top:220.5mm"></i><div class="in">
  <div class="rule"></div>
  ${FOIL ? `<div class="logo f">${logoFoil}</div>` : `<div class="logo">${svgInline('logo.svg', '#fbefdc')}</div>`}
  <p class="kicker${FOIL ? ' f' : ''}">Pâtisserie artisanale · Sur commande</p>
  <div class="hero"><img src="${url(hero)}"></div>
  ${FOIL ? sealFoil(SEAL) : seal(25, '#4c1212', '#f2d59a')}
  <h1>L’art du gâteau sur mesure</h1>
  <p class="script">pour vos plus beaux instants</p>
  <p class="foot">Gâteaux <b>·</b> Bento <b>·</b> Douceurs tunisiennes <b>·</b> Salé</p>
</div></section>

<section class="page verso"><i class="mk" style="left:1mm;top:1mm"></i><i class="mk" style="left:158.5mm;top:220.5mm"></i><div class="in">
  <div class="head"><h2><span class="s">Nos</span>Créations</h2></div>
  <div class="grid">${tiles.map(([, , t, s], i) => `<div class="tile"><img src="${url(tileFiles[i])}"><div class="t"><b>${t}</b><span>${s}</span></div></div>`).join('')}</div>
  <p class="occ">Anniversaires<i class="dia"></i>Naissances<i class="dia"></i>Mariages<i class="dia"></i>Ramadan &amp; Aïd<i class="dia"></i>Buffets &amp; événements</p>
  <p class="steps"><em>01</em>Contactez-nous<em>02</em>Personnalisez<em>03</em>Retrait à La Garenne-Colombes</p>
  <div class="band">
    <div class="qr"><div class="box">${qr}</div><p>Scannez &amp; commandez</p></div>
    <div class="contact">
      <p class="cta">Une envie, une occasion ?</p>
      <p class="cta2">Parlons de votre création</p>
      <ul>
        <li class="big">${ICON.phone}${ICON.wa}06 59 15 00 66</li>
        <li>${ICON.ig}@l_instant_gourmand9</li>
        <li>${ICON.fb}LInstantGourmand99</li>
        <li>${ICON.mail}contact.linstantgourmand@gmail.com</li>
        <li>${ICON.web}linstantg.com</li>
      </ul>
    </div>
    <div class="info"><span>Commande <b>48 h</b> min. · gâteau personnalisé <b>5 à 7 j</b></span><span>Lun – Sam · 9h – 19h</span></div>
  </div>
</div></section>
</body></html>`;

const browser = await chromium.launch();
async function render(doc, name) {
  writeFileSync(`${OUT}/${name}.html`, doc);
  const page = await browser.newPage();
  await page.goto(`file://${OUT}/${name}.html`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: `${OUT}/${name}-rgb.pdf`, width: '160mm', height: '222mm', printBackground: true, preferCSSPageSize: false });
  await page.close();
}
await render(html(), 'flyer');
// Masque de dorure : recto seul (la dorure Vistaprint n'existe qu'au recto)
if (FOIL) await render(html(true).replace(/<section class="page verso">[\s\S]*?<\/section>/, ''), 'dorure-masque');
await browser.close();
console.log('ok');
