# Source for the site's JavaScript

GitHub Pages serves the files in `assets/js/` as they are, so the site needs no build step.
Only edit this folder if you want to change how the 3D map or the menu behaves, then rebuild:

```bash
npm install
npm run build
```

- `building-3d/geometry.js`: the shape of the building (traced from `maps/resources/entrances_and_wings_colored.pdf`), the storeys and the street entrances
- `building-3d/textures.js`: the facades, roofs and ground map, drawn in code
- `building-3d/main.js`: the 3D view, the "Find a door" box and the wing buttons
- `building-3d/door.js`: reads door numbers like `1.2.3` (wing.floor.door)
- `site/site.js`: the menu button, tables and the "Find a door" box on the home page
- `site/seasons.js`: what drifts through the air in each season (snow, petals, fluff, leaves)

Text shown by the map (wing descriptions, floor names, entrance addresses) lives in `_data/building.yml`,
so it can be changed without touching any code.

## The seasons

The site changes with the calendar: winter is December to February, then spring, summer and autumn,
three months each. The head of every page picks the season before the first paint
(`_includes/head.html` sets `data-season` on `<html>`), `assets/css/seasons.css` holds each season's
look, and `site/seasons.js` adds what drifts through the air. From 1 December to 6 January the site
also wears its Christmas dress: the Christmas photo, fairy lights, candlelight in the arched windows.
The 3D map follows the season too (`building-3d/main.js`, `ground.js` and `textures.js`).

To look at a season out of season, add `?season=winter` (or `spring`, `summer`, `autumn`) to any
address. It stays for that browser tab; `?season=auto` goes back to the calendar.

The pictures a season uses are in `assets/img/seasons/<season>/`. They are rendered by the scripts in
`seasons/`, at twice the size they are shown at, so they only need running again to change a picture:

```bash
pip install numpy scipy pillow
for s in winter_snow winter_wall winter_glass winter_lights other_seasons; do python3 _src/seasons/$s.py assets/img/seasons; done
```

- `seasons/render.py`: noise that repeats seamlessly, the grid of the brick pattern, and snow shaded as a lit surface
- `seasons/winter_snow.py`, `winter_wall.py`, `winter_glass.py`, `winter_lights.py`: the snow on ledges and arches, the snow in the joints of the brick wall, the frost and icicles, the fairy lights
- `seasons/flora.py`, `seasons/other_seasons.py`: leaves, petals, grass and creepers for spring, summer and autumn
