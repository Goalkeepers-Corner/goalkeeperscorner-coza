# goalkeeperscorner.co.za

The live website for **Goalkeepers Corner** — a goalkeeper development community in Johannesburg, South Africa.

Published at **https://goalkeeperscorner.co.za** via GitHub Pages.

## How this works

This site is **projected from a contextbase**. The content lives as plain Markdown
in a separate repo (`gkc-context`); this repo holds the generator, templates, and
design. The two are cloned side by side:

```
_gkc/
  gkc-context/              # CONTENT — the single source of truth (edit here)
  goalkeeperscorner-coza/   # THIS REPO — generator + templates + design
    generate.py             # the builder
    templates/              # Jinja2 HTML templates
    static/                 # CSS, CNAME, assets copied verbatim
    docs/                   # GENERATED OUTPUT — GitHub Pages serves this (never edit by hand)
```

You never edit the website's HTML directly. You edit the content in `gkc-context`,
then regenerate.

## Regenerating the site

From this repo's folder:

```bash
python3 generate.py --clean
```

That reads the content from `../gkc-context/`, applies the templates, and writes the
finished site into `docs/`. Then commit and push:

```bash
git add -A
git commit -m "Regenerate site"
git push
```

GitHub Pages redeploys automatically within a minute or two.

## Previewing locally before you push

```bash
python3 generate.py --clean --serve
```

Then open http://localhost:8000 in your browser.

To generate somewhere other than `docs/` (the GKC node's `preview_site` does this and
compares the result with `docs/`):

```bash
python3 generate.py --clean --out /tmp/gkc-site
```

## Requirements

- Python 3.9+
- `pip install markdown jinja2`

## The old site

The previous experimental version (built for Coach Banele) lives in the separate
`gkc-website` repo and is **not** linked from this site. It's preserved for reference.
