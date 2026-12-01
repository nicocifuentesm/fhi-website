#!/usr/bin/env python3
"""Rewrites Home + About (ES/EN) so they match the capabilities deck.

    python3 _build/build_home.py     # idempotent; run after seo_sitewide.py / build_services.py
"""
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_services as bs  # noqa: E402
from services_content import HOME, HUB, ORDER, UI  # noqa: E402

ROOT = bs.ROOT
esc_t, esc = bs.esc_t, bs.esc
SEP = '<span class="trust-bar__sep" aria-hidden="true"></span>'

C = {
    "es": {
        "title": "FHI Ingeniería y Construcción | Minería en Chile",
        "desc": "Ingeniería de la construcción, campañas geotécnicas e hidrogeológicas, talleres de valor, ITO y CQA para minería en Chile. Un solo responsable de punta a punta.",
        "h1": "Soluciones que construyen el futuro de la minería",
        "lead": "Ingeniería y construcción para proyectos mineros en Chile: constructibilidad, campañas geotécnicas e hidrogeológicas, talleres de valor, ITO y CQA, con un único frente de responsabilidad.",
        "trust_label": "Experiencia en obras mineras:",
        "trust": ["Tranques de relaves", "Pilas de lixiviación", "Botaderos", "Obras asociadas"],
        "about_over": "Quiénes somos",
        "about_h2": "Soluciones de alto estándar, con cercanía local",
        "about": [
            "Somos una firma de ingeniería y construcción para la minería, recién constituida, con un equipo que acumula más de 15 años ejecutando, supervisando y administrando campañas de terreno y obras en la gran minería privada de Chile.",
            "Trabajamos con un único frente de responsabilidad: dirigimos el alcance, administramos a los contratistas y entregamos los datos que sustentan cada decisión de ingeniería.",
        ],
        "about_btn": "Conoce a FHI",
        "about_img_alt": "Profesional de FHI con casco y chaleco en una faena minera",
        "stats": [("15", "+", "Años de experiencia del equipo en proyectos de la gran minería privada de Chile"),
                  ("5", "", "Líneas de servicio integradas, de la ingeniería a la construcción"),
                  ("1", "", "Único frente técnico y de responsabilidad para el cliente")],
        "svc_h2": "Soluciones técnicas para cada etapa del proyecto minero",
        "proj_over": "Experiencia",
        "proj_h2": "Experiencia en los entornos más exigentes",
        "proj_lead": "Trabajos en los que ha participado nuestro equipo en la gran minería de Chile. Por confidencialidad, no identificamos a los clientes.",
        "proj_btn": "Ver todos los proyectos",
        "projects": [
            ("Campañas", "Campañas geotécnicas e hidrogeológicas para ingeniería de depósitos", "campana-spt.webp", "Supervisión de ensayo geotécnico en una campaña de terreno"),
            ("Campañas", "Caracterización geotécnica de relaves", "proyecto-geotecnia-1.webp", "Talud rocoso con instrumentación geotécnica"),
            ("CQA", "CQA de depósito de relaves espesados", "proyecto-relave-1.webp", "Depósito de relaves en construcción, vista aérea"),
            ("CQA", "CQA de obras tempranas de muro principal y secundario", "servicio-ito-cqa.webp", "Inspectores revisando planos sobre una geomembrana en un muro de tranque"),
            ("QA de obra", "QA de construcción de drenes", "constructibilidad.webp", "Profesionales revisando planos en obra"),
            ("Ingeniería", "Ingeniería de prefactibilidad para el cierre de una fundición", "proyecto-cierre-1.webp", "Instalación minera en etapa de cierre"),
        ],
        "contact_office": "Santiago, Chile · Atención en todo el país",
        "about_proof_alt": "Equipo de FHI en terreno",
    },
    "en": {
        "title": "FHI Engineering & Construction | Mining in Chile",
        "desc": "Construction engineering, geotechnical and hydrogeological campaigns, value workshops, ITO and CQA for mining in Chile. One point of responsibility, end to end.",
        "h1": "Solutions that build the future of mining",
        "lead": "Engineering and construction for mining projects in Chile: constructability, geotechnical and hydrogeological campaigns, value workshops, ITO and CQA, with a single point of responsibility.",
        "trust_label": "Experience on mining works:",
        "trust": ["Tailings dams", "Leach pads", "Waste dumps", "Associated works"],
        "about_over": "Who we are",
        "about_h2": "High-standard solutions, with local proximity",
        "about": [
            "We are an engineering and construction firm for mining, recently incorporated, with a team that has more than 15 years of experience executing, supervising and administering field campaigns and works on large-scale private mining in Chile.",
            "We work with one point of responsibility: we direct the scope, manage the contractors and deliver the data behind every engineering decision.",
        ],
        "about_btn": "About FHI",
        "about_img_alt": "FHI professional wearing a hard hat and vest at a mine site",
        "stats": [("15", "+", "Years of team experience on large-scale private mining projects in Chile"),
                  ("5", "", "Integrated service lines, from engineering to construction"),
                  ("1", "", "Single technical front and point of responsibility for the client")],
        "svc_h2": "Technical solutions for every stage of the mining project",
        "proj_over": "Experience",
        "proj_h2": "Experience in the most demanding environments",
        "proj_lead": "Work our team has taken part in at large-scale mining in Chile. For confidentiality reasons we do not identify clients.",
        "proj_btn": "View all projects",
        "projects": [
            ("Campaigns", "Geotechnical and hydrogeological campaigns for deposit engineering", "campana-spt.webp", "Supervision of a geotechnical test in a field campaign"),
            ("Campaigns", "Geotechnical characterization of tailings", "proyecto-geotecnia-1.webp", "Rock slope with geotechnical instrumentation"),
            ("CQA", "CQA of a thickened tailings deposit", "proyecto-relave-1.webp", "Tailings deposit under construction, aerial view"),
            ("CQA", "CQA of early works on main and secondary embankments", "servicio-ito-cqa.webp", "Inspectors reviewing drawings over a geomembrane on a tailings embankment"),
            ("Site QA", "Construction QA of drains", "constructibilidad.webp", "Professionals reviewing drawings on site"),
            ("Engineering", "Pre-feasibility engineering for a smelter closure", "proyecto-cierre-1.webp", "Mining facility at closure stage"),
        ],
        "contact_office": "Santiago, Chile · Serving the whole country",
        "about_proof_alt": "FHI team in the field",
    },
}

ABOUT = {
    "es": {
        "desc": "Firma de ingeniería y construcción para la minería en Chile: más de 15 años de experiencia en campañas de terreno, ingeniería de la construcción, ITO y CQA.",
        "h1": "Ingenieros que han trabajado en la gran minería chilena",
        "lead": "Somos una firma de ingeniería y construcción para la minería, recién constituida, con un equipo que acumula más de 15 años ejecutando, supervisando y administrando campañas de terreno y obras en la gran minería privada de Chile.",
        "body": "Nuestra experiencia viene de la consultoría de ingeniería y de la ejecución en terreno: constructibilidad, talleres de valor, campañas geotécnicas e hidrogeológicas, e inspección y aseguramiento de calidad en obras como tranques de relaves, pilas de lixiviación y botaderos. Hoy la aplicamos con un único frente de responsabilidad: FHI dirige el alcance, administra a los contratistas y entrega los datos que sustentan cada decisión de ingeniería.",
        "mission": ("Misión", "Entregar ingeniería y construcción de alto estándar que proteja a las personas, el medio ambiente y los activos de nuestros clientes."),
        "vision": ("Visión", "Ser el socio técnico de referencia de la minería chilena, con un único frente de responsabilidad desde la ingeniería hasta la construcción."),
        "values_over": "Valores",
        "values_h2": "Principios que orientan cada decisión técnica",
        "values": [
            ("Seguridad", "La seguridad de las personas es nuestra primera prioridad, con compromiso HSEC y liderazgo visible en terreno."),
            ("Rigor técnico", "Cada informe, programa y estimación se sustenta en datos verificables y metodologías reconocidas."),
            ("Responsabilidad integral", "Asumimos el alcance de punta a punta: un solo responsable ante el cliente."),
            ("Cercanía", "Presencia en terreno en distintas regiones y apoyo ágil para la pequeña, mediana y gran minería."),
        ],
        "cap_over": "Capacidades",
        "cap_h2": "Experiencia comprobada en terreno y en ingeniería",
        "cap_items": [
            "Gerente de proyecto con más de 15 años en campañas geotécnicas e hidrogeológicas",
            "Coordinación de terreno con 5 profesionales y técnicos, todos con más de 15 años de experiencia",
            "Supervisión de terreno con más de 10 técnicos con experiencia demostrable en campañas",
            "Ingeniería de la construcción: constructibilidad, programa maestro, planes de ejecución y CAPEX/OPEX",
            "ITO y aseguramiento de calidad (CQA) en tranques de relaves, pilas de lixiviación y botaderos",
        ],
        "cap_dtitle": "Capacidades del equipo",
        "cta": "¿Hablamos de su próximo proyecto?",
        "img_alt": "Equipo de FHI en una faena minera a rajo abierto",
    },
    "en": {
        "desc": "Engineering and construction firm for mining in Chile: more than 15 years of experience in field campaigns, construction engineering, ITO and CQA.",
        "h1": "Engineers who have worked in large-scale Chilean mining",
        "lead": "We are an engineering and construction firm for mining, recently incorporated, with a team that has more than 15 years of experience executing, supervising and administering field campaigns and works on large-scale private mining in Chile.",
        "body": "Our experience comes from engineering consultancy and field execution: constructability, value workshops, geotechnical and hydrogeological campaigns, and inspection and quality assurance on works such as tailings dams, leach pads and waste dumps. We apply it today with one point of responsibility: FHI directs the scope, manages the contractors and delivers the data behind every engineering decision.",
        "mission": ("Mission", "To deliver high-standard engineering and construction that protects people, the environment and our clients' assets."),
        "vision": ("Vision", "To be the technical partner of reference for Chilean mining, with one point of responsibility from engineering through construction."),
        "values_over": "Values",
        "values_h2": "Principles behind every technical decision",
        "values": [
            ("Safety", "People's safety is our first priority, with HSEC commitment and visible leadership in the field."),
            ("Technical rigor", "Every report, schedule and estimate is backed by verifiable data and recognized methods."),
            ("Full responsibility", "We take on the scope end to end: a single party accountable to the client."),
            ("Proximity", "Field presence across several regions and agile support for small, medium and large-scale mining."),
        ],
        "cap_over": "Capabilities",
        "cap_h2": "Proven experience in the field and in engineering",
        "cap_items": [
            "Project manager with more than 15 years in geotechnical and hydrogeological campaigns",
            "Field coordination team of 5 professionals and technicians, all with more than 15 years of experience",
            "Field supervision team of more than 10 technicians with proven campaign experience",
            "Construction engineering: constructability, master schedule, execution plans and CAPEX/OPEX",
            "ITO and quality assurance (CQA) on tailings dams, leach pads and waste dumps",
        ],
        "cap_dtitle": "Team capabilities",
        "cta": "Shall we talk about your next project?",
        "img_alt": "FHI team at an open-pit mine site",
    },
}


def set_meta(s, title, desc):
    s = re.sub(r"(<title>).*?(</title>)", lambda m: m.group(1) + esc_t(title) + m.group(2), s, count=1, flags=re.S)
    for pat in (r'(<meta name="description" content=")[^"]*(")', r'(<meta property="og:description" content=")[^"]*(")', r'(<meta name="twitter:description" content=")[^"]*(")'):
        s = re.sub(pat, lambda m: m.group(1) + esc(desc) + m.group(2), s, count=1)
    for pat in (r'(<meta property="og:title" content=")[^"]*(")', r'(<meta name="twitter:title" content=")[^"]*(")'):
        s = re.sub(pat, lambda m: m.group(1) + esc(title) + m.group(2), s, count=1)
    return s


def split_page(s):
    pre = s[: s.index('<main id="main">')]
    post = s[s.index("</main>") + len("</main>"):]
    main = s[s.index('<main id="main">') + len('<main id="main">'): s.index("</main>")]
    return pre, main, post


def stats_html(stats):
    items = []
    for n, pre, label in stats:
        items.append(
            f"""          <div class="stat">
            <div class="stat__number" data-count="{n}" data-prefix="{pre}">{pre}{n}</div>
            <div class="stat__label">{esc_t(label)}</div>
          </div>"""
        )
    return f'<div class="stats stats--3 reveal">\n{chr(10).join(items)}\n        </div>'


def build_home(lang):
    ui, c = UI[lang], C[lang]
    f = ROOT / ("es/index.html" if lang == "es" else "en/index.html")
    s = f.read_text(encoding="utf8")
    s = set_meta(s, c["title"], c["desc"])
    pre, main, post = split_page(s)

    hero = re.search(r'<section class="hero hero--layered".*?</section>', main, re.S).group(0)
    hero = re.sub(r"(<h1>).*?(</h1>\s*<p class=\"lead\">).*?(</p>)", lambda m: m.group(1) + esc_t(c["h1"]) + m.group(2) + esc_t(c["lead"]) + m.group(3), hero, count=1, flags=re.S)
    cta = re.search(r'<section class="cta-banner cta-banner--layered">.*?</section>', main, re.S).group(0)
    contact = re.search(r'<section class="section" id="contact(?:o)?-home">.*?</section>', main, re.S).group(0)
    contact = re.sub(r'(<strong>(?:Oficina|Office)</strong><span>)[^<]*(</span>)', lambda m: m.group(1) + esc_t(c["contact_office"]) + m.group(2), contact)

    trust = f"""    <div class="trust-bar">
      <div class="container">
        <div class="trust-bar__inner">
          <span>{esc_t(c['trust_label'])}</span>
          {SEP.join(f'<strong>{esc_t(t)}</strong>' for t in c['trust']).replace('</strong><span', '</strong><span').replace(SEP, SEP + chr(10) + '          ')}
        </div>
      </div>
    </div>"""

    about = f"""    <section class="section">
      <div class="container">
        <div class="split split--narrow-text">
          <div class="split__body reveal">
            <span class="overline">{esc_t(c['about_over'])}</span>
            <h2>{esc_t(c['about_h2'])}</h2>
            <p class="mt-24 text-muted">{esc_t(c['about'][0])}</p>
            <p class="text-muted">{esc_t(c['about'][1])}</p>
            <a class="btn btn--dark mt-32" href="{'/es/nosotros/' if lang == 'es' else '/en/about/'}">{esc_t(c['about_btn'])}</a>
          </div>
          <div class="split__media reveal reveal-delay-2">
            <img src="/assets/img/rigor-ingeniero.webp" alt="{esc(c['about_img_alt'])}" width="1920" height="1080" loading="lazy">
          </div>
        </div>
        {stats_html(c['stats'])}
      </div>
    </section>"""

    services = f"""    <section class="section section--gray">
      <div class="container">
        <div class="section-header reveal">
          <span class="overline">{esc_t(ui['services'])}</span>
          <h2>{esc_t(c['svc_h2'])}</h2>
          <p class="lead">{esc_t(HOME[lang]['lead'])}</p>
        </div>
        <div class="services-grid services-grid--3">
{bs.cards_html(lang, ORDER, cta_card=True)}
        </div>
      </div>
    </section>"""

    cards = []
    for i, (tag, title, img, alt) in enumerate(c["projects"]):
        delay = f" reveal-delay-{i % 3}" if i % 3 else ""
        cards.append(
            f"""          <article class="project-card reveal{delay}">
            <img src="/assets/img/{img}" alt="{esc(alt)}" width="800" height="600" loading="lazy">
            <div class="project-card__body"><div class="project-card__tag">{esc_t(tag)}</div><h3>{esc_t(title)}</h3></div>
          </article>"""
        )
    projects_path = "/es/proyectos/" if lang == "es" else "/en/projects/"
    projects = f"""    <section class="section">
      <div class="container">
        <div class="section-header reveal">
          <span class="overline">{esc_t(c['proj_over'])}</span>
          <h2>{esc_t(c['proj_h2'])}</h2>
          <p class="lead">{esc_t(c['proj_lead'])}</p>
        </div>
        <div class="projects-grid">
{chr(10).join(cards)}
        </div>
        <div class="text-center mt-48">
          <a class="btn btn--outline-dark" href="{projects_path}">{esc_t(c['proj_btn'])}</a>
        </div>
      </div>
    </section>"""

    hb = HUB[lang]
    why = bs.process_html(lang, hb["why"], hb["why_overline"], hb["why_h2"])
    cta = re.sub(r"(<h2>).*?(</h2>)", lambda m: m.group(1) + esc_t(HOME[lang]["cta_h2"]) + m.group(2), cta, count=1, flags=re.S)

    new_main = f"\n    {hero}\n\n{trust}\n\n{about}\n\n    <hr class=\"section-divider\">\n\n{services}\n\n{projects}\n\n{why}\n\n    {cta}\n\n    {contact}\n  "
    f.write_text(pre + '<main id="main">' + new_main + "</main>" + post, encoding="utf8")


def build_about(lang):
    ui = UI[lang]
    a = ABOUT[lang]
    f = ROOT / ("es/nosotros.html" if lang == "es" else "en/about.html")
    s = f.read_text(encoding="utf8")
    title = re.search(r"<title>(.*?)</title>", s, re.S).group(1)
    s = set_meta(s, title, a["desc"])
    pre, main, post = split_page(s)
    hero = re.search(r'<section class="hero hero--page hero--layered".*?</section>', main, re.S).group(0)
    hero = re.sub(r"(<h1>).*?(</h1>)", lambda m: m.group(1) + esc_t(a["h1"]) + m.group(2), hero, count=1, flags=re.S)
    cta = re.search(r'<section class="cta-banner cta-banner--layered">.*?</section>', main, re.S).group(0)
    cta = re.sub(r"(<h2>).*?(</h2>)", lambda m: m.group(1) + esc_t(a["cta"]) + m.group(2), cta, count=1, flags=re.S)

    values = []
    for i, (t, d) in enumerate(a["values"]):
        delay = f" reveal-delay-{i % 2}" if i % 2 else ""
        values.append(f'        <div class="value-item reveal{delay}"><h3>{esc_t(t)}</h3><p>{esc_t(d)}</p></div>')
    items = "".join(f"<li>{esc_t(i)}</li>" for i in a["cap_items"])
    mission, vision = a["mission"], a["vision"]
    body = f"""
    {hero}
    <section class="section"><div class="container"><div class="split">
      <div class="reveal"><p class="lead" style="max-width:none;color:var(--gris-medio)">{esc_t(a['lead'])}</p></div>
      <div class="reveal reveal-delay-1"><p class="text-muted">{esc_t(a['body'])}</p></div>
    </div></div></section>
    <section class="section section--gray"><div class="container"><div class="mv-grid reveal">
      <div class="mv-card"><span class="overline">{esc_t(mission[0])}</span><p>{esc_t(mission[1])}</p></div>
      <div class="mv-card"><span class="overline">{esc_t(vision[0])}</span><p>{esc_t(vision[1])}</p></div>
    </div></div></section>
    <section class="section"><div class="container">
      <div class="section-header reveal"><span class="overline">{esc_t(a['values_over'])}</span><h2>{esc_t(a['values_h2'])}</h2></div>
      <div class="values-grid">
{chr(10).join(values)}
      </div>
    </div></section>
    <section class="section section--gray" id="capacidades"><div class="container">
      <div class="split split--reverse">
        <div class="split__body reveal">
          <span class="overline">{esc_t(a['cap_over'])}</span>
          <h2>{esc_t(a['cap_h2'])}</h2>
          <div class="deliverables"><h4>{esc_t(a['cap_dtitle'])}</h4><ul>{items}</ul></div>
        </div>
        <div class="split__media reveal reveal-delay-2">
          <img src="/assets/img/proyecto-equipo-terreno.webp" alt="{esc(a['img_alt'])}" width="1920" height="1080" loading="lazy">
        </div>
      </div>
    </div></section>
    {cta}
  """
    f.write_text(pre + '<main id="main">' + body + "</main>" + post, encoding="utf8")


if __name__ == "__main__":
    for lang in ("es", "en"):
        build_home(lang)
        build_about(lang)
    print("home + about rebuilt")
