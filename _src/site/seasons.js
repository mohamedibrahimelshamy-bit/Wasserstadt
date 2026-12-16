// The weather on the photo of the building, on the home page: snow falling in winter, rain on the
// glass in spring (now and then a drop runs down it), mist drifting over the river in autumn.
// Summer is clear.
// The season is picked in the head of every page (data-season on <html>) and nearly all of its
// look is CSS (assets/css/seasons.css). This file only adds the moving bits, as plain elements
// that CSS animates. When the phone or computer asks for reduced motion it adds nothing that only
// moves; the mist is still added, and CSS holds it still.

// Per season: pieces per 100 000 px² of the photo, how far one sways and drifts sideways (px), and
// its looks (classes a1, a2 ... in seasons.css). A look is a distance from the eye: its share of the
// pieces, their size (px), the seconds one takes to fall through the photo, and how see-through it
// is. The last look is the one closest to the eye.
const AIR = {
  winter: { density: 11, sway: [4, 18], drift: [-60, 20], looks: [
    { share: 0.58, size: [1.6, 3.2], time: [14, 26], o: [0.5, 0.9] },
    { share: 0.34, size: [3.4, 6.5], time: [8, 14], o: [0.6, 0.95] },
    { share: 0.08, size: [11, 24], time: [3.6, 6.5], o: [0.35, 0.6] },
  ] },
  // rain: a piece is a streak, its size is its length; it falls in a straight slant (seasons.css)
  spring: { density: 9, sway: [0, 0], drift: [0, 0], looks: [
    { share: 0.8, size: [12, 22], time: [0.75, 1.1], o: [0.22, 0.42] },
    { share: 0.2, size: [30, 46], time: [0.5, 0.7], o: [0.14, 0.24] },
  ] },
};
const between = ([a, b]) => a + Math.random() * (b - a);

function piece(air) {
  const i = document.createElement('i');
  let pick = Math.random() * air.looks.reduce((sum, l) => sum + l.share, 0), n = 0;
  while (n < air.looks.length - 1 && pick > air.looks[n].share) pick -= air.looks[n++].share;
  const look = air.looks[n];
  const t = between(look.time);
  i.className = `a${n + 1}`;
  // a negative delay starts each piece somewhere along its way, so the air is full from the start
  i.style.cssText = `--x:${(Math.random() * 108 - 4).toFixed(1)}%;--s:${between(look.size).toFixed(1)}px;--t:${t.toFixed(1)}s;--d:${(-Math.random() * t).toFixed(1)}s;`
    + `--tw:${(2.4 + Math.random() * 3).toFixed(1)}s;--sw:${between(air.sway).toFixed(0)}px;--dx:${between(air.drift).toFixed(0)}px;--o:${between(look.o).toFixed(2)}`;
  return i;
}

// Spring: the picture of the drops on the photo's glass is only fetched in spring, on the home page,
// and only the one for the size of the screen (season-defs.html)
function glass() {
  document.querySelectorAll('.season-defs feImage[data-href]').forEach((img) => {
    const media = matchMedia(img.dataset.media);
    const load = () => { if (media.matches && !img.hasAttribute('href')) img.setAttribute('href', img.dataset.href); };
    load();
    media.addEventListener('change', load);
  });
}

// Spring: now and then a drop runs down the photo's glass
function runs(photo) {
  const el = document.createElement('div');
  el.className = 'season-run';
  el.setAttribute('aria-hidden', 'true');
  for (let n = 0; n < 4; n++) {
    const i = document.createElement('i');
    const t = 16 + Math.random() * 10;
    i.style.cssText = `--x:${(8 + n * 22 + Math.random() * 14).toFixed(1)}%;--y:${(24 + Math.random() * 22).toFixed(1)}%;--len:${(90 + Math.random() * 110).toFixed(0)}px;`
      + `--t:${t.toFixed(1)}s;--d:${(-n * t / 4 - Math.random() * 3).toFixed(1)}s`;
    el.appendChild(i);
  }
  photo.after(el);
  return el;
}

// Autumn: mist over the river, two banks of it that CSS lets drift past each other
function mist(photo) {
  const el = document.createElement('div');
  el.className = 'season-shade is-mist';
  el.setAttribute('aria-hidden', 'true');
  el.append(document.createElement('i'), document.createElement('i'));
  photo.after(el);
  return el;
}

export function startSeasons() {
  const season = document.documentElement.dataset.season;
  const photo = document.getElementById('hero-img');
  if (!photo) return;
  const frame = photo.parentNode;
  // whatever moves rests while it is off the screen
  const watch = new IntersectionObserver((entries) => entries.forEach((e) => e.target.classList.toggle('is-off', !e.isIntersecting)));
  if (season === 'spring') glass();
  if (season === 'autumn') watch.observe(mist(photo));
  const air = AIR[season];
  if (!air || matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const el = document.createElement('div');
  el.className = 'season-air';
  el.setAttribute('aria-hidden', 'true');
  const count = Math.max(3, Math.min(60, Math.round((frame.clientWidth * frame.clientHeight) / 100000 * air.density)));
  for (let n = 0; n < count; n++) el.appendChild(piece(air));
  photo.after(el);
  // the pieces fall the height of the photo
  new ResizeObserver(() => el.style.setProperty('--fall', `${el.clientHeight + 60}px`)).observe(el);
  watch.observe(el);
  if (season === 'spring') watch.observe(runs(photo));
}
