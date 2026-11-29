#!/usr/bin/env python3
"""
GKC Site Generator
Reads content from the sibling gkc-context/ directory and generates a static site in static/_site/.

Usage:
    python3 generate.py              # generate site
    python3 generate.py --clean      # clean _site/ first
    python3 generate.py --serve      # generate and serve locally for preview
    python3 generate.py --clean --out /tmp/site   # write somewhere other than docs/ (preview)

The generator is idempotent — running it multiple times produces the same output.
"""

import argparse
import os
import re
import shutil
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader, select_autoescape

# Paths
SCRIPT_DIR = Path(__file__).resolve().parent
CONTEXT_DIR = SCRIPT_DIR.parent / "gkc-context"
TEMPLATES_DIR = SCRIPT_DIR / "templates"
STATIC_DIR = SCRIPT_DIR / "static"
OUTPUT_DIR = SCRIPT_DIR / "docs"

# Content paths
CONTENT_PATHS = {
    "purpose": CONTEXT_DIR / ".about" / "purpose.md",
    "pathway": CONTEXT_DIR / ".about" / "mental-models" / "keeper-development-pathway" / "model.md",
    "culture": CONTEXT_DIR / ".about" / "mental-models" / "the-gc-culture" / "model.md",
    "complete_goalkeeper": CONTEXT_DIR / ".about" / "mental-models" / "complete-goalkeeper" / "model.md",
    "training": CONTEXT_DIR / "training.md",
    "camp": CONTEXT_DIR / "camp.md",
}


def load_markdown(path: Path) -> dict:
    """Load a markdown file and return {title, content_html}."""
    if not path.exists():
        print(f"  WARNING: {path} not found, skipping")
        return None

    content = path.read_text(encoding="utf-8")

    # Extract title from the first H1, then strip that line from the body
    # so the page-hero (which shows the title) doesn't duplicate it.
    title = ""
    body_lines = []
    title_found = False
    for line in content.split("\n"):
        if not title_found and line.startswith("# "):
            title = line[2:].strip()
            title_found = True
            continue  # drop the H1 line from the rendered body
        body_lines.append(line)
    body = "\n".join(body_lines).lstrip("\n")

    md = markdown.Markdown(extensions=["fenced_code", "tables", "toc"])
    content_html = md.convert(body)

    return {
        "title": title,
        "content_html": content_html,
    }


def load_all_content() -> dict:
    """Load all contextbase content files."""
    content = {}
    for key, path in CONTENT_PATHS.items():
        result = load_markdown(path)
        if result:
            content[key] = result
    return content


def clean_output():
    """Remove and recreate the output directory."""
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def copy_static_assets():
    """Copy static assets (CSS, JS, images) to output, excluding _site itself."""
    if not STATIC_DIR.exists():
        return
    
    for item in STATIC_DIR.iterdir():
        if item.name == "_site":
            continue
        dest = OUTPUT_DIR / item.name
        if item.is_dir():
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(item, dest)
        else:
            shutil.copy2(item, dest)


def generate_site():
    """Generate the full static site."""
    print("Loading content from contextbase...")
    content = load_all_content()
    print(f"  Loaded {len(content)} content sections: {', '.join(content.keys())}")

    # Setup Jinja2
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html"]),
    )

    # Global helpers available to all templates
    from datetime import datetime
    env.globals["now"] = lambda: datetime.now()
    # Single contact point used by every CTA, the header, footer and contact page
    env.globals["contact"] = {
        "name": "Coach Brad",
        "phone": "+27 62 155 8227",
        "tel": "tel:+27621558227",
        "whatsapp": "https://wa.me/27621558227",
        "email": "goalkeeperscornergc@gmail.com",
    }

    # Copy static assets first
    copy_static_assets()

    # Generate pages
    pages = [
        {"template": "home.html", "output": "index.html", "data": {"content": content, "page_id": "home"}},
        {"template": "page.html", "output": "about/index.html", "data": {"content": content, "page_id": "about", "section": "purpose"}},
        {"template": "page.html", "output": "training/index.html", "data": {"content": content, "page_id": "training", "section": "training"}},
        {"template": "page.html", "output": "pathway/index.html", "data": {"content": content, "page_id": "pathway", "section": "pathway"}},
        {"template": "page.html", "output": "culture/index.html", "data": {"content": content, "page_id": "culture", "section": "culture"}},
        {"template": "page.html", "output": "camp/index.html", "data": {"content": content, "page_id": "camp", "section": "camp"}},
        {"template": "page.html", "output": "contact/index.html", "data": {"content": content, "page_id": "contact"}},
    ]

    for page in pages:
        template = env.get_template(page["template"])
        html = template.render(**page["data"])

        output_path = OUTPUT_DIR / page["output"]
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
        print(f"  Generated: {page['output']}")

    print(f"\nSite generated in {OUTPUT_DIR}")
    print(f"Open file://{OUTPUT_DIR}/index.html to preview")


def serve_site():
    """Start a local HTTP server for previewing."""
    import http.server
    import socketserver

    os.chdir(str(OUTPUT_DIR))
    handler = http.server.SimpleHTTPRequestHandler
    port = 8000
    with socketserver.TCPServer(("", port), handler) as httpd:
        print(f"Serving at http://localhost:{port}")
        print("Press Ctrl+C to stop")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped")


def main():
    global OUTPUT_DIR
    parser = argparse.ArgumentParser(description="Generate the GKC static site")
    parser.add_argument("--clean", action="store_true", help="Clean output directory first")
    parser.add_argument("--serve", action="store_true", help="Serve locally after generation")
    parser.add_argument("--out", help="Output directory (default: docs/). Used to preview without touching docs/")
    args = parser.parse_args()

    if args.out:
        OUTPUT_DIR = Path(args.out).resolve()

    if args.clean:
        clean_output()

    generate_site()

    if args.serve:
        serve_site()


if __name__ == "__main__":
    main()
