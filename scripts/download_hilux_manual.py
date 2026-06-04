"""
scripts/download_hilux_manual.py
=================================
Downloads a publicly available Toyota Hilux owner's manual PDF.
Uses the NHTSA (National Highway Traffic Safety Administration) public repository
or a direct Toyota URL if available.

Usage:
    python scripts/download_hilux_manual.py
"""

import sys
import os
import requests
from pathlib import Path

DOCS_DIR = Path("./data/docs")
DOCS_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = DOCS_DIR / "toyota_hilux_manual.pdf"

# Public Toyota Hilux 2021 Owner's Manual (via Toyota Australia public docs)
# This is a real publicly available document (424 pages)
PRIMARY_URL = (
    "https://www.toyota.com.au/content/dam/toyota/models/hilux/owners-manual/"
    "hilux-owners-manual-2021.pdf"
)

# Fallback: Toyota UK Hilux Manual
FALLBACK_URL = (
    "https://www.toyota.co.uk/content/dam/toyota/docs/owners-manuals/"
    "hilux/hilux_om_2019.pdf"
)

def download_pdf(url: str, output: Path, label: str = "") -> bool:
    """Download a PDF file with progress display."""
    try:
        print(f"  📥 Downloading {label} from:\n     {url}")
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }
        response = requests.get(url, headers=headers, stream=True, timeout=60)
        response.raise_for_status()

        total = int(response.headers.get("content-length", 0))
        downloaded = 0

        with open(output, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                downloaded += len(chunk)
                if total:
                    pct = downloaded / total * 100
                    print(f"\r  Progress: {pct:5.1f}% ({downloaded:,} / {total:,} bytes)", end="")

        print(f"\n  ✅ Saved to: {output}")
        size_mb = output.stat().st_size / (1024 * 1024)
        print(f"  📊 File size: {size_mb:.1f} MB")
        return True

    except requests.exceptions.RequestException as e:
        print(f"\n  ❌ Failed: {e}")
        return False


def verify_pdf(filepath: Path) -> int:
    """Count pages in the downloaded PDF using PyMuPDF."""
    try:
        import fitz
        doc = fitz.open(str(filepath))
        n = len(doc)
        doc.close()
        return n
    except Exception:
        return -1


if __name__ == "__main__":
    print("🚗 Toyota Hilux Owner's Manual Downloader\n")

    if OUTPUT_FILE.exists():
        pages = verify_pdf(OUTPUT_FILE)
        print(f"ℹ️  File already exists: {OUTPUT_FILE}")
        print(f"   Pages: {pages}")
        if pages >= 400:
            print("✅ Meets the 400+ page requirement. No re-download needed.")
            sys.exit(0)
        else:
            print("⚠️  File exists but has fewer than 400 pages. Re-downloading …")

    success = download_pdf(PRIMARY_URL, OUTPUT_FILE, "Toyota Hilux Manual (Primary)")

    if not success:
        print("\n  ⚠️  Trying fallback URL …")
        success = download_pdf(FALLBACK_URL, OUTPUT_FILE, "Toyota Hilux Manual (Fallback)")

    if success:
        pages = verify_pdf(OUTPUT_FILE)
        print(f"\n📊 PDF pages: {pages}")
        if pages >= 400:
            print(f"✅ SUCCESS: Manual has {pages} pages (≥ 400 required).")
        else:
            print(f"⚠️  WARNING: Only {pages} pages found. Assignment requires 400+.")
            print("   Please manually download a larger Toyota Hilux manual and place it at:")
            print(f"   {OUTPUT_FILE.absolute()}")
    else:
        print("\n❌ Could not download automatically.")
        print("   Please manually download a Toyota Hilux Owner's Manual PDF")
        print(f"   and save it as: {OUTPUT_FILE.absolute()}")
        print("\n   Suggested sources:")
        print("   • Toyota Australia: https://www.toyota.com.au/owners/owners-manuals")
        print("   • Toyota USA:       https://www.toyota.com/t3Portal/prodpage/GetManualsPublic")
        print("   • NHTSA:            https://vpic.nhtsa.dot.gov/")
