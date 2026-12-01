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


LABELS = {
    ">Enviar consulta<": ">Enviar mensaje<",
    ">Send inquiry<": ">Send message<",
}
NOSCRIPT = "<noscript><style>.reveal{opacity:1!important;transform:none!important}</style></noscript>"


def unify_labels(s: str) -> str:
    for old, new in LABELS.items():
        s = s.replace(old, new)
    return s


def drop_download_modal(s: str) -> str:
    """The PDF-request modal is dead markup now that no page offers downloads."""
    i = s.find('<div class="modal" id="download-modal"')
    if i < 0:
        return s
    depth, j = 0, i
    for m in re.finditer(r"</?div\b", s[i:]):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            j = i + m.start() + len("</div>")
            break
    return s[:i].rstrip(" \t") + s[j:].lstrip("\n")


def ensure_noscript(s: str) -> str:
    if "</head>" in s and NOSCRIPT not in s:
        s = s.replace("</head>", f"  {NOSCRIPT}\n</head>", 1)
    return s


BRAND_FULL = {"es": "FHI Ingeniería y Construcción", "en": "FHI Engineering &amp; Construction"}


def normalize_titles(s: str, lang: str) -> str:
    """Same brand suffix on every page: '... | FHI Ingeniería y Construcción' / '... | FHI Engineering & Construction'."""
    pat = re.compile(r"( \| )FHI(?: Ingeniería| Engineering)?(?=</title>|\")")
    brand = BRAND_FULL[lang]
    s = re.sub(r"(<title>[^<]*?)" + pat.pattern + r"(</title>)", lambda m: m.group(1) + m.group(2) + brand + m.group(3), s)
    for attr in (r'<meta property="og:title" content="', r'<meta name="twitter:title" content="'):
        s = re.sub(r"(" + re.escape(attr) + r'[^"]*?)' + pat.pattern, lambda m: m.group(1) + m.group(2) + brand, s)
    return s


def optimize_images(s: str) -> str:
    """lazy/async decoding for below-the-fold images + 800w srcset for large content images."""
    i = s.find("<main")
    if i < 0:
        return s
    head, rest = s[:i], s[i:]

    def fix(m):
        tag = m.group(0)
        if "fetchpriority" in tag or "page-loader" in tag:
            return tag
        src = re.search(r'src="(/assets/img/([^"/]+)\.webp)"', tag)
        w = re.search(r'width="(\d+)"', tag)
        if src and w and "srcset=" not in tag and 500 <= int(w.group(1)) <= 1600 and not src.group(2).endswith("-800"):
            orig = ROOT / "assets" / "img" / f"{src.group(2)}.webp"
            if orig.exists():
                from PIL import Image

                im = Image.open(orig)
                if im.width >= 1200:
                    small = ROOT / "assets" / "img" / f"{src.group(2)}-800.webp"
                    if not small.exists():
                        im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS).save(small, "WEBP", quality=80)
                    sizes = "(min-width: 1024px) 420px, 100vw" if int(w.group(1)) <= 800 else "(min-width: 1024px) 560px, 100vw"
                    tag = tag.replace(
                        src.group(0),
                        f'{src.group(0)} srcset="/assets/img/{src.group(2)}-800.webp 800w, {src.group(1)} {im.width}w" sizes="{sizes}"',
                        1,
                    )
        if "loading=" not in tag:
            tag = re.sub(r"\s*/?>$", ' loading="lazy">', tag)
        if "decoding=" not in tag:
            tag = re.sub(r"\s*/?>$", ' decoding="async">', tag)
        return tag

    return head + re.sub(r"<img\b[^>]*>", fix, rest)


def process(path: Path, lang: str, meta: bool = True):
    s = path.read_text(encoding="utf8")
    o = s
    s = clean_urls(s)
    s = footer_services(s, lang)
    s = footer_blurb(s, lang)
    s = strip_phone(s)
    s = s.replace("hero-layered-fg.png", "hero-layered-fg.webp")
    s = re.sub(r"(/assets/(?:css|js)/[a-z.]+)\?v=\d+", rf"\1?v={VERSION}", s)
    if meta:
        s = head_meta(s, lang)
        s = normalize_titles(s, lang)
    s = optimize_images(s)
    s = unify_labels(s)
    s = drop_download_modal(s)
    s = ensure_noscript(s)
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
            changed += process(Path(f), lang, meta=False)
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
