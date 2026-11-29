// Page Événements : visionneuse des photos (<dialog> natif, clavier et balayage).
import { initCommon, lenis } from './common.js';

initCommon();

const box = document.querySelector('.ev-lightbox');
const pic = box.querySelector('img');
const cap = box.querySelector('.ev-lightbox__cap');
const tiles = [...document.querySelectorAll('.ev-tile')];
let current = 0;

function show(i) {
  current = (i + tiles.length) % tiles.length;
  const t = tiles[current];
  pic.src = t.dataset.full;
  pic.alt = t.dataset.alt;
  cap.textContent = t.dataset.alt;
}
tiles.forEach((t, i) =>
  t.addEventListener('click', () => {
    show(i);
    box.showModal();
    lenis?.stop();
  }),
);
box.addEventListener('close', () => lenis?.start());
box.querySelector('.ev-lightbox__close').addEventListener('click', () => box.close());
box.querySelector('.ev-lightbox__nav--prev').addEventListener('click', () => show(current - 1));
box.querySelector('.ev-lightbox__nav--next').addEventListener('click', () => show(current + 1));
box.addEventListener('click', (e) => e.target === box && box.close());
box.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowRight') show(current + 1);
  if (e.key === 'ArrowLeft') show(current - 1);
});
let x0 = null;
box.addEventListener('touchstart', (e) => (x0 = e.touches[0].clientX), { passive: true });
box.addEventListener('touchend', (e) => {
  if (x0 === null) return;
  const dx = e.changedTouches[0].clientX - x0;
  if (Math.abs(dx) > 50) show(current + (dx < 0 ? 1 : -1));
  x0 = null;
});
