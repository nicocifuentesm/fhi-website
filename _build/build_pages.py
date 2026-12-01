#!/usr/bin/env python3
"""Rewrites the secondary pages (Projects, Insights, Sustainability, Careers) and the
contact intro so they match the capabilities-deck positioning. Idempotent: it rebuilds
only the page body and keeps head/header/footer/hero/CTA from the existing file."""
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_home as bh  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def t(s):
    return html.escape(s, quote=False)


def a(s):
    return html.escape(s, quote=True)


PAGES = {
    "es": {
        "projects": "es/proyectos.html",
        "insights": "es/publicaciones.html",
        "sustain": "es/sostenibilidad.html",
        "careers": "es/empleo.html",
        "contact": "es/contacto.html",
        "contact_path": "/es/contacto/",
    },
    "en": {
        "projects": "en/projects.html",
        "insights": "en/insights.html",
        "sustain": "en/sustainability.html",
        "careers": "en/careers.html",
        "contact": "en/contact.html",
        "contact_path": "/en/contact/",
    },
}

T = {
    "es": {
        "projects": {
            "title": "Proyectos | FHI Ingeniería y Construcción",
            "desc": "Tipologías de trabajo de FHI en minería: campañas geotécnicas e hidrogeológicas, ITO y CQA, e ingeniería de la construcción.",
            "lead": "Aplicamos nuestras cinco líneas de servicio en tranques de relaves, pilas de lixiviación, botaderos y obras asociadas. Los casos describen tipologías de trabajo del equipo; los nombres de clientes y las ubicaciones se omiten por confidencialidad.",
            "filters": [("all", "Todos"), ("campanas", "Campañas"), ("ito", "ITO y CQA"), ("construccion", "Ingeniería")],
            "cats": ["campanas", "campanas", "ito", "ito", "ito", "construccion"],
            "works_over": "Tipos de obra",
            "works_h2": "Dónde aplicamos nuestras capacidades",
            "works": [
                ("Tranques de relaves", "Constructibilidad, campañas geotécnicas e hidrogeológicas, ITO y CQA durante la construcción."),
                ("Pilas de lixiviación", "Estudios de terreno y aseguramiento de calidad de obra, incluido el control de geomembranas."),
                ("Botaderos", "Campañas de terreno, constructibilidad y programa maestro de construcción."),
                ("Obras asociadas", "Inspección técnica en movimiento de tierra, hormigones, piping y electricidad."),
            ],
            "cta_h2": "¿Su proyecto requiere el mismo rigor técnico?",
        },
        "insights": {
            "title": "Publicaciones | FHI Ingeniería y Construcción",
            "desc": "Notas técnicas de FHI sobre constructibilidad, campañas geotécnicas e hidrogeológicas, ITO y CQA, y decisiones de ingeniería con CAPEX y OPEX.",
            "lead": "Notas técnicas sobre cómo abordamos cada etapa de un proyecto minero. Solicite la que le interese y se la enviaremos por correo.",
            "btn": "Solicitar nota",
            "modal_btn": "Solicitar documento",
            "articles": [
                ("Constructibilidad · Ingeniería", "Taller de constructibilidad: qué revisar antes de construir",
                 "Interferencias, método constructivo, instalaciones temporales, riesgos y secuencia de ejecución, resueltos antes de llegar a obra.", "publicacion-constructibilidad.webp"),
                ("Campañas de terreno · Geotecnia e hidrogeología", "Campañas geotécnicas e hidrogeológicas con un solo responsable",
                 "De la licitación de contratistas al informe final: cómo se ejecuta, ensaya, supervisa y entrega una campaña con trazabilidad del dato.", "servicio-campanas.webp"),
                ("ITO y CQA · Obra", "Aseguramiento de calidad en tranques de relaves",
                 "Del plan de calidad y el PIE de proyecto al seguimiento de NCR, punch list e informes as-built.", "servicio-ito-cqa.webp"),
                ("CAPEX y OPEX · Ingeniería", "Trade-off de ingeniería: decidir con CAPEX y OPEX",
                 "Cómo comparar alternativas con un cuadro de toma de decisiones basado en costos de inversión y operación.", "servicio-backoffice.webp"),
            ],
        },
        "sustain": {
            "title": "Sostenibilidad | FHI Ingeniería y Construcción",
            "desc": "Seguridad HSEC, calidad y trazabilidad del dato, y gobernanza contractual en cada campaña y obra de FHI.",
            "over": "Enfoque",
            "h2": "Ingeniería al servicio de la seguridad y el entorno",
            "values": [
                ("Seguridad (HSEC)", "Compromiso HSEC y liderazgo visible en terreno, con la gestión de seguridad integrada en cada campaña y obra."),
                ("Calidad y trazabilidad", "Protocolos QA/QC, cadena de custodia y trazabilidad del dato, desde el terreno hasta el informe."),
                ("Gobernanza contractual", "Control de contratistas, seguimiento de KPI y reportabilidad diaria, semanal y mensual."),
                ("Entorno y comunidades", "Planificamos accesos, plataformas y logística de terreno respetando los planes de Medio Ambiente, Comunidad y Asuntos Externos de cada cliente."),
            ],
            "m_over": "Cómo lo gestionamos",
            "m_h2": "Prácticas que aplicamos en terreno",
            "methods": [
                ("HSEC", "Gestión HSEC y asesoría en prevención de riesgos en terreno"),
                ("QA/QC", "Control de testigos, registro geotécnico y revisión cruzada con laboratorio"),
                ("KPI", "Seguimiento del avance físico y contractual de los contratistas"),
                ("Trazabilidad", "Verificación de muestras, intervalos y resultados emitidos"),
                ("Responsabilidad", "Un único frente de responsabilidad ante el cliente"),
            ],
            "doc_over": "Documento",
            "doc_h3": "Presentación de capacidades FHI",
            "doc_p": "Resumen de servicios, metodología y estándares de ejecución de FHI. Disponible para clientes y partners.",
            "doc_btn": "Solicitar PDF",
            "cta_h2": "¿Necesita apoyo en constructibilidad, campañas de terreno o inspección de obra?",
            "modal_btn": "Solicitar documento",
        },
        "careers": {
            "desc": "Trabaje en FHI: perfiles de campañas de terreno, ITO y CQA, constructibilidad y control de proyectos para la minería.",
            "title": "Empleo | FHI Ingeniería y Construcción",
            "c_over": "Cultura",
            "c_h2": "Ingeniería con rigor y cercanía",
            "c_p1": "En FHI trabajamos en equipos dedicados, con contacto directo con el cliente y decisiones técnicas respaldadas por datos verificables y por el estándar de la gran minería.",
            "c_p2": "Buscamos profesionales que valoren la seguridad en terreno, la precisión de los entregables y la capacidad de comunicar hallazgos complejos con claridad.",
            "perks": [
                ("Proyectos reales", "Campañas de terreno, constructibilidad, ITO y CQA"),
                ("Mentoría senior", "Equipo con más de 15 años de experiencia en gran minería"),
                ("Estructura ágil", "Menos capas, más impacto técnico"),
                ("Seguridad primero", "Cultura HSEC en cada campaña y obra"),
            ],
            "v_over": "Perfiles",
            "v_h2": "Áreas en las que buscamos talento",
            "v_lead": "Revisamos de forma continua perfiles alineados a estas áreas. Si el suyo encaja, postule o envíe una postulación espontánea.",
            "jobs": [
                ("Campañas de terreno", "Hidrogeólogo/a o geotécnico/a de terreno",
                 "Supervisión de campañas: sondajes DDH y RC, calicatas, ensayos in situ, registro geotécnico y habilitación de piezómetros.",
                 ["Experiencia en campañas de terreno", "Registro geotécnico e hidrogeológico", "Disponibilidad para terreno"]),
                ("ITO y CQA", "Inspector/a técnico de obra y CQA",
                 "Inspección y aseguramiento de calidad en obras mineras: movimiento de tierra, hormigones, geomembranas, piping y electricidad.",
                 ["Experiencia en obras mineras", "Control de calidad y NCR", "Informes as-built"]),
                ("Ingeniería de la construcción", "Ingeniero/a de constructibilidad y control de proyecto",
                 "Talleres e informes de constructibilidad, programas maestros, planes de ejecución, CAPEX/OPEX y control de proyecto.",
                 ["Lectura de planos y planificación", "Programa maestro y costos", "Coordinación con construcción"]),
            ],
            "apply": "Postular",
            "p_lead": "Adjunte CV y una breve nota sobre su experiencia en minería, terreno o ingeniería de la construcción. Responderemos solo a perfiles avanzados en el proceso.",
            "options": ["Hidrogeólogo/a o geotécnico/a de terreno", "Inspector/a técnico de obra y CQA", "Ingeniero/a de constructibilidad y control de proyecto", "Postulación espontánea"],
        },
        "contact": {
            "desc": "Solicite una propuesta de ingeniería de la construcción, campañas de terreno, talleres de valor, ITO y CQA, o gestión de proyectos para minería.",
            "lead": "Cuéntenos el alcance de su proyecto (ingeniería de la construcción, campañas de terreno, talleres de valor, ITO y CQA, o gestión de proyectos) y le responderemos con una propuesta alineada a sus plazos.",
        },
    },
    "en": {
        "projects": {
            "title": "Projects | FHI Engineering & Construction",
            "desc": "FHI work types in mining: geotechnical and hydrogeological campaigns, ITO and CQA, and construction engineering.",
            "lead": "We apply our five service lines to tailings dams, leach pads, waste dumps and associated works. The cases describe the team's work types; client names and locations are omitted for confidentiality.",
            "filters": [("all", "All"), ("campanas", "Campaigns"), ("ito", "ITO & CQA"), ("construccion", "Engineering")],
            "cats": ["campanas", "campanas", "ito", "ito", "ito", "construccion"],
            "works_over": "Types of works",
            "works_h2": "Where we apply our capabilities",
            "works": [
                ("Tailings dams", "Constructability, geotechnical and hydrogeological campaigns, ITO and CQA during construction."),
                ("Leach pads", "Field studies and construction quality assurance, including geomembrane control."),
                ("Waste dumps", "Field campaigns, constructability and master construction schedule."),
                ("Associated works", "Technical inspection of earthworks, concrete, piping and electrical works."),
            ],
            "cta_h2": "Does your project need the same technical rigor?",
        },
        "insights": {
            "title": "Insights | FHI Engineering & Construction",
            "desc": "FHI technical notes on constructability, geotechnical and hydrogeological campaigns, ITO and CQA, and engineering decisions with CAPEX and OPEX.",
            "lead": "Technical notes on how we approach each stage of a mining project. Request the one you are interested in and we will send it by email.",
            "btn": "Request note",
            "modal_btn": "Request document",
            "articles": [
                ("Constructability · Engineering", "Constructability workshop: what to review before building",
                 "Interferences, construction method, temporary facilities, risks and execution sequence, resolved before they reach the site.", "publicacion-constructibilidad.webp"),
                ("Field campaigns · Geotechnics and hydrogeology", "Geotechnical and hydrogeological campaigns under one point of responsibility",
                 "From contractor tendering to the final report: how a campaign is executed, tested, supervised and delivered with data traceability.", "servicio-campanas.webp"),
                ("ITO and CQA · Construction", "Quality assurance on tailings dams",
                 "From the quality plan and the project inspection and test plan to NCR follow-up, punch lists and as-built reports.", "servicio-ito-cqa.webp"),
                ("CAPEX and OPEX · Engineering", "Engineering trade-off: deciding with CAPEX and OPEX",
                 "How to compare alternatives with a decision matrix based on investment and operating costs.", "servicio-backoffice.webp"),
            ],
        },
        "sustain": {
            "title": "Sustainability | FHI Engineering & Construction",
            "desc": "HSEC safety, data quality and traceability, and contractual governance in every FHI campaign and project.",
            "over": "Approach",
            "h2": "Engineering in the service of safety and the environment",
            "values": [
                ("Safety (HSEC)", "HSEC commitment and visible leadership in the field, with safety management built into every campaign and project."),
                ("Quality and traceability", "QA/QC protocols, chain of custody and data traceability, from the field to the report."),
                ("Contractual governance", "Contractor control, KPI follow-up and daily, weekly and monthly reporting."),
                ("Environment and communities", "We plan access roads, platforms and field logistics in line with each client's Environment, Community and External Affairs plans."),
            ],
            "m_over": "How we manage it",
            "m_h2": "Practices we apply in the field",
            "methods": [
                ("HSEC", "HSEC management and risk-prevention advice in the field"),
                ("QA/QC", "Core control, geotechnical logging and cross-checks with the laboratory"),
                ("KPI", "Follow-up of contractors' physical and contractual progress"),
                ("Traceability", "Verification of samples, intervals and issued results"),
                ("Responsibility", "One point of responsibility for the client"),
            ],
            "doc_over": "Document",
            "doc_h3": "FHI capabilities presentation",
            "doc_p": "A summary of FHI's services, methodology and execution standards. Available to clients and partners.",
            "doc_btn": "Request PDF",
            "cta_h2": "Need support with constructability, field campaigns or works inspection?",
            "modal_btn": "Request document",
        },
        "careers": {
            "desc": "Work at FHI: field campaign, ITO and CQA, constructability and project control profiles for mining.",
            "title": "Careers | FHI Engineering & Construction",
            "c_over": "Culture",
            "c_h2": "Engineering with rigor and proximity",
            "c_p1": "At FHI we work in dedicated teams, with direct contact with the client and technical decisions backed by verifiable data and the standard of large-scale mining.",
            "c_p2": "We look for professionals who value safety in the field, precise deliverables and the ability to explain complex findings clearly.",
            "perks": [
                ("Real projects", "Field campaigns, constructability, ITO and CQA"),
                ("Senior mentoring", "A team with more than 15 years of experience in large-scale mining"),
                ("Agile structure", "Fewer layers, more technical impact"),
                ("Safety first", "HSEC culture in every campaign and project"),
            ],
            "v_over": "Profiles",
            "v_h2": "Areas where we look for talent",
            "v_lead": "We continuously review profiles aligned with these areas. If yours fits, apply or send a spontaneous application.",
            "jobs": [
                ("Field campaigns", "Field hydrogeologist or geotechnical engineer",
                 "Campaign supervision: DDH and RC drilling, test pits, in-situ tests, geotechnical logging and piezometer installation.",
                 ["Field campaign experience", "Geotechnical and hydrogeological logging", "Availability for field work"]),
                ("ITO and CQA", "Technical works inspector and CQA",
                 "Inspection and quality assurance on mining works: earthworks, concrete, geomembranes, piping and electrical.",
                 ["Mining works experience", "Quality control and NCRs", "As-built reports"]),
                ("Construction engineering", "Constructability and project control engineer",
                 "Constructability workshops and reports, master schedules, execution plans, CAPEX/OPEX and project control.",
                 ["Drawing review and planning", "Master schedule and costs", "Coordination with construction"]),
            ],
            "apply": "Apply",
            "p_lead": "Attach your CV and a short note on your experience in mining, field work or construction engineering. We will only reply to profiles that advance in the process.",
            "options": ["Field hydrogeologist or geotechnical engineer", "Technical works inspector and CQA", "Constructability and project control engineer", "Spontaneous application"],
        },
        "contact": {
            "desc": "Request a proposal for construction engineering, field campaigns, value workshops, ITO and CQA, or project management for mining.",
            "lead": "Tell us the scope of your project (construction engineering, field campaigns, value workshops, ITO and CQA, or project management) and we will reply with a proposal aligned to your schedule.",
        },
    },
}


def split_main(s):
    pre, main, post = bh.split_page(s)
    return pre, main, post


def hero_of(main):
    return re.search(r'<section class="hero.*?</section>', main, re.S).group(0)


def cta_of(main):
    m = re.search(r'<section class="cta-banner.*?</section>', main, re.S)
    return m.group(0) if m else ""


def with_cta_h2(cta, h2):
    return re.sub(r"(<h2>).*?(</h2>)", lambda m: m.group(1) + t(h2) + m.group(2), cta, count=1, flags=re.S)


def build_projects(lang):
    p = ROOT / PAGES[lang]["projects"]
    c = T[lang]["projects"]
    pre, main, post = split_main(p.read_text(encoding="utf8"))
    pre = bh.set_meta(pre, c["title"], c["desc"])
    hero, cta = hero_of(main), cta_of(main)
    filters = "\n        ".join(
        f'<button class="filter-btn{" is-active" if k == "all" else ""}" type="button" data-filter="{k}">{t(lbl)}</button>'
        for k, lbl in c["filters"]
    )
    cards = ""
    for i, ((tag, title, img, alt), cat) in enumerate(zip(bh.C[lang]["projects"], c["cats"])):
        cards += f"""          <article class="project-card reveal" data-category="{cat}">
            <img src="/assets/img/{img}" alt="{a(alt)}" width="800" height="600" loading="lazy">
            <div class="project-card__body"><div class="project-card__tag">{t(tag)}</div><h3>{t(title)}</h3></div>
          </article>
"""
    works = "".join(
        f'<div class="value-item reveal{" reveal-delay-1" if i % 2 else ""}"><h3>{t(h)}</h3><p>{t(d)}</p></div>'
        for i, (h, d) in enumerate(c["works"])
    )
    body = f"""{hero}
    <section class="section"><div class="container">
      <p class="lead reveal mb-48">{t(c['lead'])}</p>
      <div class="filters reveal" role="group" aria-label="Filtros">
        {filters}
      </div>
      <div class="projects-grid">
{cards}      </div>
    </div></section>
    <section class="section section--gray" id="tipos-de-obra"><div class="container">
      <div class="section-header reveal"><span class="overline">{t(c['works_over'])}</span><h2>{t(c['works_h2'])}</h2></div>
      <div class="values-grid">{works}</div>
    </div></section>
    {with_cta_h2(cta, c['cta_h2'])}
  """
    p.write_text(pre + '<main id="main">\n        ' + body + "</main>" + post, encoding="utf8")


def build_insights(lang):
    p = ROOT / PAGES[lang]["insights"]
    c = T[lang]["insights"]
    pre, main, post = split_main(p.read_text(encoding="utf8"))
    pre = bh.set_meta(pre, c["title"], c["desc"])
    hero = hero_of(main)
    rows = ""
    for meta, title, desc, img in c["articles"]:
        rows += f"""        <article class="article-row reveal">
          <div class="article-row__img"><img src="/assets/img/{img}" alt="" width="560" height="350" loading="lazy"></div>
          <div>
            <div class="article-row__meta">{t(meta)}</div>
            <h3>{t(title)}</h3>
            <p>{t(desc)}</p>
          </div>
          <div>
            <a class="btn btn--outline-dark btn--sm" href="#" data-download data-download-title="{a(title)}">{t(c['btn'])}</a>
          </div>
        </article>
"""
    body = f"""{hero}
    <section class="section"><div class="container">
      <p class="lead reveal mb-48">{t(c['lead'])}</p>
      <div class="article-list">
{rows}      </div>
    </div></section>
  """
    post = post.replace("Enviar y descargar", c["modal_btn"]).replace("Send and download", c["modal_btn"])
    p.write_text(pre + '<main id="main">\n        ' + body + "</main>" + post, encoding="utf8")


def build_sustain(lang):
    p = ROOT / PAGES[lang]["sustain"]
    c = T[lang]["sustain"]
    pre, main, post = split_main(p.read_text(encoding="utf8"))
    pre = bh.set_meta(pre, c["title"], c["desc"])
    hero, cta = hero_of(main), cta_of(main)
    vals = "".join(
        f'<div class="value-item reveal{" reveal-delay-1" if i % 2 else ""}"><h3>{t(h)}</h3><p>{t(d)}</p></div>'
        for i, (h, d) in enumerate(c["values"])
    )
    methods = "".join(f"<li><strong>{t(h)}</strong><span>{t(d)}</span></li>" for h, d in c["methods"])
    body = f"""{hero}

    <section class="section"><div class="container">
      <div class="section-header reveal"><span class="overline">{t(c['over'])}</span><h2>{t(c['h2'])}</h2></div>
      <div class="values-grid">{vals}</div>
    </div></section>

    <section class="section section--gray"><div class="container">
      <div class="split">
        <div class="reveal">
          <span class="overline">{t(c['m_over'])}</span>
          <h2>{t(c['m_h2'])}</h2>
          <ul class="method-list mt-32">
            {methods}
          </ul>
        </div>
        <div class="reveal reveal-delay-1">
          <div class="esg-card">
            <span class="overline">{t(c['doc_over'])}</span>
            <h3>{t(c['doc_h3'])}</h3>
            <p class="text-muted">{t(c['doc_p'])}</p>
            <a class="btn btn--primary mt-24" href="#" data-download data-download-title="{a(c['doc_h3'])}">{t(c['doc_btn'])}</a>
          </div>
        </div>
      </div>
    </div></section>

    {with_cta_h2(cta, c['cta_h2'])}
  """
    post = post.replace("Enviar y descargar", c["modal_btn"]).replace("Send and download", c["modal_btn"])
    p.write_text(pre + '<main id="main">\n        ' + body + "</main>" + post, encoding="utf8")


def build_careers(lang):
    p = ROOT / PAGES[lang]["careers"]
    c = T[lang]["careers"]
    vac_id, app_id = ("vacantes", "postular") if lang == "es" else ("openings", "apply")
    s = p.read_text(encoding="utf8")
    pre, main, post = split_main(s)
    pre = bh.set_meta(pre, c["title"], c["desc"])

    hero = hero_of(main)
    # culture section (first section after hero)
    perks = "".join(f"<li><strong>{t(h)}</strong> — {t(d)}</li>" for h, d in c["perks"])
    culture = f"""    <section class="section"><div class="container">
      <div class="split">
        <div class="reveal">
          <span class="overline">{t(c['c_over'])}</span>
          <h2>{t(c['c_h2'])}</h2>
          <p class="mt-24 text-muted">{t(c['c_p1'])}</p>
          <p class="text-muted">{t(c['c_p2'])}</p>
        </div>
        <div class="reveal reveal-delay-1">
          <ul class="job-perks">
            {perks}
          </ul>
        </div>
      </div>
    </div></section>
"""
    jobs = ""
    for i, (meta, title, desc, bullets) in enumerate(c["jobs"]):
        delay = "" if i == 0 else f" reveal-delay-{i}"
        lis = "".join(f"<li>{t(b)}</li>" for b in bullets)
        jobs += f"""        <article class="job-card reveal{delay}">
          <div class="job-card__meta">{t(meta)}</div>
          <h3>{t(title)}</h3>
          <p>{t(desc)}</p>
          <ul>{lis}</ul>
          <a class="btn btn--dark btn--sm" href="#{app_id}">{t(c['apply'])}</a>
        </article>
"""
    vac = f"""    <section class="section section--gray" id="{vac_id}"><div class="container">
      <div class="section-header reveal"><span class="overline">{t(c['v_over'])}</span><h2>{t(c['v_h2'])}</h2>
        <p class="lead">{t(c['v_lead'])}</p></div>
      <div class="job-list">
{jobs}      </div>
    </div></section>
"""
    # application section: keep the original, patch the lead and select options
    app = re.search(rf'<section class="section" id="{app_id}">.*?</section>', main, re.S).group(0)
    app = re.sub(r'(<p class="lead mt-24">).*?(</p>)', lambda m: m.group(1) + t(c["p_lead"]) + m.group(2), app, count=1, flags=re.S)
    opts = "\n                ".join(f"<option>{t(o)}</option>" for o in c["options"])
    app = re.sub(r'(<select id="role" name="role">\s*).*?(\s*</select>)', lambda m: m.group(1) + opts + m.group(2), app, count=1, flags=re.S)
    body = f"{hero}\n\n{culture}\n{vac}\n    {app}\n  "
    p.write_text(pre + '<main id="main">\n        ' + body + "</main>" + post, encoding="utf8")


def patch_contact(lang):
    p = ROOT / PAGES[lang]["contact"]
    c = T[lang]["contact"]
    s = p.read_text(encoding="utf8")
    s, n = re.subn(r'(<p class="lead" style="max-width:none">).*?(</p>)', lambda m: m.group(1) + t(c["lead"]) + m.group(2), s, count=1, flags=re.S)
    assert n == 1, p
    s = bh.set_meta(s, re.search(r"<title>(.*?)</title>", s).group(1).replace("&amp;", "&"), c["desc"])
    p.write_text(s, encoding="utf8")


PORTAL = {
    "es/portal.html": [
        ("entregables y reportes de monitoreo de proyectos FHI", "entregables e informes de campaña de proyectos FHI"),
        ("</i> Monitoreo</span>", "</i> Informes</span>"),
        ("entregables, reportes de monitoreo e hitos", "entregables, informes de campaña e hitos"),
    ],
    "en/portal.html": [
        ("project deliverables and monitoring reports", "project deliverables and campaign reports"),
        ("</i> Monitoring</span>", "</i> Reports</span>"),
        ("deliverables, monitoring reports and project milestones", "deliverables, campaign reports and project milestones"),
    ],
}


def patch_portal():
    for f, pairs in PORTAL.items():
        p = ROOT / f
        s = p.read_text(encoding="utf8")
        for old, new in pairs:
            s = s.replace(old, new)
        p.write_text(s, encoding="utf8")


def main():
    patch_portal()
    for lang in ("es", "en"):
        build_projects(lang)
        build_insights(lang)
        build_sustain(lang)
        build_careers(lang)
        patch_contact(lang)
    print("secondary pages rebuilt")


if __name__ == "__main__":
    main()
