"""Automatically fetch latest horizontal videos and vertical Shorts from YouTube RSS.

No API key required. Uses YouTube's official public RSS feeds:
  - UULF<id>: regular horizontal uploads
  - UUSH<id>: vertical YouTube Shorts
Falls back to the combined channel_id feed and splits by /shorts/ URL if needed.
"""
from datetime import datetime, timezone
from pathlib import Path
import json
import os
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape as xml_escape

CHANNEL_HANDLE = "@eshansayhan"
CHANNEL_URL = f"https://www.youtube.com/{CHANNEL_HANDLE}"
ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = ROOT_DIR / "youtube-feed.json"
VIDEO_SITEMAP_PATH = ROOT_DIR / "sitemap-videos.xml"
MAX_VIDEOS = 6
MAX_SHORTS = 6

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
}

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}


def fetch_text(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def resolve_channel_id(channel_url: str) -> str:
    env_id = os.environ.get("YOUTUBE_CHANNEL_ID", "").strip()
    if re.fullmatch(r"UC[a-zA-Z0-9_-]{20,}", env_id):
        return env_id

    # Reuse previously saved channelId if valid
    if OUTPUT_PATH.exists():
        try:
            existing = json.loads(OUTPUT_PATH.read_text(encoding="utf-8"))
            saved_id = str(existing.get("channelId", "")).strip()
            if re.fullmatch(r"UC[a-zA-Z0-9_-]{20,}", saved_id):
                return saved_id
        except Exception:
            pass

    html = fetch_text(channel_url)
    patterns = [
        r'<meta\s+itemprop="identifier"\s+content="(UC[a-zA-Z0-9_-]{20,})"',
        r'"channelId":"(UC[a-zA-Z0-9_-]{20,})"',
        r'"externalId":"(UC[a-zA-Z0-9_-]{20,})"',
        r'channel_id=(UC[a-zA-Z0-9_-]{20,})',
    ]
    for pat in patterns:
        match = re.search(pat, html)
        if match:
            return match.group(1)

    raise RuntimeError(f"YouTube channel ID could not be resolved from {channel_url}")


def parse_feed(xml_text: str, force_short: bool | None = None) -> list[dict]:
    root = ET.fromstring(xml_text)
    items: list[dict] = []

    for entry in root.findall("atom:entry", NS):
        vid_el = entry.find("yt:videoId", NS)
        title_el = entry.find("atom:title", NS)
        pub_el = entry.find("atom:published", NS)
        link_el = entry.find("atom:link", NS)

        if vid_el is None or not vid_el.text:
            continue

        video_id = vid_el.text.strip()
        href = link_el.attrib.get("href", "") if link_el is not None else ""
        is_short = force_short if force_short is not None else ("/shorts/" in href)

        media_group = entry.find("media:group", NS)
        thumb_url = f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"
        if media_group is not None:
            thumb_el = media_group.find("media:thumbnail", NS)
            if thumb_el is not None and thumb_el.attrib.get("url"):
                thumb_url = thumb_el.attrib["url"]

        items.append(
            {
                "id": video_id,
                "title": (title_el.text or "").strip() if title_el is not None else "YouTube Video",
                "published": (pub_el.text or "").strip() if pub_el is not None else "",
                "url": href or (
                    f"https://www.youtube.com/shorts/{video_id}"
                    if is_short
                    else f"https://www.youtube.com/watch?v={video_id}"
                ),
                "thumbnail": thumb_url,
                "isShort": is_short,
            }
        )

    return items


def main() -> None:
    channel_id = resolve_channel_id(CHANNEL_URL)
    suffix = channel_id[2:]  # strip leading "UC"

    videos: list[dict] = []
    shorts: list[dict] = []

    # 1. Dedicated horizontal videos playlist (UULF...)
    try:
        uulf_xml = fetch_text(f"https://www.youtube.com/feeds/videos.xml?playlist_id=UULF{suffix}")
        videos = parse_feed(uulf_xml, force_short=False)[:MAX_VIDEOS]
    except urllib.error.HTTPError as e:
        print(f"Info: UULF feed unavailable ({e.code}), will use channel feed fallback.")

    # 2. Dedicated Shorts playlist (UUSH...)
    try:
        uush_xml = fetch_text(f"https://www.youtube.com/feeds/videos.xml?playlist_id=UUSH{suffix}")
        shorts = parse_feed(uush_xml, force_short=True)[:MAX_SHORTS]
    except urllib.error.HTTPError as e:
        print(f"Info: UUSH feed unavailable ({e.code}), will use channel feed fallback.")

    # 3. Fallback to main channel feed if either list is empty
    if not videos or not shorts:
        main_xml = fetch_text(f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}")
        combined = parse_feed(main_xml, force_short=None)
        if not videos:
            videos = [item for item in combined if not item["isShort"]][:MAX_VIDEOS]
        if not shorts:
            shorts = [item for item in combined if item["isShort"]][:MAX_SHORTS]

    payload = {
        "channelHandle": CHANNEL_HANDLE,
        "channelUrl": CHANNEL_URL,
        "channelId": channel_id,
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "videos": videos,
        "shorts": shorts,
    }

    OUTPUT_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # Also keep sitemap-videos.xml synchronized for Google Video SEO
    all_items = videos + shorts
    if all_items:
        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
            '        xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">',
            '  <url>',
            '    <loc>https://eshansayhan.github.io/</loc>',
        ]
        for item in all_items:
            vid_id = xml_escape(item["id"])
            title = xml_escape(item["title"] or "Eshan Sayhan Video")
            thumb = xml_escape(item["thumbnail"])
            pub = xml_escape(item["published"]) if item.get("published") else ""
            lines.append('    <video:video>')
            lines.append(f'      <video:thumbnail_loc>{thumb}</video:thumbnail_loc>')
            lines.append(f'      <video:title>{title}</video:title>')
            lines.append(f'      <video:description>{title} — Eshan Sayhan ({CHANNEL_HANDLE})</video:description>')
            lines.append(f'      <video:player_loc>https://www.youtube-nocookie.com/embed/{vid_id}</video:player_loc>')
            if pub:
                lines.append(f'      <video:publication_date>{pub}</video:publication_date>')
            lines.append('    </video:video>')
        lines.append('  </url>')
        lines.append('</urlset>')
        VIDEO_SITEMAP_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Updated {OUTPUT_PATH.name} and {VIDEO_SITEMAP_PATH.name}: {len(videos)} videos, {len(shorts)} shorts (channel {channel_id})")


if __name__ == "__main__":
    main()
