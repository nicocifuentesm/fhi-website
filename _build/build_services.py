#!/usr/bin/env python3
"""Builds the Services section: hub + one independent landing page per service (ES + EN),
patches the home page / contact selects, regenerates sitemap.xml and the 404 page.

    python3 _build/seo_sitewide.py      # once (clean URLs, meta, footer)
    python3 _build/build_services.py    # idempotent; edit _build/services_content.py first

URL structure (served by Vercel cleanUrls + trailingSlash):
    /es/servicios/                         /en/services/
    /es/servicios/<slug>/                  /en/services/<slug>/
"""
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from services_content import HOME, HUB, ORDER, SERVICES, UI  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.fhi.cl"
BRAND = {"es": "FHI Ingeniería y Construcción", "en": "FHI Engineering & Construction"}
TODAY = date.today().isoformat()
VERSION = "20261202"
OG_DEFAULT = f"{SITE}/assets/img/og-fhi.jpg"
ARROW = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4" stroke="currentColor" stroke-width="1.5"/></svg>'

esc = html.escape


def esc_t(s):  # text (keeps quotes)
    return html.escape(s, quote=False)


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def svc(key, lang):
    return SERVICES[key][lang]


def url(lang, key=None):
    base = UI[lang]["hub_path"]
    return base if key is None else f"{base}{svc(key, lang)['slug']}/"


def abs_url(path):
    return SITE + path


# --------------------------------------------------------------------------- shell
def read_shell(lang):
    """Header/footer shell taken from the existing services page (already cleaned by seo_sitewide)."""
    cands = {
        "es": [ROOT / "es/servicios/index.html", ROOT / "es/servicios.html"],
        "en": [ROOT / "en/services/index.html", ROOT / "en/services.html"],
    }[lang]
    f = next(p for p in cands if p.exists())
    s = f.read_text(encoding="utf8")
    pre = s[s.index("<body>"): s.index('<main id="main">')]
    post = s[s.index("</main>") + len("</main>"):]
    hero = re.search(r'(<section class="hero hero--page hero--layered".*?</section>)', s, re.S).group(1)
    # keep the template clean: CTA buttons are added per page, never inherited
    hero = re.sub(r'(<div class="btn-group mt-32">.*?</div>)', "", hero, flags=re.S)
    cta = re.search(r'(<section class="cta-banner cta-banner--layered">.*?</section>)', s, re.S).group(1)
    return pre, post, hero, cta


def set_lang_links(pre, es_path, en_path):
    pre = re.sub(r'(<a href=")[^"]*("(?: class="is-active")?>ES</a>)', rf"\g<1>{es_path}\g<2>", pre)
    pre = re.sub(r'(<a href=")[^"]*("(?: class="is-active")?>EN</a>)', rf"\g<1>{en_path}\g<2>", pre)
    return pre


# --------------------------------------------------------------------------- head
def head(lang, path, alt_es, alt_en, title, desc, og_image, jsonld, robots="index, follow, max-image-preview:large"):
    canon = abs_url(path)
    full_title = title
    ld = json.dumps(jsonld, ensure_ascii=False, separators=(",", ":"))
    return f"""<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc_t(full_title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="robots" content="{robots}">
  <link rel="canonical" href="{canon}">
  <link rel="alternate" hreflang="es" href="{abs_url(alt_es)}">
  <link rel="alternate" hreflang="en" href="{abs_url(alt_en)}">
  <link rel="alternate" hreflang="x-default" href="{abs_url(alt_es)}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{BRAND['es']}">
  <meta property="og:locale" content="{UI[lang]['locale']}">
  <meta property="og:title" content="{esc(full_title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{canon}">
  <meta property="og:image" content="{og_image}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(full_title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  <meta name="twitter:image" content="{og_image}">
  <link rel="icon" href="/assets/logo/favicon.ico" sizes="any">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Montserrat:wght@600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/css/style.css?v={VERSION}">
  <script type="application/ld+json">{ld}</script>
</head>"""


def org_node(lang):
    return {
        "@type": "Organization",
        "@id": f"{SITE}/#org",
        "name": BRAND["es"],
        "url": SITE,
        "logo": f"{SITE}/assets/logo/fhi-logo.svg",
        "email": "contacto@fhi.cl",
        "areaServed": {"@type": "Country", "name": "Chile"},
    }


def breadcrumb_ld(lang, items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": abs_url(p)} for i, (n, p) in enumerate(items)
        ],
    }


def faq_ld(faq):
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in faq
        ],
    }


# --------------------------------------------------------------------------- fragments
def hero_html(hero_tpl, overline, h1):
    h = re.sub(r'(<span class="overline">).*?(</span>)', rf"\g<1>{esc_t(overline)}\g<2>", hero_tpl, count=1, flags=re.S)
    h = re.sub(r"(<h1>).*?(</h1>)", lambda m: f"{m.group(1)}{esc_t(h1)}{m.group(2)}", h, count=1, flags=re.S)
    return h


def breadcrumb_html(lang, trail):
    ui = UI[lang]
    lis = []
    for i, (name, path) in enumerate(trail):
        if i == len(trail) - 1:
            lis.append(f'<li><span aria-current="page">{esc_t(name)}</span></li>')
        else:
            lis.append(f'<li><a href="{path}">{esc_t(name)}</a></li>')
    return f"""    <nav class="breadcrumb" aria-label="{ui['breadcrumb_label']}"><div class="container"><ol>{''.join(lis)}</ol></div></nav>"""


def cards_html(lang, keys, link=True, numbered=True, cta_card=False):
    ui = UI[lang]
    out = []
    for i, k in enumerate(keys):
        s = svc(k, lang)
        delay = f" reveal-delay-{i % 4}" if i % 4 else ""
        out.append(
            f"""          <a class="service-card reveal{delay}" href="{url(lang, k)}">
            <div class="service-card__num">{i + 1:02d}</div>
            <h3>{esc_t(s['nav'])}</h3>
            <p>{esc_t(s['card'])}</p>
            <span class="service-card__link">{ui['see']} {ARROW}</span>
          </a>"""
        )
    if cta_card:
        out.append(
            f"""          <a class="service-card service-card--cta reveal" href="{ui['contact_path']}">
            <div class="service-card__num">+</div>
            <h3>{esc_t(ui['cta_card_title'])}</h3>
            <p>{esc_t(ui['cta_card_text'])}</p>
            <span class="service-card__link">{esc_t(ui['cta_card_link'])} {ARROW}</span>
          </a>"""
        )
    return "\n".join(out)


def includes_html(items):
    out = []
    for i, (t, d) in enumerate(items):
        delay = f" reveal-delay-{i % 4}" if i % 4 else ""
        out.append(
            f"""          <div class="service-card service-card--static reveal{delay}">
            <div class="service-card__num">{i + 1:02d}</div>
            <h3>{esc_t(t)}</h3>
            <p>{esc_t(d)}</p>
          </div>"""
        )
    return "\n".join(out)


def block_html(b, idx, tight=False):
    meta = "".join(f"<li><strong>{esc_t(l)}</strong><span>{esc_t(v)}</span></li>" for l, v in b["meta"])
    paras = "\n            ".join(f"<p>{p}</p>" for p in b["paras"])
    deliver = ""
    if b.get("ditems"):
        lis = "".join(f"<li>{esc_t(i)}</li>" for i in b["ditems"])
        deliver = f'\n            <div class="deliverables"><h4>{esc_t(b["dtitle"])}</h4><ul>{lis}</ul></div>'
    return f"""    <section class="service-detail" id="{b['id']}">
      <div class="container">
        <div class="service-detail__grid">
          <div class="service-detail__meta reveal">
            <div class="service-detail__num">{idx:02d}</div>
            <h2>{esc_t(b['h2'])}</h2>
            <ul class="method-list">{meta}</ul>
          </div>
          <div class="service-detail__body reveal reveal-delay-1">
            {paras}{deliver}
          </div>
        </div>
      </div>
    </section>"""


def process_html(lang, steps, overline=None, h2=None):
    ui = UI[lang]
    items = []
    for i, (t, d) in enumerate(steps):
        delay = " reveal-delay-1" if i % 2 else ""
        items.append(
            f"""          <div class="why-item reveal{delay}">
            <div class="why-item__num">{i + 1:02d}</div>
            <h3>{esc_t(t)}</h3>
            <p>{esc_t(d)}</p>
          </div>"""
        )
    return f"""    <section class="section section--dark topo-pattern">
      <div class="container">
        <div class="section-header reveal">
          <span class="overline">{esc_t(overline or ui['process_overline'])}</span>
          <h2>{esc_t(h2 or ui['process_h2'])}</h2>
        </div>
        <div class="why-grid">
{chr(10).join(items)}
        </div>
      </div>
    </section>"""


def faq_html(lang, faq, gray=True):
    ui = UI[lang]
    items = "\n".join(
        f"          <details><summary>{esc_t(q)}</summary><p>{a}</p></details>" for q, a in faq
    )
    cls = "section section--gray" if gray else "section"
    return f"""    <section class="{cls}" id="faq">
      <div class="container">
        <div class="section-header reveal">
          <span class="overline">{esc_t(ui['faq_overline'])}</span>
          <h2>{esc_t(ui['faq_h2'])}</h2>
        </div>
        <div class="faq reveal">
{items}
        </div>
      </div>
    </section>"""


def cta_html(cta_tpl, lang, h2=None):
    ui = UI[lang]
    c = re.sub(r"(<h2>).*?(</h2>)", lambda m: f"{m.group(1)}{esc_t(h2 or ui['cta_h2'])}{m.group(2)}", cta_tpl, count=1, flags=re.S)
    c = re.sub(r'(<a class="btn btn--primary" href=")[^"]*(">).*?(</a>)', rf"\g<1>{ui['contact_path']}\g<2>{esc_t(ui['cta_btn'])}\g<3>", c, count=1, flags=re.S)
    return "    " + c.strip()


def page(lang, head_html, pre, main, post):
    return f'<!DOCTYPE html>\n<html lang="{lang}">\n{head_html}\n{pre}<main id="main">\n{main}\n  </main>{post}'


# --------------------------------------------------------------------------- pages
def build_service(lang, key):
    ui = UI[lang]
    s = svc(key, lang)
    other = "en" if lang == "es" else "es"
    pre, post, hero_tpl, cta_tpl = read_shell(lang)
    es_path = url("es", key)
    en_path = url("en", key)
    pre = set_lang_links(pre, es_path, en_path)
    path = es_path if lang == "es" else en_path
    trail = [(ui["home"], ui["home_path"]), (ui["services"], ui["hub_path"]), (s["nav"], path)]
    og = f"{SITE}/assets/img/{SERVICES[key]['image']}"
    graph = [
        org_node(lang),
        {
            "@type": "Service",
            "@id": abs_url(path) + "#service",
            "name": s["h1"],
            "serviceType": s["service_type"],
            "description": s["desc"],
            "url": abs_url(path),
            "inLanguage": lang,
            "provider": {"@id": f"{SITE}/#org"},
            "areaServed": {"@type": "Country", "name": "Chile"},
            "hasOfferCatalog": {
                "@type": "OfferCatalog",
                "name": s["nav"],
                "itemListElement": [
                    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": t, "description": d}}
                    for t, d in s["includes"]
                ],
            },
        },
        breadcrumb_ld(lang, trail),
        faq_ld(s["faq"]),
    ]
    jsonld = {"@context": "https://schema.org", "@graph": graph}
    h = head(lang, path, es_path, en_path, s["title"], s["desc"], og, jsonld)

    grid_cls = "services-grid services-grid--3" if len(s["includes"]) in (3, 6) else "services-grid"
    related = [k for k in ORDER if k != key]
    blocks = "\n\n".join(block_html(b, i + 1) for i, b in enumerate(s["blocks"]))
    intro_paras = "\n            ".join(f'<p class="text-muted">{esc_t(p)}</p>' for p in s["intro"])
    main = f"""{hero_html(hero_tpl, ui['services'], s['h1'])}
{breadcrumb_html(lang, trail)}

    <section class="section">
      <div class="container">
        <div class="split split--narrow-text">
          <div class="split__body reveal">
            <span class="overline">{esc_t(ui['what'])}</span>
            <h2>{esc_t(s['intro_h2'])}</h2>
            <p class="lead mt-24" style="max-width:none;color:var(--negro)">{esc_t(s['lead'])}</p>
            {intro_paras}
            <a class="btn btn--primary mt-32" href="{ui['contact_path']}">{esc_t(ui['cta_btn'])}</a>
          </div>
          <div class="split__media reveal reveal-delay-2">
            <img src="/assets/img/{SERVICES[key]['image']}" alt="{esc(s['image_alt'])}" width="1600" height="900" loading="eager" fetchpriority="high">
          </div>
        </div>
      </div>
    </section>

    <section class="section section--gray" id="alcance">
      <div class="container">
        <div class="section-header reveal">
          <span class="overline">{esc_t(ui['scope'])}</span>
          <h2>{esc_t(s['includes_h2'])}</h2>
        </div>
        <div class="{grid_cls}">
{includes_html(s['includes'])}
        </div>
      </div>
    </section>

{blocks}

{process_html(lang, s['process'])}

    <section class="section">
      <div class="container">
        <div class="section-header reveal">
          <span class="overline">{esc_t(ui['related_overline'])}</span>
          <h2>{esc_t(ui['related_h2'])}</h2>
        </div>
        <div class="services-grid">
{cards_html(lang, related)}
        </div>
      </div>
    </section>

{faq_html(lang, s['faq'])}

{cta_html(cta_tpl, lang)}"""
    return page(lang, h, pre, main, post), path


def build_hub(lang):
    ui = UI[lang]
    hb = HUB[lang]
    pre, post, hero_tpl, cta_tpl = read_shell(lang)
    es_path, en_path = UI["es"]["hub_path"], UI["en"]["hub_path"]
    pre = set_lang_links(pre, es_path, en_path)
    path = ui["hub_path"]
    trail = [(ui["home"], ui["home_path"]), (ui["services"], path)]
    graph = [
        org_node(lang),
        {
            "@type": "CollectionPage",
            "@id": abs_url(path) + "#page",
            "name": hb["h1"],
            "description": hb["desc"],
            "url": abs_url(path),
            "inLanguage": lang,
            "isPartOf": {"@id": f"{SITE}/#org"},
            "mainEntity": {
                "@type": "ItemList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": i + 1,
                        "url": abs_url(url(lang, k)),
                        "name": svc(k, lang)["nav"],
                    }
                    for i, k in enumerate(ORDER)
                ],
            },
        },
        breadcrumb_ld(lang, trail),
        faq_ld(hb["faq"]),
    ]
    jsonld = {"@context": "https://schema.org", "@graph": graph}
    h = head(lang, path, es_path, en_path, hb["title"], hb["desc"], OG_DEFAULT, jsonld)

    meta = ""
    for label, items in hb["stage_meta"]:
        links = " · ".join(f'<a href="{url(lang, k)}">{esc_t(svc(k, lang)["nav"])}</a>' for k, _ in items)
        meta += f"<li><strong>{esc_t(label)}</strong><span>{links}</span></li>"
    paras = "\n            ".join(f"<p>{esc_t(p)}</p>" for p in hb["stage_paras"])
    lis = "".join(f"<li>{esc_t(i)}</li>" for i in hb["stage_ditems"])
    why = process_html(lang, hb["why"], hb["why_overline"], hb["why_h2"])

    hero = hero_html(hero_tpl, ui['services'], hb['h1'])
    hero = hero.replace("</h1>", f'</h1><div class="btn-group mt-32"><a class="btn btn--primary" href="{ui["contact_path"]}">{esc_t(ui["cta_btn"])}</a></div>', 1)
    hub_stats = "\n        ".join(
        f'<div class="stat"><div class="stat__number" data-count="{n}" data-prefix="{pre}">{pre}{n}</div><div class="stat__label">{esc_t(label)}</div></div>'
        for n, pre, label in hb["stats"]
    )
    route = "".join(
        f'<li><strong>{esc_t(label)}</strong><span>{links}</span></li>'
        for (label, items) in hb["stage_meta"]
        for links in [" · ".join(f'<a href="{url(lang, k)}">{esc_t(svc(k, lang)["nav"])}</a>' for k, _ in items)]
    )
    main = f"""{hero}
{breadcrumb_html(lang, trail)}

    <section class="section"><div class="container">
      <p class="lead reveal" style="max-width:860px">{esc_t(hb['lead'])}</p>
      <ol class="route reveal" aria-label="{esc_t(hb['stage_h2'])}">{route}</ol>
      <div class="stats stats--3 reveal">
        {hub_stats}
      </div>
    </div></section>

    <section class="section section--gray" id="servicios" style="padding-top:0">
      <div class="container">
        <div class="section-header reveal" style="padding-top:64px">
          <span class="overline">{esc_t(hb['grid_overline'])}</span>
          <h2>{esc_t(hb['grid_h2'])}</h2>
        </div>
        <div class="services-grid services-grid--3">
{cards_html(lang, ORDER, cta_card=True)}
        </div>
      </div>
    </section>

    <section class="service-detail" id="etapas">
      <div class="container">
        <div class="service-detail__grid">
          <div class="service-detail__meta reveal">
            <h2>{esc_t(hb['stage_h2'])}</h2>
            <ul class="method-list">{meta}</ul>
          </div>
          <div class="service-detail__body reveal reveal-delay-1">
            {paras}
            <div class="deliverables"><h4>{esc_t(hb['stage_dtitle'])}</h4><ul>{lis}</ul></div>
          </div>
        </div>
      </div>
    </section>

{why}

{faq_html(lang, hb['faq'])}

{cta_html(cta_tpl, lang)}"""
    return page(lang, h, pre, main, post), path


# --------------------------------------------------------------------------- patches
def write(path_rel, content):
    f = ROOT / path_rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content, encoding="utf8")


def path_to_file(path):
    return path.strip("/") + "/index.html"


def patch_home(lang):
    f = ROOT / ("es/index.html" if lang == "es" else "en/index.html")
    s = f.read_text(encoding="utf8")
    ui, hm = UI[lang], HOME[lang]

    # services grid -> 5 cards + CTA card
    new_grid = f'<div class="services-grid services-grid--3">\n{cards_html(lang, ORDER, cta_card=True)}\n        </div>'
    s = re.sub(r'<div class="services-grid[^"]*">.*?</a>\s*</div>(?=\s*</div>\s*</section>)', new_grid, s, count=1, flags=re.S)

    # section lead right after the "Servicios/Services" overline
    s = re.sub(
        r'(<span class="overline">(?:Servicios|Services)</span>\s*<h2>[^<]*</h2>\s*<p class="lead">).*?(</p>)',
        lambda m: m.group(1) + esc_t(hm["lead"]) + m.group(2),
        s,
        count=1,
        flags=re.S,
    )
    # CTA banner heading
    s = re.sub(
        r'(<section class="cta-banner.*?<h2>).*?(</h2>)',
        lambda m: m.group(1) + esc_t(hm["cta_h2"]) + m.group(2),
        s,
        count=1,
        flags=re.S,
    )
    # JSON-LD
    ld = {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "@id": f"{SITE}/#org",
        "name": BRAND["es"],
        "description": hm["jsonld_desc"],
        "url": SITE,
        "logo": f"{SITE}/assets/logo/fhi-logo.svg",
        "image": OG_DEFAULT,
        "email": "contacto@fhi.cl",
        "address": {"@type": "PostalAddress", "addressLocality": "Santiago", "addressCountry": "CL"},
        "areaServed": {"@type": "Country", "name": "Chile"},
        "knowsAbout": hm["knows"],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": ui["services"],
            "itemListElement": [
                {
                    "@type": "Offer",
                    "itemOffered": {
                        "@type": "Service",
                        "name": svc(k, lang)["nav"],
                        "url": abs_url(url(lang, k)),
                        "description": svc(k, lang)["card"],
                    },
                }
                for k in ORDER
            ],
        },
    }
    ld_s = json.dumps(ld, ensure_ascii=False, separators=(",", ":"))
    s = re.sub(r'(<script type="application/ld\+json">\s*).*?(\s*</script>)', lambda m: m.group(1) + ld_s + m.group(2), s, count=1, flags=re.S)
    s = patch_select(s, lang)
    f.write_text(s, encoding="utf8")


def patch_select(s, lang):
    ui = UI[lang]
    opts = "".join(f"\n                    <option>{esc_t(svc(k, lang)['nav'])}</option>" for k in ORDER)
    opts += f"\n                    <option>{esc_t(HOME[lang]['form_other'])}</option>\n                  "

    def repl(m):
        return m.group(1) + opts + m.group(2)

    return re.sub(r'(<select[^>]*name="service"[^>]*>\s*<option value="">[^<]*</option>).*?(</select>)', repl, s, count=1, flags=re.S)


def patch_contact(lang):
    f = ROOT / ("es/contacto.html" if lang == "es" else "en/contact.html")
    s = f.read_text(encoding="utf8")
    s = patch_select(s, lang)
    f.write_text(s, encoding="utf8")


def build_sitemap():
    static = [
        ("/es/", "/en/", "weekly", "1.0"),
        ("/es/servicios/", "/en/services/", "monthly", "0.9"),
    ]
    for k in ORDER:
        static.append((url("es", k), url("en", k), "monthly", "0.9"))
    static += [
        ("/es/nosotros/", "/en/about/", "monthly", "0.8"),
        ("/es/proyectos/", "/en/projects/", "monthly", "0.8"),
        ("/es/contacto/", "/en/contact/", "monthly", "0.8"),
        ("/es/publicaciones/", "/en/insights/", "weekly", "0.7"),
        ("/es/empleo/", "/en/careers/", "monthly", "0.7"),
        ("/es/sostenibilidad/", "/en/sustainability/", "monthly", "0.7"),
        ("/es/portal/", "/en/portal/", "monthly", "0.4"),
        ("/es/privacidad/", "/en/privacy/", "yearly", "0.3"),
        ("/es/cookies/", "/en/cookies/", "yearly", "0.3"),
        ("/es/accesibilidad/", "/en/accessibility/", "yearly", "0.3"),
    ]
    from build_content import sitemap_entries  # lazy import (build_content imports this module)

    static += sitemap_entries()
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"', '        xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for es_p, en_p, freq, prio in static:
        for p in (es_p, en_p):
            out.append(f"""  <url>
    <loc>{SITE}{p}</loc>
    <xhtml:link rel="alternate" hreflang="es" href="{SITE}{es_p}"/>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE}{en_p}"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{es_p}"/>
    <lastmod>{TODAY}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{prio}</priority>
  </url>""")
    out.append("</urlset>\n")
    write("sitemap.xml", "\n".join(out))


def build_404():
    pre, post, hero_tpl, cta_tpl = read_shell("es")
    pre = set_lang_links(pre, "/es/", "/en/")
    jsonld = {"@context": "https://schema.org", "@type": "WebPage", "name": "404"}
    h = head("es", "/404.html", "/es/", "/en/", "Página no encontrada | FHI", "La página que busca no existe o fue movida.", OG_DEFAULT, jsonld, robots="noindex, follow")
    h = h.replace('<link rel="canonical" href="https://www.fhi.cl/404.html">\n', "")
    main = f"""    <section class="section"><div class="container" style="padding-top:120px;max-width:760px">
      <span class="overline">404</span>
      <h1>Página no encontrada / Page not found</h1>
      <p class="lead mt-24">La página que busca no existe o fue movida. / The page you are looking for does not exist or has moved.</p>
      <div class="btn-group mt-32">
        <a class="btn btn--primary" href="/es/">Ir al inicio</a>
        <a class="btn btn--outline-dark" href="/es/servicios/">Ver servicios</a>
        <a class="btn btn--outline-dark" href="/en/">Go to English site</a>
      </div>
    </div></section>"""
    write("404.html", page("es", h, pre, main, post))


def main():
    pages = {}
    for lang in ("es", "en"):
        pages[("hub", lang)] = build_hub(lang)
        for k in ORDER:
            pages[(k, lang)] = build_service(lang, k)
    for (key, lang), (content, path) in pages.items():
        write(path_to_file(path), content)
    # remove legacy single-page services files
    for legacy in ("es/servicios.html", "en/services.html"):
        p = ROOT / legacy
        if p.exists():
            p.unlink()
    for lang in ("es", "en"):
        patch_home(lang)
        patch_contact(lang)
    build_sitemap()
    build_404()
    print("built", len(pages), "pages")


if __name__ == "__main__":
    main()
