"""Auto-sync content from txt/ and images/ into the static site.

What it does:
  1. Reads txt/index.txt and syncs homepage hero/stats/Pobi text into index.html.
  2. Scans images/ automatically and updates the Photo Gallery in index.html,
     galeri.html, and sitemap-images.xml.
  3. For every other txt/<name>.txt file (e.g. txt/123.txt), generates <name>.html
     with full site layout, SEO meta tags, canonical URL, GA4, and optional image.
  4. Regenerates sitemap.xml via scripts/generate_sitemap.py.
"""
from html import escape as html_escape
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
TXT_DIR = ROOT / "txt"
IMAGES_DIR = ROOT / "images"
BASE_URL = "https://eshansayhan.github.io"

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif"}
SKIP_IMAGES = {"icon-192.png", "icon-512.png", "eshan-sayhan.jpeg", "og-cover.png"}
SPECIAL_TXT = {"index.txt", "oyunlar.txt", "en.txt"}
KNOWN_CAPTIONS = {
    "EshanSayhan.jpeg": "Resmi Profil Portresi",
    "pobi.png": "Pobi — Orijinal Karakter",
    "tiktok-qr.png": "TikTok QR Kodu",
}


def parse_kv_file(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip().upper()] = v.strip()
    return data


def parse_page_txt(path: Path) -> tuple[dict[str, str], str]:
    raw = path.read_text(encoding="utf-8", errors="replace").strip()
    meta: dict[str, str] = {}
    body = raw

    if "\n---" in raw:
        header, body = raw.split("\n---", 1)
        body = body.strip()
        for line in header.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().upper()] = v.strip()

    slug_title = path.stem.replace("-", " ").replace("_", " ").title()
    meta.setdefault("BASLIK", slug_title)
    if "ACIKLAMA" not in meta:
        first_line = " ".join(body.split())[:155]
        meta["ACIKLAMA"] = first_line or f"{meta['BASLIK']} — Eshan Sayhan"
    return meta, body


def markdown_body_to_html(body: str) -> str:
    blocks = re.split(r"\r?\n\s*\r?\n", body.strip())
    out: list[str] = []
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        if len(lines) == 1 and lines[0].startswith("## "):
            out.append(f"<h2>{html_escape(lines[0][3:].strip())}</h2>")
        elif len(lines) == 1 and lines[0].startswith("# "):
            out.append(f"<h2>{html_escape(lines[0][2:].strip())}</h2>")
        else:
            joined = "<br>\n".join(html_escape(ln) for ln in lines)
            out.append(f"<p>{joined}</p>")
    return "\n                ".join(out) if out else "<p>İçerik yakında eklenecek.</p>"


def pretty_caption(filename: str) -> str:
    if filename in KNOWN_CAPTIONS:
        return KNOWN_CAPTIONS[filename]
    stem = Path(filename).stem.replace("-", " ").replace("_", " ").strip()
    return stem.title() or filename


def sync_index_txt() -> bool:
    idx_txt = TXT_DIR / "index.txt"
    idx_html = ROOT / "index.html"
    if not idx_txt.exists() or not idx_html.exists():
        return False

    kv = parse_kv_file(idx_txt)
    orig = idx_html.read_text(encoding="utf-8", errors="replace")
    txt = orig

    if "AD" in kv:
        ad = html_escape(kv["AD"])
        txt = re.sub(
            r'(<h1 id="profile-name-heading" class="profile-name">\s*).*?(\s*<i class="fa-solid fa-circle-check)',
            rf"\g<1>{ad}\g<2>",
            txt,
            count=1,
            flags=re.S,
        )
    if "UNVAN" in kv:
        unvan = html_escape(kv["UNVAN"])
        txt = re.sub(
            r'(<h2 class="profile-title"[^>]*>).*?(</h2>)',
            rf"\g<1>{unvan}\g<2>",
            txt,
            count=1,
            flags=re.S,
        )
    if "BIO" in kv:
        bio = html_escape(kv["BIO"])
        txt = re.sub(
            r'(<p class="profile-bio"[^>]*>\s*).*?(\s*</p>)',
            rf"\g<1>{bio}\g<2>",
            txt,
            count=1,
            flags=re.S,
        )
    for label, key in [("Takipçi", "TAKIPCI"), ("Dinlenme", "DINLENME"), ("Entity Rank", "RANK")]:
        if key in kv:
            val = html_escape(kv[key])
            txt = re.sub(
                rf'(<span class="stat-value">).*?(</span>\s*<span class="stat-label">{re.escape(label)}</span>)',
                rf"\g<1>{val}\g<2>",
                txt,
                count=1,
                flags=re.S,
            )
    if "POBI_BASLIK" in kv:
        pb = html_escape(kv["POBI_BASLIK"])
        txt = re.sub(
            r'(<!-- Pobi Karakter Kartı -->.*?<h3>).*?(</h3>)',
            rf"\g<1>{pb}\g<2>",
            txt,
            count=1,
            flags=re.S,
        )
    if "POBI_ACIKLAMA" in kv:
        pa = html_escape(kv["POBI_ACIKLAMA"])
        txt = re.sub(
            r'(<!-- Pobi Karakter Kartı -->.*?<h3>.*?</h3>\s*<p>).*?(</p>)',
            rf"\g<1>{pa}\g<2>",
            txt,
            count=1,
            flags=re.S,
        )

    if txt != orig:
        idx_html.write_text(txt, encoding="utf-8")
        print("Synced index.html from txt/index.txt")
        return True
    return False


def generate_webp_copies() -> int:
    """Create optimized .webp copies for images in images/ (requires Pillow)."""
    if not IMAGES_DIR.exists():
        return 0
    try:
        from PIL import Image
    except ImportError:
        return 0

    created = 0
    for p in sorted(IMAGES_DIR.iterdir()):
        if not p.is_file() or p.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            continue
        if p.name in SKIP_IMAGES:
            continue
        webp_path = p.with_suffix(".webp")
        if webp_path.exists() and webp_path.stat().st_mtime >= p.stat().st_mtime:
            continue
        try:
            img = Image.open(p)
            if p.suffix.lower() == ".png":
                img = img.convert("RGBA")
            else:
                img = img.convert("RGB")
            img.save(webp_path, "WEBP", quality=82, method=6)
            created += 1
            print(f"Generated WebP: images/{webp_path.name}")
        except Exception as exc:
            print(f"WebP skip ({p.name}): {exc}")
    return created


def sync_games_txt() -> None:
    games_txt = TXT_DIR / "oyunlar.txt"
    if not games_txt.exists():
        return
    games: list[dict] = []
    for raw_line in games_txt.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 8:
            continue
        gid, title, badge, icon, desc, url, cta, ext_str = parts[:8]
        icon_class = "play" if gid == "google-play" else ("steam" if gid == "steam" else "")
        badge_icon = "fa-brands fa-google-play" if gid == "google-play" else ("fa-brands fa-steam" if gid == "steam" else "fa-solid fa-play")
        cta_icon = "fa-brands fa-google-play" if gid == "google-play" else ("fa-brands fa-steam" if gid == "steam" else "fa-solid fa-play")
        games.append({
            "id": gid,
            "title": title,
            "badge": badge,
            "badgeIcon": badge_icon,
            "icon": icon,
            "iconClass": icon_class,
            "description": desc,
            "url": url,
            "cta": cta,
            "ctaIcon": cta_icon,
            "external": ext_str.lower() in {"evet", "yes", "true", "1"},
        })
    if games:
        out_path = ROOT / "games.json"
        new_json = json.dumps(games, ensure_ascii=False, indent=2) + "\n"
        if not out_path.exists() or out_path.read_text(encoding="utf-8") != new_json:
            out_path.write_text(new_json, encoding="utf-8")
            print(f"Synced games.json from txt/oyunlar.txt ({len(games)} games)")


def sync_en_txt() -> None:
    en_txt = TXT_DIR / "en.txt"
    en_html = ROOT / "en" / "index.html"
    if not en_txt.exists() or not en_html.exists():
        return
    kv = parse_kv_file(en_txt)
    orig = en_html.read_text(encoding="utf-8", errors="replace")
    txt = orig
    if "NAME" in kv:
        txt = re.sub(
            r'(<h1>\s*).*?(\s*<i class="fa-solid fa-circle-check)',
            rf"\g<1>{html_escape(kv['NAME'])}\g<2>",
            txt,
            count=1,
            flags=re.S,
        )
    if "BIO" in kv:
        txt = re.sub(
            r'(<section class="en-hero">.*?<p[^>]*>\s*).*?(\s*</p>)',
            rf"\g<1>{html_escape(kv['BIO'])}\g<2>",
            txt,
            count=1,
            flags=re.S,
        )
    if "POBI_TITLE" in kv:
        txt = re.sub(
            r'(alt="Pobi mascot character"[^>]*>\s*<h3>).*?(</h3>)',
            rf"\g<1>{html_escape(kv['POBI_TITLE'])}\g<2>",
            txt,
            count=1,
            flags=re.S,
        )
    if "POBI_DESC" in kv:
        txt = re.sub(
            r'(alt="Pobi mascot character"[^>]*>\s*<h3>.*?</h3>\s*<p>).*?(</p>)',
            rf"\g<1>{html_escape(kv['POBI_DESC'])}\g<2>",
            txt,
            count=1,
            flags=re.S,
        )
    if txt != orig:
        en_html.write_text(txt, encoding="utf-8")
        print("Synced en/index.html from txt/en.txt")


def update_llms_files(extra_pages: list[dict[str, str]]) -> None:
    if not extra_pages:
        return
    for fname in ("llms.txt", "llms-full.txt"):
        p = ROOT / fname
        if not p.exists():
            continue
        content = p.read_text(encoding="utf-8", errors="replace")
        additions = []
        for page in extra_pages:
            full_url = f"{BASE_URL}/{page['url']}"
            if full_url not in content:
                additions.append(f"- [{page['title']}]({full_url})")
        if additions:
            content = content.rstrip() + "\n" + "\n".join(additions) + "\n"
            p.write_text(content, encoding="utf-8")
            print(f"Updated {fname} with {len(additions)} new page(s).")


def sync_images_gallery() -> list[str]:
    if not IMAGES_DIR.exists():
        return []

    raw_files = [
        p for p in IMAGES_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS and p.name not in SKIP_IMAGES
    ]
    base_stems = {p.stem for p in raw_files if p.suffix.lower() in {".png", ".jpg", ".jpeg"}}
    imgs = sorted(
        [
            p.name for p in raw_files
            if not (p.suffix.lower() == ".webp" and p.stem in base_stems)
        ],
        key=lambda n: (0 if n == "EshanSayhan.jpeg" else 1 if n == "pobi.png" else 2, n.lower()),
    )

    figures = []
    for name in imgs:
        cap = html_escape(pretty_caption(name))
        figures.append(
            f'                <figure class="gallery-item">\n'
            f'                    <img src="images/{html_escape(name)}" alt="Eshan Sayhan - {cap}" title="{cap}" loading="lazy">\n'
            f'                    <figcaption>{cap}</figcaption>\n'
            f'                </figure>'
        )
    gallery_html = '<div class="gallery-grid">\n' + "\n".join(figures) + "\n            </div>"

    for page_name in ("index.html", "galeri.html"):
        page = ROOT / page_name
        if not page.exists():
            continue
        orig = page.read_text(encoding="utf-8", errors="replace")
        new = re.sub(
            r'<div class="gallery-grid">.*?</div>',
            gallery_html,
            orig,
            count=1,
            flags=re.S,
        )
        if new != orig:
            page.write_text(new, encoding="utf-8")
            print(f"Synced gallery in {page_name} ({len(imgs)} images)")

    # Update sitemap-images.xml
    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
        '  <url>',
        f'    <loc>{BASE_URL}/</loc>',
    ]
    for name in imgs:
        cap = xml_escape(pretty_caption(name))
        xml_lines.append('    <image:image>')
        xml_lines.append(f'      <image:loc>{BASE_URL}/images/{xml_escape(name)}</image:loc>')
        xml_lines.append(f'      <image:title>{cap}</image:title>')
        xml_lines.append('    </image:image>')
    xml_lines.extend(['  </url>', '</urlset>'])
    (ROOT / "sitemap-images.xml").write_text("\n".join(xml_lines) + "\n", encoding="utf-8")
    return imgs


def sync_existing_page_text(html_text: str, meta: dict[str, str], body: str) -> str:
    """Safely sync title, description, headings, and paragraphs inside <main>
    while preserving iframes, galleries, forms, buttons, and CSS classes."""
    updated = html_text
    t_esc = html_escape(meta["BASLIK"])
    d_esc = html_escape(meta["ACIKLAMA"])
    updated = re.sub(r"<title>.*?</title>", f"<title>{t_esc}</title>", updated, count=1, flags=re.S)
    if '<meta name="description"' in updated:
        updated = re.sub(
            r'<meta\s+name="description"\s+content="[^"]*"\s*/?>',
            f'<meta name="description" content="{d_esc}">',
            updated,
            count=1,
        )

    main_match = re.search(r"(<main[^>]*>)(.*?)(</main>)", updated, flags=re.S | re.I)
    if not main_match or not body.strip():
        return updated

    # Split body into heading blocks (## ...) and plain paragraph blocks
    raw_blocks = re.split(r"\r?\n\s*\r?\n", body.strip())
    headings: list[str] = []
    paragraphs: list[str] = []
    for blk in raw_blocks:
        line = " ".join(blk.split()).strip()
        if not line or line.startswith("- "):
            continue
        if line.startswith("## "):
            headings.append(line[3:].strip())
        elif line.startswith("# "):
            headings.append(line[2:].strip())
        else:
            paragraphs.append(line)

    inner = main_match.group(2)

    # Replace headings in order, keeping any leading <i ...></i> icon intact
    h_idx = 0

    def repl_heading(m: re.Match[str]) -> str:
        nonlocal h_idx
        if h_idx >= len(headings):
            return m.group(0)
        open_tag, content, close_tag = m.group(1), m.group(2), m.group(3)
        if re.search(r"<(?:iframe|svg|button|input|form)\b", content, re.I):
            return m.group(0)
        icon_m = re.match(r"(\s*<i\b[^>]*></i>\s*)", content, re.I)
        prefix = icon_m.group(1) if icon_m else ""
        new_text = html_escape(headings[h_idx])
        h_idx += 1
        return f"{open_tag}{prefix}{new_text}{close_tag}"

    inner = re.sub(r"(<h[1-3]\b[^>]*>)(.*?)(</h[1-3]>)", repl_heading, inner, flags=re.S | re.I)

    # Replace simple text <p> elements in order (skip those with embeds/forms/links-only)
    p_idx = 0

    def repl_para(m: re.Match[str]) -> str:
        nonlocal p_idx
        if p_idx >= len(paragraphs):
            return m.group(0)
        open_tag, content, close_tag = m.group(1), m.group(2), m.group(3)
        if re.search(r"<(?:iframe|svg|button|input|form|img|a\b)", content, re.I):
            return m.group(0)
        if not content.strip():
            return m.group(0)
        new_text = html_escape(paragraphs[p_idx])
        p_idx += 1
        return f"{open_tag}{new_text}{close_tag}"

    inner = re.sub(r"(<p\b[^>]*>)(.*?)(</p>)", repl_para, inner, flags=re.S | re.I)

    return updated[:main_match.start()] + main_match.group(1) + inner + main_match.group(3) + updated[main_match.end():]


def build_txt_pages() -> list[dict[str, str]]:
    if not TXT_DIR.exists():
        return []

    generated: list[dict[str, str]] = []
    for txt_file in sorted(TXT_DIR.glob("*.txt")):
        if txt_file.name.lower() in SPECIAL_TXT:
            continue

        meta, body = parse_page_txt(txt_file)
        slug = txt_file.stem
        out_path = ROOT / f"{slug}.html"
        mod = meta.get("MOD", "").upper()

        # Safe full-text sync for existing rich pages (preserves iframes, galleries, forms)
        if out_path.exists() and mod == "GUNCELLE":
            orig = out_path.read_text(encoding="utf-8", errors="replace")
            updated = sync_existing_page_text(orig, meta, body)
            if updated != orig:
                out_path.write_text(updated, encoding="utf-8")
                print(f"Synced full text: {out_path.name} from txt/{txt_file.name}")
            continue

        title = html_escape(meta["BASLIK"])
        desc = html_escape(meta["ACIKLAMA"])
        canonical = f"{BASE_URL}/{slug}.html"
        og_image = meta.get("RESIM", "images/EshanSayhan.jpeg")
        og_abs = og_image if og_image.startswith("http") else f"{BASE_URL}/{og_image.lstrip('/')}"
        featured_img_html = ""
        if meta.get("RESIM"):
            featured_img_html = (
                f'            <figure style="margin:0 0 24px 0; text-align:center;">\n'
                f'                <img src="{html_escape(og_image)}" alt="{title}" loading="lazy" '
                f'style="max-width:100%; border-radius:14px; border:1px solid rgba(32,213,236,0.25);">\n'
                f'            </figure>\n'
            )

        body_html = markdown_body_to_html(body)
        page_html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-1L4CTETSHD"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag('js', new Date());
      gtag('config', 'G-1L4CTETSHD');
    </script>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} | Eshan Sayhan</title>
    <meta name="description" content="{desc}">
    <meta name="robots" content="index, follow, max-image-preview:large">
    <meta name="theme-color" content="#20D5EC">
    <link rel="canonical" href="{canonical}">
    <meta property="og:type" content="article">
    <meta property="og:title" content="{title} | Eshan Sayhan">
    <meta property="og:description" content="{desc}">
    <meta property="og:url" content="{canonical}">
    <meta property="og:image" content="{html_escape(og_abs)}">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title} | Eshan Sayhan">
    <meta name="twitter:description" content="{desc}">
    <meta name="twitter:image" content="{html_escape(og_abs)}">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link rel="stylesheet" href="style.css">
    <link rel="manifest" href="manifest.json">
    <script src="main.js" defer></script>
</head>
<body data-txt="txt/{slug}.txt">
    <header class="site-header">
        <nav class="nav-container" aria-label="Ana Navigasyon">
            <a href="index.html" class="logo"><i class="fa-solid fa-cube"></i> Eshan</a>
            <ul class="nav-menu">
                <li><a href="index.html">Ana Sayfa</a></li>
                <li><a href="about.html">Hakkımda</a></li>
                <li><a href="music.html">Müzik</a></li>
                <li><a href="blog.html">Blog</a></li>
                <li><a href="galeri.html">Galeri</a></li>
                <li><a href="links.html">Bağlantılar</a></li>
                <li><a href="iletisim.html">İletişim</a></li>
                <li class="theme-toggle"><button id="theme-toggle-btn" title="Tema Değiştir" style="background:transparent; border:none; color:#20D5EC; cursor:pointer; font-size:1.2rem;"><i id="theme-icon" class="fa-solid fa-moon"></i></button></li>
            </ul>
        </nav>
    </header>

    <main class="container">
        <article class="page-content reveal">
            <p style="margin-bottom:14px;"><a href="index.html" style="color:#20D5EC; text-decoration:none; font-weight:600;">&larr; Ana Sayfaya Dön</a></p>
            <h1>{title}</h1>
{featured_img_html}                {body_html}
        </article>
    </main>

    <footer class="site-footer">
        <div class="footer-legal">
            <ul class="legal-links">
                <li><a href="gizlilik-politikasi.html">Gizlilik Politikası</a></li>
                <li><a href="cerez-politikasi.html">Çerez Politikası</a></li>
                <li><a href="kullanim-sartlari.html">Kullanım Şartları</a></li>
                <li><a href="kvkk.html">KVKK</a></li>
            </ul>
            <p class="copyright">&copy; 2026 Eshan Sayhan. Tüm Hakları Saklıdır.</p>
        </div>
    </footer>
</body>
</html>
"""
        out_path.write_text(page_html, encoding="utf-8")
        print(f"Generated page: {out_path.name} from txt/{txt_file.name}")
        generated.append({"title": meta["BASLIK"], "url": f"{slug}.html", "keywords": slug.lower()})

    return generated


def update_search_index(extra_pages: list[dict[str, str]]) -> None:
    si_path = ROOT / "search-index.json"
    if not si_path.exists() or not extra_pages:
        return
    try:
        items = json.loads(si_path.read_text(encoding="utf-8"))
    except Exception:
        return
    existing_urls = {i.get("url") for i in items}
    changed = False
    for p in extra_pages:
        if p["url"] not in existing_urls:
            items.append(p)
            changed = True
    if changed:
        si_path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Updated search-index.json with {len(extra_pages)} txt page(s).")


def main() -> None:
    sync_index_txt()
    sync_games_txt()
    sync_en_txt()
    webp_count = generate_webp_copies()
    imgs = sync_images_gallery()
    pages = build_txt_pages()
    update_search_index(pages)
    update_llms_files(pages)
    gen_sm = ROOT / "scripts" / "generate_sitemap.py"
    if gen_sm.exists():
        subprocess.run([sys.executable, str(gen_sm)], check=True)
    print(f"Done. Gallery images: {len(imgs)}, WebP generated: {webp_count}, Generated txt pages: {len(pages)}")


if __name__ == "__main__":
    main()
