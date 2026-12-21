// Christmas 2026: the small Santa in the Christmas photo comes to life. He lifts out of the photo in 3D,
// flies round to you, waves, and flies away until he is the small Santa in the photo again. The flight
// itself is a file of its own (../santa/flight.js), only fetched when he is about to fly.
//
// He flies when somebody arrives at the home page, not each time they come back to it from another page
// of the site, and again whenever the Santa in the photo is tapped. He stays away when the phone or
// computer asks for reduced motion, and he hurries off as soon as somebody has something to do.

export function startSanta() {
  const photo = document.querySelector('.hero-photo[data-santa]'), img = photo?.querySelector('img');
  if (!img || img.dataset.photo !== 'winter') return;
  const over = () => Date.now() >= Date.parse(photo.dataset.santaUntil); // the end of 1 January 2027 in Berlin
  if (over()) return;
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  if (calm.matches || !('DecompressionStream' in window)) return;

  // the same picture as the photo, empty but for the bit of river behind the painted Santa
  const gone = new Image();
  gone.className = 'santa-gone';
  gone.alt = '';
  gone.src = photo.dataset.santaGone;
  img.after(gone);

  let flight = null, busy = false;
  async function fly(when) {
    if (busy || calm.matches || over()) return;
    busy = true;
    again.hidden = true;
    const land = () => { flight = null; busy = false; again.hidden = false; gone.style.opacity = 0; };
    try {
      const [{ fly: start }] = await Promise.all([import(photo.dataset.santa), gone.decode()]);
      const page = document.documentElement;
      const dark = page.dataset.theme ? page.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
      flight = await start({ img, gone, model: photo.dataset.santaModel, dark, when, onend: land });
    } catch {
      land(); // no 3D here: the photo stays as it is
    }
  }

  // the painted Santa is a button that calls him again
  const again = document.createElement('button');
  again.type = 'button';
  again.className = 'santa-again';
  again.setAttribute('aria-label', photo.dataset.santaAgain);
  again.title = photo.dataset.santaAgain;
  again.addEventListener('click', () => fly());
  photo.append(again);

  // he gets out of the way
  const hurry = () => flight?.hurry();
  document.addEventListener('focusin', (e) => { if (e.target.matches('input, select, textarea')) hurry(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') hurry(); });
  document.querySelector('.menu-toggle')?.addEventListener('click', hurry);

  const how = performance.getEntriesByType('navigation')[0]?.type;
  const passing = how === 'back_forward' || (how !== 'reload' && document.referrer.startsWith(`${location.origin}/`));
  if (passing || navigator.connection?.saveData) return;

  // As soon as the photo is in view he gets ready, and he sets off the moment it has come in (is-ready, home.html)
  const shown = new Promise((ok) => {
    const look = () => photo.classList.contains('is-ready') && (seen.disconnect(), setTimeout(ok, 300));
    const seen = new MutationObserver(look);
    seen.observe(photo, { attributes: true, attributeFilter: ['class'] });
    look();
  });
  new IntersectionObserver((entries, watch) => {
    if (!entries.some((e) => e.isIntersecting)) return;
    watch.disconnect();
    fly(shown);
  }, { threshold: 0.6 }).observe(img);
}
