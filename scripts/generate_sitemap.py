from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://eshansayhan.github.io"

EXCLUDED_FILES = {
    "404.html",
    "offline.html",
    "googlef4087a9e005524eb.html",
    "profile_template.html",
}
EXCLUDED_DIRS = {".git", ".github", ".agents", "templates", "scripts"}

urls = []

for path in ROOT.rglob("*.html"):
    rel = path.relative_to(ROOT)
    if any(part in EXCLUDED_DIRS for part in rel.parts):
        continue
    if path.name in EXCLUDED_FILES:
        continue

    url_path = "/" + str(rel).replace("\\", "/")
    if path.name == "index.html" and rel.parent == Path("."):
        url_path = "/"
    urls.append(url_path)

urls.sort()
today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

xml = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
]
for url_path in urls:
    xml.append("  <url>")
    xml.append(f"    <loc>{BASE_URL}{url_path}</loc>")
    xml.append(f"    <lastmod>{today}</lastmod>")
    xml.append("  </url>")
xml.append("</urlset>")

(ROOT / "sitemap.xml").write_text("\n".join(xml) + "\n", encoding="utf-8")
print(f"Sitemap oluşturuldu: {len(urls)} URL")
