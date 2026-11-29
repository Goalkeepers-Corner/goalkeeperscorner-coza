# goalkeeperscorner.co.za

The live website for **Goalkeepers Corner**, a goalkeeper development community in Johannesburg, South Africa.

Published at **https://goalkeeperscorner.co.za** via GitHub Pages (branch `main`, folder `docs/`).

## How this works

The site is projected from a contextbase. The words live as Markdown in a separate repo
(`Goalkeepers-Corner/gkc-context`); this repo holds the design and the generated site:

```
goalkeeperscorner-coza/
  site.json      # pages, contact details, navigation, which gkc-context file each page shows
  templates/     # LiquidJS templates (base, header, footer, home, page)
  static/        # CSS, images, CNAME, .nojekyll; copied verbatim
  docs/          # GENERATED OUTPUT: GitHub Pages serves this. Never edit by hand.
```

You never edit the HTML in `docs/`. Change the content in `gkc-context`, or `site.json`,
`templates/` or `static/` here, then rebuild.

## Building the site

The site is built by the GKC node (`Goalkeepers-Corner/gkc-node`), not by code in this repo.
In the Telegram group the node does it with `preview_site` (build and compare, nothing goes
live) and `publish_site` (build into `docs/`, commit, push).

By hand, from a gkc-node checkout (Node.js 24+, `npm install` once):

```bash
npm run build-site -- --context ../gkc-context --website ../goalkeeperscorner-coza
# writes ../goalkeeperscorner-coza/docs; then commit and push docs/ here

npm run build-site -- --context ../gkc-context --website ../goalkeeperscorner-coza \
  --out /tmp/gkc-site --compare ../goalkeeperscorner-coza/docs
# preview elsewhere and list what would change against the committed docs/
```

GitHub Pages redeploys within a minute or two of a push to `main`.

## site.json

- `contact`: name, phone, `tel:` link, WhatsApp link, email; used by every page as `site.contact.*`.
- `nav`, `footer_nav`: header and footer links (`label`, `href`; header items name the `page` id
  that marks them active).
- `content`: section name → Markdown path in gkc-context. The first `# ` line of a file is the
  page title; the rest is the page body.
- `pages`: one entry per output page: `id`, `output` (path in `docs/`), `template`, optional
  `section` (a key of `content`), and any fields the template reads (`eyebrow`, `image`, `flip`,
  `title`, `heading`), available as `page.*`.

Templates see `site` (all of `site.json` except `pages`), `page`, `content.<section>.title` and
`content.<section>.html`, and `now.year`. Output is HTML-escaped unless a template writes
`| raw` (used only for the rendered Markdown). Templates are looked up by file name in
`templates/` (`{% layout 'base.liquid' %}`, `{% render 'header.liquid' %}`).

## Why the generator moved out of this repo

Until 2026-11-29 the site was built by `generate.py` here (Python, Markdown + Jinja2). The GKC
node's model can edit this repo, and the node ran `generate.py` on the operator's machine, so
model-written code could run there; Jinja2 templates are also not safe when untrusted. The
builder is now TypeScript inside gkc-node (LiquidJS templates, which cannot run code or read
files; marked for Markdown), and this repo holds only data, templates and static files. The
port produced byte-identical `docs/`. The old generator is in git history:
`git show 348532b:generate.py`.

## The old site

The previous experimental version (built for Coach Banele) lives in the separate
`gkc-website` repo and is **not** linked from this site. It's preserved for reference.
