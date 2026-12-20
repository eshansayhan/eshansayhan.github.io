"""Watch txt/ and images/ and automatically run build_from_txt.py on every save."""
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
WATCH_DIRS = [ROOT / "txt", ROOT / "images"]
BUILD_SCRIPT = ROOT / "scripts" / "build_from_txt.py"


def snapshot() -> dict[str, float]:
    state: dict[str, float] = {}
    for d in WATCH_DIRS:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if p.is_file():
                try:
                    state[str(p)] = p.stat().st_mtime
                except OSError:
                    pass
    return state


def run_build() -> None:
    print("\n[SYNC] Değişiklik algılandı -> HTML, galeri ve sitemap güncelleniyor...")
    subprocess.run([sys.executable, str(BUILD_SCRIPT)], check=False)
    print("[SYNC] Hazır! Yeni değişiklikler izleniyor (kapatmak için Ctrl+C)...")


def main() -> None:
    print("=== Eshan Sayhan Otomatik TXT & Resim İzleyici ===")
    print("İzlenen klasörler: txt/ ve images/")
    run_build()
    prev = snapshot()
    try:
        while True:
            time.sleep(1.0)
            curr = snapshot()
            if curr != prev:
                prev = curr
                run_build()
    except KeyboardInterrupt:
        print("\nİzleyici durduruldu.")


if __name__ == "__main__":
    main()
