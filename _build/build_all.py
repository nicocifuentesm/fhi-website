#!/usr/bin/env python3
"""Single entry point: regenerate the whole site in the right order, then run the checks.

    python3 _build/build_all.py            # build + check
    python3 _build/build_all.py --no-check # build only
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
STEPS = [
    "build_home.py",      # Home + Nosotros/About
    "build_services.py",  # services hub + 5 services, sitemap, 404, contact selects
    "build_content.py",   # technical notes + work-type pages
    "build_pages.py",     # Projects, Insights, Sustainability, Careers, Contact intro, Portal
    "seo_sitewide.py",    # normalization: clean URLs, titles, images, footers (run twice: idempotent)
    "seo_sitewide.py",
]


def main():
    for step in STEPS:
        print(f"==> {step}")
        subprocess.run([sys.executable, str(HERE / step)], check=True)
    if "--no-check" not in sys.argv:
        print("==> check_site.py")
        subprocess.run([sys.executable, str(HERE / "check_site.py")], check=True)


if __name__ == "__main__":
    main()
