# samadhanai.in

The one-page site for Samadhan AI, an AI engineering company in Pune and Mumbai. Static HTML, served by GitHub Pages from `public/`.

## Build

    python3 tools/build_pages.py public

Writes every page in `public/` (index, 404, brand, privacy), `llms.txt`, `robots.txt`, `sitemap.xml`, the manifest and the logo SVGs. When `rsvg-convert` and Pillow are installed (`brew install librsvg`, `pip install pillow`) it also renders the favicon, app icons and social card through `tools/make_icons.sh`; otherwise it says so and you run that script yourself.

Edit content in `tools/build_pages.py`, never in `public/*.html`.

## Run and test

    PORT=8080 npm start     # http://localhost:8080
    npm test                # needs Chrome, or CHROME_PATH; SKIP_BROWSER=1 skips the browser tests on purpose

## Switches in tools/build_pages.py

- `TAGLINE`: `"ambition"` (Your ambition, engineered., the default), `"next"` (Build what’s next, with AI that works.) or `"future"` (Shape the future your data points to.). The hero, meta, structured data, llms.txt and the social card follow.
- `HERO`: `"dark"` (night-blue hero with an indigo and saffron glow, the default) or `"light"` (off-white).
- `LOCATIONS`: the cities shown in the hero, contact section, footer, privacy page and structured data. City names only.

- `LOGO`: `"trace"` (the S as a circuit trace, open ring to saffron dot, the default), `"joined"` (two pieces put together) or `"dot"` (S with a saffron dot). Rebuild; the icons follow. All three are on `/brand.html`.
- `CONTACT_FORM`: `False` (now) shows an "Email an engineer" card instead of the form; every contact button becomes its own pre-filled email and the readiness check emails its result. `True` brings the form and its browser tests back.
- `PROMISES_CONFIRMED`: `True` (confirmed by the owner on 2026-12-13). `False` keeps client promises off the site (the build prints the current list, eleven lines: reply time, two hero lines, five security lines and three FAQ answers). The build lists them. Set `True` only after checking each against your contracts.
- `FORM_ENDPOINT`: used only with `CONTACT_FORM = True`. Empty means the form opens the visitor's email app addressed to `CONTACT_EMAIL`. Set a form service URL that accepts JSON POSTs and enquiries arrive directly.
- `SOCIAL`: profile links; empty ones are left off.

## The readiness check

`public/readiness.js` holds the questions and the scoring (pure functions, no DOM); `public/check.js` draws it. `tests/readiness.test.mjs` checks the scoring over all 4,096 answer sets, and `verify/ledger.tsv` records those properties.
