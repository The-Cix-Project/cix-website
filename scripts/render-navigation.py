"""Generate shared navigation from the route catalogue."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1] / "site"
catalogue = json.loads((ROOT / "routes.json").read_text())
pages = {page["href"]: page for page in catalogue["pages"]}
source = catalogue["source"]
versions = {name: sha256((ROOT / name).read_bytes()).hexdigest()[:12]
            for name in ("style.css", "app.js")}


def render(path: Path, markup: str) -> str:
    prefix = "/" if path.name == "404.html" else ""
    for asset, version in versions.items():
        markup = re.sub(rf'((?:src|href)="/?{re.escape(asset)})(?:\?v=[^"]*)?"',
                        rf'\1?v={version}"', markup)

    def link(href: str, label: str, *, current: bool = True, attrs: str = "") -> str:
        target = href if href.startswith("https://") else prefix + href
        if current and href == path.name:
            attrs += ' aria-current="page"'
        return f'<a href="{escape(target)}"{attrs}>{escape(label)}</a>'

    header = [link(href, pages[href]["label"]) for href in catalogue["header"]]
    header.append(link(source, "View source ↗", attrs=' class="nav-cta"'))
    markup = re.sub(r'(<nav id="site-nav"[^>]*>).*?(</nav>)',
                    lambda match: match[1] + "".join(header) + match[2], markup, flags=re.S)

    markup = re.sub(
        r'(<a class="brand footer-brand" href="/?index.html")(?: aria-current="page")?>',
        lambda match: match[1] + (' aria-current="page"' if path.name == "index.html" else "") + ">",
        markup,
    )

    groups = []
    for title, links in catalogue["footer"].items():
        items = "\n".join(f"            <li>{link(href, label)}</li>" for href, label in links)
        groups.append(f"        <div>\n          <h2>{escape(title)}</h2>\n          <ul>\n{items}\n          </ul>\n        </div>")
    markup = re.sub(r'(<nav class="footer-links"[^>]*>).*?(</nav>)',
                    lambda match: match[1] + "\n" + "\n".join(groups) + "\n      " + match[2],
                    markup, flags=re.S)
    sitemap, *legal = catalogue["utilities"]
    items = "\n".join(f"        <li>{link(href, label)}</li>" for href, label in legal)
    utilities = f'\n      {link(*sitemap)}\n      <ul aria-label="Legal">\n{items}\n      </ul>\n    '
    markup = re.sub(r'(<div class="footer-utilities">).*?(</div>)',
                    lambda match: match[1] + utilities + match[2], markup, flags=re.S)

    if path.name == "sitemap.html":
        items = "\n".join(
            f'        <li>{link(href, page["label"])} <span>{escape(page["description"])}</span></li>'
            for href, page in pages.items() if href != "404.html"
        )
        markup = re.sub(r'(<ul id="site-map"[^>]*>).*?(</ul>)',
                        lambda match: match[1] + "\n" + items + "\n      " + match[2],
                        markup, flags=re.S)
    return markup


def main() -> int:
    check = "--check" in sys.argv
    files = sorted(ROOT.glob("*.html"))
    if set(pages) != {path.name for path in files}:
        print("Route catalogue and HTML pages differ.", file=sys.stderr)
        return 1
    stale = []
    for path in files:
        original = path.read_text()
        rendered = render(path, original)
        if rendered != original:
            if check:
                stale.append(path.name)
            else:
                path.write_text(rendered)
    if stale:
        print("Regenerate navigation and asset versions for " + ", ".join(stale), file=sys.stderr)
    return int(bool(stale))


if __name__ == "__main__":
    sys.exit(main())
