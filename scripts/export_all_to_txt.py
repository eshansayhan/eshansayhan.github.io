"""Export all existing root HTML pages' text into txt/<slug>.txt files.

Preserves txt/index.txt (already structured) and skips technical files
(404.html, offline.html, google verification file).
"""
from html.parser import HTMLParser
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
TXT_DIR = ROOT / "txt"
SKIP_FILES = {
    "index.html",
    "404.html",
    "offline.html",
    "googlef4087a9e005524eb.html",
}


class ContentExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_main = False
        self.main_depth = 0
        self.in_title = False
        self.skip_tag = False
        self.current_tag = ""
        self.buffer: list[str] = []
        self.title = ""
        self.description = ""
        self.blocks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if tag == "title":
            self.in_title = True
        elif tag == "meta" and attr_map.get("name", "").lower() == "description":
            self.description = attr_map.get("content", "").strip()
        elif tag == "main":
            self.in_main = True
            self.main_depth = 1
        elif self.in_main:
            if tag == "main":
                self.main_depth += 1
            if tag in ("script", "style", "noscript", "svg"):
                self.skip_tag = True
            elif tag in ("h1", "h2", "h3", "p", "li") and not self.skip_tag:
                self.current_tag = tag
                self.buffer = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag in ("script", "style", "noscript", "svg"):
            self.skip_tag = False
        elif self.in_main and tag == self.current_tag:
            text = " ".join("".join(self.buffer).split())
            if text:
                if tag in ("h1", "h2", "h3"):
                    self.blocks.append(f"## {text}")
                elif tag == "li":
                    self.blocks.append(f"- {text}")
                else:
                    self.blocks.append(text)
            self.current_tag = ""
            self.buffer = []
        elif self.in_main and tag == "main":
            self.main_depth -= 1
            if self.main_depth <= 0:
                self.in_main = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data
        elif self.in_main and not self.skip_tag and self.current_tag:
            self.buffer.append(data)


def main() -> None:
    TXT_DIR.mkdir(exist_ok=True)
    exported = 0
    for fp in sorted(ROOT.glob("*.html")):
        if fp.name in SKIP_FILES:
            continue
        out = TXT_DIR / f"{fp.stem}.txt"
        if out.exists():
            continue

        raw = fp.read_text(encoding="utf-8", errors="replace")
        parser = ContentExtractor()
        parser.feed(raw)

        clean_title = " ".join(parser.title.split()) or fp.stem.replace("-", " ").title()
        clean_desc = " ".join(parser.description.split()) or f"{clean_title} — Eshan Sayhan"
        body = "\n\n".join(parser.blocks) if parser.blocks else clean_desc

        content = (
            f"BASLIK: {clean_title}\n"
            f"ACIKLAMA: {clean_desc}\n"
            f"MOD: GUNCELLE\n\n"
            f"---\n\n"
            f"{body}\n"
        )
        out.write_text(content, encoding="utf-8")
        exported += 1
        print(f"Exported: {fp.name} -> txt/{out.name}")

    print(f"Done. Exported {exported} new .txt file(s) to txt/.")


if __name__ == "__main__":
    main()
