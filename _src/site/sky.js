// The light that moves in the sky. Nearly all of it is CSS (site.css, Light in motion): the
// colours that breathe over the blooms, the twinkling dust, the beam and the dust drifting through
// it, the leak of light, the spectrum going round the photo, the glints, the planet's rim, the dyes
// flowing along the footer's horizon. This adds the stars, which come and go, scattered by hand: in
// the sky at the top of the home page, on the edge of the planet in the door finder, and over the
// footer's horizon. And it lets all of it rest while it is off the screen. When the phone or
// computer asks for reduced motion it does nothing: nothing there moves then, and the stars, which
// only come and go, aren't needed.

// [left, top, size (px), seconds it takes to come and go, where in that it starts (s)]
const SKY = [
  ['97%', '2.6%', 10, 6.15, 0], ['71%', '13.5%', 14, 7.95, -1.65], ['86%', '16.5%', 9, 5.55, -3.9],
  ['93%', '23.5%', 12, 9.15, -0.6], ['63%', '9.7%', 8, 7.05, -4.95], ['2.4%', '44%', 10, 8.85, -3],
  ['97.6%', '56%', 9, 6.45, -1.35], ['51%', '68.5%', 10, 10.05, -6.15], ['10.8%', '28%', 8, 5.85, -2.55],
  ['81%', '28.8%', 11, 7.65, -5.7], ['96.2%', '69%', 8, 7.35, -3.3], ['2.7%', '82.4%', 9, 8.4, -0.3],
];
// over the footer: four in the dark above its words, four on the horizon itself
const FOOTER = [
  ['15%', '22px', 10, 6.9, -1.95], ['46%', '14px', 8, 8.1, -4.5], ['85%', '30px', 12, 5.7, -0.75], ['64%', '38px', 7, 9.3, -4.05],
  ['18%', '1px', 10, 5.4, -0.3], ['41%', '1px', 8, 6.3, -2.85], ['64%', '1px', 11, 7.5, -4.65], ['85%', '1px', 9, 5.85, -3.6],
];
// on the planet's edge: how far from its middle (px), and how far the edge has fallen there (px; the
// planet is an ellipse 520 by 250 px, so 250 × (1 − √(1 − (dx/520)²)))
const LIMB = [[-30, 0.4, 12, 5.1, -0.9], [60, 1.7, 9, 6.6, -3.15], [135, 8.6, 11, 7.8, -5.25]];

function scatter(host, list, place) {
  const box = document.createElement('div');
  box.className = 'sky-stars';
  box.setAttribute('aria-hidden', 'true');
  for (const star of list) {
    const i = document.createElement('i');
    i.className = 'star';
    const [size, t, d] = star.slice(2);
    i.style.cssText = `${place(star)};--s:${size}px;--t:${t}s;--d:${d}s`;
    box.append(i);
  }
  host.append(box);
}

export function startSky() {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const at = ([x, y]) => `left:${x};top:${y}`;
  const sky = document.querySelector('.sky-light');
  if (sky) scatter(sky, SKY, at);
  const finder = document.querySelector('.door-finder');
  if (finder) scatter(finder, LIMB, ([dx, fall]) => `--dx:${dx}px;--fall:${fall}px`);
  document.querySelectorAll('.site-footer').forEach((footer) => scatter(footer, FOOTER, at));

  // whatever moves in the night rests while it is off the screen
  const rest = new IntersectionObserver((entries) => entries.forEach((e) => e.target.classList.toggle('is-resting', !e.isIntersecting)));
  document.querySelectorAll('.home-top, .site-footer').forEach((el) => rest.observe(el));
}
