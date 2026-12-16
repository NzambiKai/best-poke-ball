# AGENTS.md

Best Poké Ball is a static fan site. It recommends one to three Poké Balls for a Pokémon form by colour. GitHub Pages serves the repo root from `main` (`.github/workflows/pages.yml`, on push to `main` or `workflow_dispatch`). `.nojekyll` is present, so Pages does not run Jekyll. The site is not affiliated with Nintendo, Game Freak, or The Pokémon Company.

## Layout

- `index.html` is the only page. `css/styles.css` is the site CSS. `site.webmanifest` names the home-screen icons.
- `js/` is classic scripts, not modules. `index.html` loads them in this order: `balls.js`, `overrides.js`, `form-rules.js`, `catalog.js`, `matching.js`, `preferences.js`, `location.js`, `app.js`. They share the page's global scope.
- `js/app.js` is the only DOM. The others do not touch the page.
- The evolution section is hidden when the family has no line. The variants section is hidden when the species has no other kept form. Both use the same hidden-section treatment.
- `data/pokemon.json`, `families.json`, and `palettes.json` are the dex, evolution graph, and regular/shiny colours. `form-bases.json` maps an omitted slug to the form the page should open. `source.json` records the sync.
- `assets/home/` holds HOME sprites (regular, `shiny/`, `female/`) as WebP. `assets/items/` holds ball PNGs. `assets/icons/` holds the favicon and home-screen icons.
- `assets/vendor/bootstrap/` is Bootstrap 5.3.9's minified CSS and its MIT license. `assets/vendor/fonts/` is the latin Fredoka and Nunito files, `fonts.css`, and each font's OFL license.
- `scripts/` is not loaded by the site. `.cache/` and `review-sheets/` are gitignored.

## Conventions

- One job per file. If a change does not fit the file that already owns it, stop and recommend a refactor. Do not bolt it on.
- `"use strict"`, a short file comment, 2-space indent, double quotes, `camelCase` functions, `UPPER_SNAKE` constants.
- `loadCatalog()` fetches the four JSON files with relative URLs. Keep those URLs relative so they work under `/best-poke-ball/`.
- Hand-edited, and never rewritten by the sync: `js/balls.js`, `js/overrides.js`, `js/form-rules.js`.
- Bootstrap 5.3.9 is the only UI framework. There is no app framework and no bundler. The page loads its CSS from `assets/vendor/bootstrap/`. It does not load Bootstrap's JavaScript. Nothing on the page uses it.
- Pokémon artwork, dex JSON, ball icons, site icons, Bootstrap, and the fonts are files in the repo. The open page does not call PokeAPI or a CDN. Do not add one.

## Commands

There is no test runner, linter, or `package.json`.

Serve the repo root with any static file server and open the page it prints. The layout does not need a network connection.

```bash
sudo apt-get install webp          # cwebp and dwebp, for the sync only
node scripts/sync-pokedex.mjs      # rebuild data/ and assets/ from PokeAPI
node scripts/sync-pokedex.mjs --palettes-only
node scripts/sync-pokedex.mjs --apply-omissions
python3 scripts/build-icons.py     # Pillow; writes assets/icons/
node scripts/review-sheet.mjs [out-dir]
node scripts/review-sheet.mjs --shiny [out-dir]
```

`review-sheet.mjs` is a dev contact sheet. It scores with `js/matching.js` and draws by running `scripts/review-draw.py` (Pillow reads JSON on stdin). With no out-dir it writes `review-sheets/`.

`build-icons.py` needs Pillow. It fetches the 90×90 Dream World Poké Ball from the sprites commit in `data/source.json`, and falls back to `assets/items/poke-ball.png` if that fetch fails.

## Product rules

- Balls come from the scorer in `js/matching.js`. Colour qualifies a ball. Type tags only break a close tie. Show 1 to 3 balls. `js/overrides.js` is a full replacement list and it ships empty. Leave it empty unless no general weight can fix a form.
- A `cherishOnly` form shows only the Cherish Ball. `rulesFor()` is applied before overrides and before ranking.
- Main-series games only. Pokémon GO is out of scope. Do not add GO-only forms or GO rules.
- The sync drops battle-only forms (Mega, Gigantamax, Primal, Totem, and the other forms in `isCatalogueExcluded`), Minior's colour cores, and Arceus's `???` type before it downloads a sprite. Arceus's real type forms, including the unsuffixed Normal form, and every Silvally form stay. Regional, female, and cosmetic forms stay.
- The seven cap Pikachu forms are `shinyLocked` in `js/form-rules.js`. Partner Cap is not. A locked form keeps the regular art and shows the Shiny-locked badge.
- A saved slug or an incoming `#slug` for a removed form must load its base form through `catalog.resolve()`, which reads `data/form-bases.json`.
- Browsing must not write `#slug` or `?shiny=` into the address bar. `js/location.js` reads an incoming link once, then `clearBrowseUrl()` restores the plain URL. Do not add a copy-link or share button.
- Preferences stay in `js/preferences.js` (`localStorage` only). A first visit with nothing saved is Bulbasaur, Shiny off. An incoming `?shiny=1` turns Shiny on for that load; any other value turns it off. The choice is saved, then the query is removed.

## Repo

- This is a public repo. Do not commit secrets, machine names, IP addresses, local paths, or the sites used to check obtainability.
- `review-sheets/` stays gitignored.
- Work on a branch and open a pull request. Squash-merge only after the owner approves. Do not push to `main`.
