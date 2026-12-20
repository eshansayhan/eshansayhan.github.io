"""Automated site integrity check for eshansayhan.github.io.

Validates:
  - All JSON-LD script blocks parse cleanly
  - No leaked ads.txt text, GA4 placeholders (G-XXXXXXXXXX), or duplicate site-search IDs
  - No root-relative href="/" links in root HTML files
  - All XML and JSON files parse cleanly
  - All local images/... references exist on disk
"""
from pathlib import Path
import json
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
errors: list[str] = []

for fp in sorted(ROOT.glob("*.html")):
    if fp.name == "googlef4087a9e005524eb.html":
        continue
    txt = fp.read_text(encoding="utf-8", errors="replace")

    if "pub-3366068343218156" in txt:
        errors.append(f"{fp.name}: leaked ads.txt line in HTML")
    if "G-XXXXXXXXXX" in txt:
        errors.append(f"{fp.name}: placeholder GA4 ID G-XXXXXXXXXX")
    if txt.count('id="site-search"') > 1:
        errors.append(f"{fp.name}: duplicate id='site-search'")
    if 'href="/"' in txt:
        errors.append(f"{fp.name}: root-relative href='/' breaks local file:// preview")

    for m in re.finditer(
        r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        txt,
        re.S,
    ):
        try:
            json.loads(m.group(1))
        except Exception as exc:
            errors.append(f"{fp.name}: invalid JSON-LD ({exc})")

    for m in re.finditer(r'(?:src|href)="(images/[^"?#]+)"', txt):
        img_path = ROOT / m.group(1)
        if not img_path.exists():
            errors.append(f"{fp.name}: missing local image {m.group(1)}")

for xf in sorted(ROOT.glob("*.xml")):
    try:
        ET.parse(xf)
    except Exception as exc:
        errors.append(f"{xf.name}: invalid XML ({exc})")

for jf in sorted(ROOT.glob("*.json")):
    try:
        json.loads(jf.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{jf.name}: invalid JSON ({exc})")

if errors:
    print("VALIDATION FAILED:")
    for err in errors:
        print("  -", err)
    sys.exit(1)

print("VALIDATION PASSED: 0 errors across HTML, JSON-LD, images, XML, and JSON.")
