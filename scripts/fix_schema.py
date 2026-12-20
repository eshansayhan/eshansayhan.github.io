"""Deprecated legacy helper kept with portable paths.

Removes self-serving aggregateRating from LocalBusiness JSON-LD blocks
instead of adding one, in line with Google Rich Results guidelines.
"""
from pathlib import Path
import re

AGG_PATTERN = re.compile(
    r',?\s*"aggregateRating"\s*:\s*\{\s*"@type"\s*:\s*"AggregateRating"\s*,\s*'
    r'"ratingValue"\s*:\s*"[^"]*"\s*,\s*"reviewCount"\s*:\s*"[^"]*"\s*\}',
    re.S,
)


def clean_schema(file_path: Path) -> bool:
    content = file_path.read_text(encoding="utf-8", errors="replace")
    new_content, count = AGG_PATTERN.subn("", content)
    if count:
        file_path.write_text(new_content, encoding="utf-8")
        print(f"Cleaned {file_path} ({count} removed)")
        return True
    return False


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    updated = sum(
        clean_schema(p)
        for p in sorted(root.rglob("*.html"))
        if ".git" not in p.parts
    )
    print(f"Done. Updated {updated} files.")
