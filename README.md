# samadhanai.in

The one-page site for Samadhan AI, an AI services agency from India. Static HTML, served by GitHub Pages from `public/`.

## Build

    python3 tools/build_pages.py public

Writes every page in `public/` (index, 404, brand), `llms.txt`, `robots.txt`, `sitemap.xml`, the manifest and the logo SVGs. When `rsvg-convert` and Pillow are installed (`brew install librsvg`, `pip install pillow`) it also renders the favicon, app icons and social card through `tools/make_icons.sh`; otherwise it says so and you run that script yourself.

Edit content in `tools/build_pages.py`, never in `public/*.html`.

## Run and test

    PORT=8080 npm start     # http://localhost:8080
    npm test                # needs Chrome, or CHROME_PATH; SKIP_BROWSER=1 skips the browser tests on purpose

## Switches in tools/build_pages.py

- `LOGO`: `"joined"` (two pieces put together, the default) or `"bindu"` (S with a saffron dot). Rebuild; the icons follow. Both are on `/brand.html`.
- `PROMISES_CONFIRMED`: `False` keeps client promises off the site (the build prints the current list, eleven lines: reply time, two hero lines, five security lines and three FAQ answers). The build lists them. Set `True` only after checking each against your contracts.
- `FORM_ENDPOINT`: empty means the form opens the visitor's email app addressed to `CONTACT_EMAIL`. Set a form service URL that accepts JSON POSTs and enquiries arrive directly.
- `SOCIAL`: profile links; empty ones are left off.

## The readiness check

`public/readiness.js` holds the questions and the scoring (pure functions, no DOM); `public/check.js` draws it. `tests/readiness.test.mjs` checks the scoring over all 4,096 answer sets, and `verify/ledger.tsv` records those properties.
