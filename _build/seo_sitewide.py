#!/usr/bin/env python3
"""Sitewide SEO / technical clean-up applied to every existing HTML page.

Idempotent. Run from anywhere:  python3 _build/seo_sitewide.py

 1. Internal links, canonicals and hreflang -> clean URLs (/es/nosotros/) that match
    what Vercel serves (cleanUrls + trailingSlash); no more 308 hops.
 2. Footer "Servicios" column + brand blurb aligned with the new service structure.
 3. Hero foreground PNG (1.8 MB) -> WebP (same artwork, ~180 KB).
 4. og:image -> 1200x630 JPG, plus og:url / og:site_name / og:locale / twitter:* /
    robots meta where missing.
 5. Cache-bust CSS/JS version.
"""
import glob
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "20261202"
SITE = "https://www.fhi.cl"
SITE_NAME = "FHI Ingeniería y Construcción"

FOOTER_SERVICES = {
    "es": [
        ("ingenieria-de-la-construccion", "Ingeniería de la Construcción"),
        ("campanas-geotecnicas-hidrogeologicas", "Campañas Geotécnicas e Hidrogeológicas"),
        ("talleres-de-valor", "Talleres de Valor"),
        ("ito-cqa", "ITO y CQA"),
        ("gestion-de-proyectos-back-office", "Gestión de Proyectos y Back Office"),
    ],
    "en": [
        ("construction-engineering", "Construction Engineering"),
        ("geotechnical-hydrogeological-campaigns", "Geotechnical & Hydrogeological Campaigns"),
        ("value-workshops", "Value Workshops"),
        ("construction-inspection-cqa", "Construction Inspection & CQA"),
        ("project-management-back-office", "Project Management & Back Office"),
    ],
}
FOOTER_BLURB = {
    "es": "Ingeniería y construcción para la minería: constructibilidad, campañas geotécnicas e hidrogeológicas, ITO y CQA.",
    "en": "Engineering and construction for mining: constructability, geotechnical and hydrogeological campaigns, construction inspection (ITO) and CQA.",
}
HUB = {"es": "/es/servicios/", "en": "/en/services/"}


def clean_urls(s: str) -> str:
    def repl(m):
        prefix, name = m.group(1), m.group(2)
        return prefix if name == "index" else f"{prefix}{name}/"

    return re.sub(r"((?:https://www\.fhi\.cl)?/(?:es|en)/)([a-z-]+)\.html", repl, s)


def footer_services(s: str, lang: str) -> str:
    title = "Servicios" if lang == "es" else "Services"
    links = "\n".join(
        f'          <a href="{HUB[lang]}{slug}/">{label}</a>' for slug, label in FOOTER_SERVICES[lang]
    )
    block = f'<div class="footer-col"><h4>{title}</h4>\n{links}\n        </div>'
    return re.sub(
        r'<div class="footer-col"><h4>(?:Servicios|Services)</h4>.*?</div>',
        block,
        s,
        count=1,
        flags=re.S,
    )


def footer_blurb(s: str, lang: str) -> str:
    return re.sub(
        r'(<div class="footer-brand">\s*<img[^>]*>\s*<p>).*?(</p>)',
        lambda m: m.group(1) + FOOTER_BLURB[lang] + m.group(2),
        s,
        count=1,
        flags=re.S,
    )


def head_meta(s: str, lang: str) -> str:
    canon = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    title = re.search(r"<title>(.*?)</title>", s, re.S)
    desc = re.search(r'<meta name="description" content="([^"]*)"', s)
    if not (canon and title and desc):
        return s
    # Shared 1200x630 JPG for every top-level page (WebP is not reliably supported by all scrapers).
    s = re.sub(
        r'(<meta property="og:image" content=")[^"]*(")',
        rf"\g<1>{SITE}/assets/img/og-fhi.jpg\g<2>",
        s,
    )
    img = re.search(r'<meta property="og:image" content="([^"]+)"', s)
    img = img.group(1) if img else f"{SITE}/assets/img/og-fhi.jpg"
    locale = "es_CL" if lang == "es" else "en_US"
    wanted = [
        ("og:url", f'<meta property="og:url" content="{canon.group(1)}">'),
        ("og:site_name", f'<meta property="og:site_name" content="{SITE_NAME}">'),
        ("og:locale", f'<meta property="og:locale" content="{locale}">'),
        ("twitter:card", '<meta name="twitter:card" content="summary_large_image">'),
        ("twitter:title", f'<meta name="twitter:title" content="{title.group(1).strip()}">'),
        ("twitter:description", f'<meta name="twitter:description" content="{desc.group(1)}">'),
        ("twitter:image", f'<meta name="twitter:image" content="{img}">'),
        ("robots", '<meta name="robots" content="index, follow, max-image-preview:large">'),
    ]
    add = []
    for key, tag in wanted:
        if key == "robots":
            present = 'name="robots"' in s
        elif key.startswith("twitter"):
            present = f'name="{key}"' in s
        else:
            present = f'property="{key}"' in s
        if not present:
            add.append("  " + tag)
    if add:
        s = s.replace('  <link rel="icon"', "\n".join(add) + '\n  <link rel="icon"', 1)
    return s


def strip_phone(s: str) -> str:
    """Phone number removed site-wide (footer link + contact-info item). Contact is by email/form."""
    s = re.sub(r'\n[ \t]*<a href="tel:[^"]*">[^<]*</a>', "", s)
    s = re.sub(r'\n[ \t]*<div class="contact-info__item"><strong>(?:Teléfono|Phone)</strong>.*?</div>', "", s)
    return s


def process(path: Path, lang: str):
    s = path.read_text(encoding="utf8")
    o = s
    s = clean_urls(s)
    s = footer_services(s, lang)
    s = footer_blurb(s, lang)
    s = strip_phone(s)
    s = s.replace("hero-layered-fg.png", "hero-layered-fg.webp")
    s = re.sub(r"(/assets/(?:css|js)/[a-z.]+)\?v=\d+", rf"\1?v={VERSION}", s)
    s = head_meta(s, lang)
    if s != o:
        path.write_text(s, encoding="utf8")
    return s != o


def main():
    changed = 0
    for lang in ("es", "en"):
        for f in sorted(glob.glob(str(ROOT / lang / "*.html"))):
            changed += process(Path(f), lang)
    # nested pages (services): only phone removal; they carry their own head/meta
    for lang in ("es", "en"):
        for f in sorted(glob.glob(str(ROOT / lang / "*" / "**" / "*.html"), recursive=True)):
            p = Path(f)
            t = p.read_text(encoding="utf8")
            n = strip_phone(t)
            if n != t:
                p.write_text(n, encoding="utf8")
                changed += 1
    mail = ROOT / "mail" / "index.html"
    if mail.exists():
        s = mail.read_text(encoding="utf8")
        n = clean_urls(s)
        n = re.sub(r"(/assets/(?:css|js)/[a-z.]+)\?v=\d+", rf"\1?v={VERSION}", n)
        if n != s:
            mail.write_text(n, encoding="utf8")
            changed += 1
    print("files changed:", changed)


if __name__ == "__main__":
    main()
