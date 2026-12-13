#!/usr/bin/env python3
"""Dependency-free smoke checks for the static Cix site."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import base64
import sys
import subprocess
import json
import re

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / "site"
PAGES = sorted(ROOT.glob("*.html"))
MAX_PAGE = 60_000
MAX_CSS = 70_000
MAX_JS = 25_000
MAX_ASSET = 2_000_000

class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.images=[]; self.title=False; self.description=False

    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag in ("a", "link") and a.get("href"): self.links.append(a["href"])
        if tag in ("script", "img"):
            key="src" if tag == "script" else "src"
            if a.get(key): self.links.append(a[key])
        if tag == "img": self.images.append(a)
        if tag == "title": self.title=True
        if tag == "meta" and a.get("name", "").lower() == "description" and a.get("content", "").strip(): self.description=True

def local_target(value):
    u=urlsplit(value)
    if u.scheme or u.netloc or value.startswith("#"): return None
    return (ROOT / u.path.lstrip("/")).resolve()

errors=[]
if subprocess.run([sys.executable, str(REPO / "scripts/render-navigation.py"), "--check"]).returncode:
    errors.append("Generated navigation or asset versions are out of date")
manifest = ROOT / "release.json"
if not manifest.exists():
    errors.append("site/release.json: release manifest is missing")
else:
    try:
        release = json.loads(manifest.read_text(encoding="utf-8"))
        required = {"series", "channel", "version", "release", "architecture", "image_size", "environment", "iso", "signature", "iso_sha256", "signature_sha256", "release_key", "release_key_id", "retired_key", "retired_key_since"}
        missing = required - release.keys()
        if missing: errors.append(f"site/release.json: missing fields {sorted(missing)}")
        for page in PAGES:
            for field, value in re.findall(r'data-release="(\w+)">([^<]*)', page.read_text(encoding="utf-8")):
                if not value or value != release.get(field):
                    errors.append(f"{page.name}: {field} does not match site/release.json")
        for key in ("iso_sha256", "signature_sha256"):
            if key in release and not re.fullmatch(r"[0-9a-f]{64}", release[key]): errors.append(f"site/release.json: {key} must be a lowercase SHA-256")
        # A published key that is not deployed makes the verify command
        # unrunnable, which is the one thing this page exists to support.
        for key in ("release_key", "retired_key"):
            name = release.get(key)
            if name and not (ROOT / name).exists(): errors.append(f"site/release.json: {key} names {name}, which is not deployed in site/")
        if release.get("release_key") == release.get("retired_key"): errors.append("site/release.json: release_key and retired_key must differ")
        key_file = ROOT / release.get("release_key", "")
        if key_file.is_file():
            try:
                packet = base64.b64decode(key_file.read_bytes().splitlines()[1], validate=True)
                if len(packet) != 42 or packet[:2] != b"Ed" or packet[2:10].hex() != release.get("release_key_id"):
                    errors.append("site/release.json: key ID does not match the Minisign public key")
            except (ValueError, IndexError):
                errors.append(f"{key_file.name}: invalid Minisign public key")
        iso = release.get("iso", "")
        identity = re.fullmatch(r"cix-installer-(.+)-(\d+)-x86_64\.iso", iso)
        if not identity:
            errors.append("site/release.json: iso does not have the expected version-release filename")
        else:
            version_from_name, release_from_name = identity.groups()
            if release.get("version") != version_from_name:
                errors.append("site/release.json: version does not match the ISO filename")
            if str(release.get("release")) != release_from_name:
                errors.append("site/release.json: release does not match the ISO filename")
        if release.get("signature") != iso + ".minisig":
            errors.append("site/release.json: signature must be the detached signature for iso")
        get_page = (ROOT / "get.html").read_text(encoding="utf-8")
        key_name = release.get("release_key")
        command = re.search(r"<code data-verification-command>(.*?)</code>", get_page, re.S)
        if not command or command[1].replace("\\\n", "").split() != ["minisign", "-Vm", iso, "-p", key_name]:
            errors.append("site/get.html: verification command does not match the ISO and public key")
        if f'data-release-key-file href="{key_name}"' not in get_page:
            errors.append("site/get.html: wrong public key download")
        for field in ("iso", "signature"):
            if f'data-release-link="{field}" href="https://cache.cix.world/{release.get(field)}"' not in get_page:
                errors.append(f"site/get.html: wrong {field} download")
        for key in ("architecture", "image_size", "environment", "release_key", "release_key_id"):
            expected = f'data-release="{key}">{release.get(key)}'
            if expected not in get_page:
                errors.append(f"site/get.html: static {key} does not match site/release.json")
        for label, key in (("ISO SHA-256", "iso_sha256"), ("Signature SHA-256", "signature_sha256")):
            digest = release.get(key)
            expected = re.escape(digest[:32]) + r"<br>" + re.escape(digest[32:]) if digest else ""
            if expected and not re.search(r"<dt>" + re.escape(label) + r"</dt>\s*<dd>" + expected + r"</dd>", get_page):
                errors.append(f"site/get.html: static {label} does not match site/release.json")
        trust_page = (ROOT / "trust.html").read_text(encoding="utf-8")
        trust_identity = f'<span data-release="version">{release.get("version")}</span>-<span data-release="release">{release.get("release")}</span>'
        if trust_identity not in trust_page:
            errors.append("site/trust.html: static release identity does not match site/release.json")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"site/release.json: invalid JSON ({exc})")
for page in PAGES:
    if page.stat().st_size > MAX_PAGE: errors.append(f"{page.name}: page exceeds {MAX_PAGE} bytes")
    parser=Page(); parser.feed(page.read_text(encoding="utf-8"))
    if not parser.title: errors.append(f"{page.name}: missing title")
    if not parser.description: errors.append(f"{page.name}: missing meta description")
    for image in parser.images:
        if "alt" not in image: errors.append(f"{page.name}: image is missing alt text ({image.get('src','?')})")
    for ref in parser.links:
        target=local_target(ref)
        if target and not target.exists(): errors.append(f"{page.name}: missing local target {ref}")
    source = page.read_text(encoding="utf-8")
    if "<footer" in source and "Source-native systems. Directly." not in source:
        errors.append(f"{page.name}: static footer fallback is not aligned with the shared footer")
    for mojibake in ("ï¿", "â€", "â†", "Â·"):
        if mojibake in source:
            errors.append(f"{page.name}: possible UTF-8 mojibake sequence {mojibake!r}")
    if "web console" in source.lower(): errors.append(f"{page.name}: use canonical term 'web dashboard'")
    if "API first" in source: errors.append(f"{page.name}: use canonical term 'API-first'")
    for false_claim in ("User namespaces by default", "subordinate-ID range"):
        if false_claim in source:
            errors.append(f"{page.name}: stale user-namespace claim contains {false_claim!r}")
    for stale_fallback in ("falls through to the normal source fetch and build path", "fall back to the source build path", "miss: compile from source"):
        if stale_fallback in source:
            errors.append(f"{page.name}: unqualified cache fallback contains {stale_fallback!r}")

for pattern, limit in (("*.css", MAX_CSS), ("*.js", MAX_JS)):
    for asset in ROOT.glob(pattern):
        if asset.stat().st_size > limit: errors.append(f"{asset.name}: exceeds {limit} byte budget")
        if asset.suffix == ".css":
            for ref in re.findall(r"""url\(\s*['"]?([^'")\s]+)""", asset.read_text(encoding="utf-8")):
                target = local_target(ref)
                if target and not target.is_file():
                    errors.append(f"{asset.name}: missing local target {ref}")
for asset in (ROOT / "assets").rglob("*"):
    if asset.is_file() and asset.stat().st_size > MAX_ASSET: errors.append(f"{asset.relative_to(ROOT)}: exceeds {MAX_ASSET} byte asset budget")
    if asset.suffix == ".woff2":
        if not asset.read_bytes().startswith(b"wOF2"):
            errors.append(f"{asset.name}: invalid WOFF2 signature")
        if not asset.with_name(asset.stem + "-OFL.txt").is_file():
            errors.append(f"{asset.name}: missing font licence")

# British -ise spelling across the site and this repository's own prose.
# docs/brand/ is excluded: it is the owner's document, transcribed verbatim,
# and is replaced only by a new version from them.
IZE = re.compile(r"\b[A-Za-z]{3,}iz(e|es|ed|ing|ation|ations)\b")
# -ize here is not the suffix being normalised; these are the same in both.
IZE_ALLOWED = {"size", "sizes", "sized", "sizing", "resize", "resizes", "resized",
               "resizing", "downsize", "upsize", "prize", "prizes", "seize",
               "seizes", "seized", "capsize", "maize"}
spellcheck = list(ROOT.glob("*.html")) + list(ROOT.glob("*.js")) + list(ROOT.glob("*.css"))
spellcheck += [REPO / "CHANGELOG.md", REPO / "README.md"]
spellcheck += [p for p in (REPO / "docs").rglob("*.md") if "brand" not in p.parts]
# The rest of the British/American split. Deliberately a short list of words
# that are only ever prose here: `center` is omitted because every occurrence
# is a CSS value, and CSS is code.
US_FORMS = {"behavior": "behaviour", "behaviors": "behaviours",
            "artifact": "artefact", "artifacts": "artefacts",
            "enrollment": "enrolment", "license": "licence", "defense": "defence",
            "catalog": "catalogue", "dialog": "dialogue", "gray": "grey"}
US_WORD = re.compile(r"\b(" + "|".join(US_FORMS) + r")\b", re.IGNORECASE)
RETIRED_WORDS = re.compile(r"\b(?:lightweight|powerful|seamless|next-generation|intuitive|enterprise-grade|effortless|magically?|revolutionary|next-gen|cloud-native|hyperconverged|AI-powered|blazing-fast)\b", re.IGNORECASE)
for doc in spellcheck:
    if not doc.exists(): continue
    body = doc.read_text(encoding="utf-8")
    if doc.parent == ROOT:
        for hit in RETIRED_WORDS.finditer(body):
            errors.append(f"{doc.relative_to(REPO)}: retired wording, found {hit.group(0)}")
    for hit in IZE.finditer(body):
        if hit.group(0).lower() in IZE_ALLOWED: continue
        errors.append(f"{doc.relative_to(REPO)}: use British -ise spelling, found {hit.group(0)}")
    if doc.suffix == ".css": continue
    for hit in US_WORD.finditer(body):
        found = hit.group(0)
        if found == "LICENSE":
            continue
        errors.append(f"{doc.relative_to(REPO)}: use British spelling {US_FORMS[found.lower()]}, found {found}")

# Keep the checked-in brand reference self-contained too; it is not deployed,
# but broken swatches make the engineering reference misleading.
brand_doc = REPO / "docs/brand/guideline.md"
if brand_doc.exists():
    import re
    for ref in re.findall(r"!\[[^]]*\]\(([^)]+)\)", brand_doc.read_text(encoding="utf-8")):
        if not (brand_doc.parent / ref).exists(): errors.append(f"{brand_doc}: missing image {ref}")

# The public short download URL is rewritten from the verified release
# manifest by the VM updater. A checked-in ISO filename here would silently
# turn a failed refresh into a stale download.
caddy_template = REPO / "deploy/Caddyfile"
if caddy_template.exists() and re.search(r"redir /download/?\s+\S*cix-installer-", caddy_template.read_text(encoding="utf-8")):
    errors.append("deploy/Caddyfile: /download must not contain a hard-coded installer filename")

if errors:
    print("SITE CHECK FAILED")
    print("\n".join(f"- {e}" for e in errors))
    sys.exit(1)
print(f"SITE CHECK OK: {len(PAGES)} pages, local links/assets, metadata, alt text, and budgets verified")
