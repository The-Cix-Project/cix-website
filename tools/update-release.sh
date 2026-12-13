#!/bin/sh
set -eu

# Refresh the website manifest from the Cix Cache selector. The cache
# repository owns selection and signing policy; this wrapper adds the
# website's key metadata and checks the signature header. Pass --verify-iso
# to download the full image and verify it with the pinned key and Minisign.

LATEST_ISO="${LATEST_ISO:-}"
CACHE_BASE="${CACHE_BASE:-https://cache.cix.world}"
OUTPUT="${OUTPUT:-}"
VERIFY_ISO=no

for arg in "$@"; do
	case "$arg" in
		--latest-iso=*) LATEST_ISO=${arg#*=} ;;
		--cache-base=*) CACHE_BASE=${arg#*=} ;;
		--output=*) OUTPUT=${arg#*=} ;;
		--verify-iso) VERIFY_ISO=yes ;;
		*) echo "update-release: unknown option: $arg" >&2; exit 2 ;;
	esac
done

[ -n "$LATEST_ISO" ] || { echo "update-release: --latest-iso is required" >&2; exit 2; }
[ -n "$OUTPUT" ] || { echo "update-release: --output is required" >&2; exit 2; }
[ -x "$LATEST_ISO" ] || { echo "update-release: not executable: $LATEST_ISO" >&2; exit 1; }

dir=$(dirname "$OUTPUT")
[ -d "$dir" ] || { echo "update-release: no such directory: $dir" >&2; exit 1; }
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT INT TERM

"$LATEST_ISO" --base="$CACHE_BASE" --arch=x86_64 --format=json > "$work/latest.json"

python3 - "$work/latest.json" "$OUTPUT" "$VERIFY_ISO" "$work/release.json" <<'PY'
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from urllib.request import Request, urlopen

latest_path, old_path, verify_iso, out_path = sys.argv[1:]
with open(latest_path, encoding="utf-8") as stream:
    installers = json.load(stream)["installers"]
if len(installers) != 1:
    raise SystemExit("update-release: expected exactly one x86_64 installer")

installer = installers[0]
name = installer["name"]
expected_name = "cix-installer-%s-%s-%s.iso" % (
    installer["version"], installer["release"], installer["arch"]
)
if name != expected_name:
    raise SystemExit(
        "update-release: cache identity disagrees with ISO name: "
        "%s != %s" % (name, expected_name)
    )
with open(old_path, encoding="utf-8") as stream:
    release = json.load(stream)

if installer["signature_name"] != name + ".minisig":
    raise SystemExit("update-release: wrong signature filename")
request = Request(installer["signature_url"], headers={"User-Agent": "cix-website-release-updater/1"})
with urlopen(request, timeout=30) as response:
    signature = response.read(8193)

# Detect a key rotation or mismatched release before replacing the manifest.
# These consistency checks alone cannot authenticate the downloaded image.
lines = signature.splitlines()
if len(signature) > 8192 or len(lines) != 4:
    raise SystemExit("update-release: malformed Minisign signature")
packet = base64.b64decode(lines[1], validate=True)
if len(packet) != 74 or packet[2:10].hex() != release["release_key_id"]:
    raise SystemExit("update-release: signature does not match the pinned release key ID")
comment = f'cix installer iso, {installer["version"]}-{installer["release"]}'
if lines[2] != b"trusted comment: " + comment.encode():
    raise SystemExit("update-release: signature comment does not match installer version")

if verify_iso == "yes":
    key = Path(old_path).parent / release["release_key"]
    iso = Path(out_path).parent / "installer.iso"
    iso.with_suffix(".iso.minisig").write_bytes(signature)
    subprocess.run(["curl", "-fsS", "--retry", "2", "--retry-all-errors", "--max-time", "300",
                    "--output", str(iso), "--", installer["url"]], check=True)
    digest = hashlib.sha256()
    with iso.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    if digest.hexdigest() != installer["sha256"] or iso.stat().st_size != installer["bytes"]:
        raise SystemExit("update-release: ISO size or SHA-256 mismatch")
    subprocess.run(["minisign", "-Vm", str(iso), "-p", str(key)], check=True)

release.update({
    "version": installer["version"],
    "release": str(installer["release"]),
    "architecture": "x86-64" if installer["arch"] == "x86_64" else installer["arch"],
    "image_size": "%.1f MiB" % (installer["bytes"] / 1048576),
    "environment": "UEFI",
    "iso": name,
    "signature": installer["signature_name"],
    "iso_sha256": installer["sha256"],
    "signature_sha256": hashlib.sha256(signature).hexdigest(),
})

with open(out_path, "w", encoding="utf-8") as stream:
    json.dump(release, stream, indent=2)
    stream.write("\n")
PY

chmod 644 "$work/release.json"
mv -f "$work/release.json" "$OUTPUT"

python3 - "$dir" <<'PY'
import json
import os
import re
import sys

site_dir = sys.argv[1]
with open(os.path.join(site_dir, "release.json"), encoding="utf-8") as stream:
    release = json.load(stream)

def replace_static(path):
    with open(path, encoding="utf-8") as stream:
        text = stream.read()

    original = text
    if 'data-release="' not in text:
        return

    for key in ("series", "channel", "version", "release", "architecture", "image_size", "environment", "release_key", "release_key_id", "retired_key", "retired_key_since"):
        value = str(release[key])
        text = re.sub(
            r'(data-release="' + re.escape(key) + r'">)[^<]*',
            lambda match: match.group(1) + value,
            text,
        )

    # The source tag can precede signed installation media.
    same_series = release["version"].startswith(release["series"] + ".")
    text = re.sub(r"data-previous-series(?: hidden)?>",
                  "data-previous-series" + (" hidden" if same_series else "") + ">", text)

    def artifact(match):
        return release["signature"] if match.group(0).endswith(".minisig") else release["iso"]

    text = re.sub(r'cix-installer-[^"\s<]+\.iso(?:\.minisig)?', artifact, text)
    text = re.sub(
        r'(<dt>ISO SHA-256</dt><dd>)[0-9a-f]{32}<br>[0-9a-f]{32}(</dd>)',
        lambda match: match.group(1) + release["iso_sha256"][:32] + "<br>" + release["iso_sha256"][32:] + match.group(2),
        text,
    )
    text = re.sub(
        r'(<dt>Signature SHA-256</dt><dd>)[0-9a-f]{32}<br>[0-9a-f]{32}(</dd>)',
        lambda match: match.group(1) + release["signature_sha256"][:32] + "<br>" + release["signature_sha256"][32:] + match.group(2),
        text,
    )
    text = re.sub(r'(-p )cix-release-[^\s<]+\.pub', r'\1' + release["release_key"], text)
    text = re.sub(r'(data-release-key-file[^>]*href=")[^"]+', r'\1' + release["release_key"], text)
    text = re.sub(r'(data-retired-key-file[^>]*href=")[^"]+', r'\1' + release["retired_key"], text)

    if text == original:
        return
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as stream:
        stream.write(text)
    os.replace(temporary, path)

for name in os.listdir(site_dir):
    if name.endswith(".html"):
        replace_static(os.path.join(site_dir, name))
PY

# The production updater stores each archived website release under a directory
# named for the source commit. Publish that identity beside release.json so the
# live site can be checked without exposing deployment details in page copy.
commit=$(basename "$(dirname "$(dirname "$OUTPUT")")")
python3 - "$dir/build.json" "$commit" <<'PY'
import json
import os
import sys
from datetime import datetime, timezone

output, commit = sys.argv[1:]
temporary = output + ".tmp"
with open(temporary, "w", encoding="utf-8") as stream:
    json.dump({
        "commit": commit,
        "deployed_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
    }, stream, indent=2)
    stream.write("\n")
os.replace(temporary, output)
PY
echo "update-release: refreshed $OUTPUT" >&2
