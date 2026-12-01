#!/usr/bin/env python3
"""Technical notes (Publicaciones / Insights) and work-type pages (Proyectos / Projects).

Each note and each work type is an independent, indexable page. All statements are built
from the capabilities in the company deck; no client names, locations or results are claimed.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_services as bs  # noqa: E402
from build_services import (  # noqa: E402
    OG_DEFAULT,
    UI,
    abs_url,
    breadcrumb_html,
    breadcrumb_ld,
    cards_html,
    cta_html,
    esc,
    esc_t,
    head,
    hero_html,
    org_node,
    page,
    path_to_file,
    read_shell,
    set_lang_links,
    url,
    write,
)

PUBLISHED = "2026-12-01"

HUBS = {
    "notes": {"es": "/es/publicaciones/", "en": "/en/insights/"},
    "works": {"es": "/es/proyectos/", "en": "/en/projects/"},
}
LABELS = {
    "es": {"notes": "Publicaciones", "works": "Proyectos", "note": "Nota técnica", "related": "Servicio relacionado",
           "back_notes": "Volver a Publicaciones", "services_h2": "Servicios que aplicamos", "services_over": "Servicios",
           "covers_over": "Qué cubrimos", "date": "1 de diciembre de 2026", "cta_h2": "¿Conversamos sobre su proyecto?"},
    "en": {"notes": "Insights", "works": "Projects", "note": "Technical note", "related": "Related service",
           "back_notes": "Back to Insights", "services_h2": "Services we apply", "services_over": "Services",
           "covers_over": "What we cover", "date": "December 1, 2026", "cta_h2": "Shall we talk about your project?"},
}

# --------------------------------------------------------------------------- technical notes
NOTES = {
    "constructability": {
        "service": "construction",
        "es": {
            "slug": "taller-de-constructibilidad",
            "title": "Taller de constructibilidad: qué revisar antes de construir",
            "meta_title": "Taller de constructibilidad: qué revisar | FHI",
            "desc": "Qué se revisa en un taller de constructibilidad y qué incluye el informe: interferencias, método constructivo, riesgos y secuencia de ejecución.",
            "lead": "Un taller de constructibilidad reúne a ingeniería y construcción para detectar, antes de llegar a obra, lo que después costaría plazo y dinero.",
            "sections": [
                ("Qué se revisa", ["p:El taller recorre el proyecto con una lista de verificación pensada para la obra, no para el escritorio:",
                                    "ul:Descripción del proyecto y análisis de las condiciones del sitio.|Identificación y análisis de interferencias.|Disposición de instalaciones temporales y de equipos para maniobras.|Método constructivo.|Identificación y mitigación de riesgos de la construcción.|Secuencia constructiva y programa de ejecución.",
                                    "p:A esto se suman los mínimos establecidos en los estándares que entrega cada cliente."]),
                ("Qué entrega", ["p:El resultado es un informe de constructibilidad que deja trazabilidad de lo analizado:",
                                  "ul:Objetivo y alcance.|Descripción del proyecto.|Análisis de interferencias.|Métodos constructivos analizados.|Programa de constructibilidad.|Análisis de hallazgos, incluidos los detectados antes y después del taller."]),
                ("En qué etapa conviene hacerlo", ["p:La constructibilidad se aplica en prefactibilidad, factibilidad e ingeniería de detalle. Según el tipo de proyecto, las fases pueden reducirse o eliminarse, de modo que el alcance se ajusta a lo que la obra necesita.",
                                                    "p:Los resultados alimentan el programa maestro, el plan de ejecución del proyecto y la estimación de CAPEX y OPEX."]),
            ],
        },
        "en": {
            "slug": "constructability-workshop",
            "title": "Constructability workshop: what to review before building",
            "meta_title": "Constructability workshop: what to review | FHI",
            "desc": "What a constructability workshop reviews and what the report includes: interferences, construction method, risks and execution sequence.",
            "lead": "A constructability workshop brings engineering and construction together to find, before work starts, what would later cost schedule and money.",
            "sections": [
                ("What is reviewed", ["p:The workshop walks through the project with a checklist built for the site, not for the desk:",
                                       "ul:Project description and analysis of site conditions.|Identification and analysis of interferences.|Layout of temporary facilities and equipment for lifting operations.|Construction method.|Identification and mitigation of construction risks.|Construction sequence and execution schedule.",
                                       "p:On top of this come the minimums set in each client's standards."]),
                ("What it delivers", ["p:The result is a constructability report that records what was analyzed:",
                                       "ul:Objective and scope.|Project description.|Interference analysis.|Construction methods analyzed.|Constructability schedule.|Analysis of findings, including those detected before and after the workshop."]),
                ("When it makes sense", ["p:Constructability applies at pre-feasibility, feasibility and detailed engineering. Depending on the project, phases can be reduced or removed, so the scope matches what the work needs.",
                                          "p:The results feed the master schedule, the project execution plan and the CAPEX and OPEX estimate."]),
            ],
        },
    },
    "campaigns": {
        "service": "campaigns",
        "es": {
            "slug": "campanas-con-un-solo-responsable",
            "title": "Campañas geotécnicas e hidrogeológicas con un solo responsable",
            "meta_title": "Campañas geotécnicas con un solo responsable | FHI",
            "desc": "Cómo se gestiona una campaña de terreno de punta a punta: licitación, ejecución, ensayos, supervisión y entrega, con trazabilidad del dato.",
            "lead": "Una campaña de terreno genera los datos con los que se toman decisiones de ingeniería. Gestionarla con un solo responsable reduce interfaces y protege la calidad del dato.",
            "sections": [
                ("Cinco etapas, un mismo estándar", ["ul:Licitación de contratistas: selección técnica y contractual trazable.|Ejecución: gestión de sondajes diamantina (HQ3, PQ) y aire reverso, calicatas y movimientos de tierra, ensayos CPTu y geofísica (SR/MASW, ERT, Nakamura, GPR).|Ensayos: supervisión de pruebas de permeabilidad (bombeo, air lift, Lugeon, Lefranc), de resistencia (SPT, veleta) y seguimiento de ensayos de laboratorio.|Supervisión: control permanente en terreno, control de testigos y registro geotécnico, cadena de custodia y protocolos QA/QC.|Entrega: informe factual, informe geotécnico y soporte a las decisiones de ingeniería."]),
                ("Quién hace qué", ["ul:FHI dirige: planificación y alcance, gestión y administración contractual, supervisión QA/QC permanente, integración de datos y entregables, y gestión HSEC.|El subcontratista ejecuta: movilización y operación de equipos, movimiento de tierras, sondajes, habilitación y pruebas de bombeo.|El cliente recibe: un solo interlocutor técnico, mayor control de seguridad y plazo, trazabilidad completa del dato y reportabilidad estructurada."]),
                ("Control y reportabilidad", ["p:El avance físico y contractual de los contratistas se sigue con KPI y reportes diarios, semanales y mensuales. Los resultados de campaña se cruzan con los de laboratorio y se validan con controles de coherencia entre ensayos relacionados."]),
            ],
        },
        "en": {
            "slug": "field-campaigns-single-responsibility",
            "title": "Geotechnical and hydrogeological campaigns under one point of responsibility",
            "meta_title": "Field campaigns with one responsible party | FHI",
            "desc": "How a field campaign is managed end to end: tendering, execution, testing, supervision and delivery, with data traceability.",
            "lead": "A field campaign produces the data that engineering decisions rely on. Managing it under one point of responsibility reduces interfaces and protects data quality.",
            "sections": [
                ("Five stages, one standard", ["ul:Contractor tendering: traceable technical and contractual selection.|Execution: management of diamond (HQ3, PQ) and reverse-circulation drilling, test pits and earthworks, CPTu tests and geophysics (SR/MASW, ERT, Nakamura, GPR).|Testing: supervision of permeability tests (pumping, air lift, Lugeon, Lefranc) and strength tests (SPT, vane), plus follow-up of laboratory tests.|Supervision: permanent field control, core control and geotechnical logging, chain of custody and QA/QC protocols.|Delivery: factual report, geotechnical report and support for engineering decisions."]),
                ("Who does what", ["ul:FHI directs: planning and scope, contract management and administration, permanent QA/QC supervision, data and deliverable integration, and HSEC management.|The subcontractor executes: equipment mobilization and operation, earthworks, drilling, well completion and pumping tests.|The client receives: one technical counterpart, tighter safety and schedule control, full data traceability and structured reporting."]),
                ("Control and reporting", ["p:Contractors' physical and contractual progress is tracked with KPIs and daily, weekly and monthly reports. Campaign results are cross-checked against laboratory results and validated with coherence checks between related tests."]),
            ],
        },
    },
    "cqa": {
        "service": "ito",
        "es": {
            "slug": "aseguramiento-de-calidad-tranques-de-relaves",
            "title": "Aseguramiento de calidad en tranques de relaves",
            "meta_title": "Aseguramiento de calidad en tranques de relaves | FHI",
            "desc": "Del plan de calidad y el PIE al seguimiento de NCR, punch list e informes as-built: cómo funciona el CQA en un tranque de relaves.",
            "lead": "El CQA convierte el plan de calidad en evidencia: registros, no conformidades cerradas y un as-built confiable al entregar la obra.",
            "sections": [
                ("Del plan al as-built", ["ul:Elaboración de los planes de calidad del servicio.|Generación del PIE de proyecto para el área de ingeniería y revisión de los PIE de las empresas contratistas.|Ejecución de QA e ingeniería de terreno, incluido el Construction Management.|Elaboración y seguimiento de NCR y RAP de obra.|Soporte en caminatas de entrega (punch list).|Elaboración de informes as-built."]),
                ("Más allá de la obra", ["p:El CQA también se desarrolla en fábrica (geomembranas, piping, bombas y otros equipos) y considera la supervisión del cumplimiento de las normas de seguridad y salud ocupacional."]),
                ("Inspección técnica de obra complementaria", ["p:La ITO acompaña desde el estudio de antecedentes hasta la desmovilización y el cierre del servicio, con inspección en terreno de movimiento de tierra, hormigones, geomembranas, mecánica y piping, y electricidad. Incluye control de proyecto (planificación y control, control documental, SSO) y soporte en auditorías laborales."]),
            ],
        },
        "en": {
            "slug": "quality-assurance-tailings-dams",
            "title": "Quality assurance on tailings dams",
            "meta_title": "Quality assurance on tailings dams | FHI",
            "desc": "From the quality plan and the PIE to NCR follow-up, punch lists and as-built reports: how CQA works on a tailings dam.",
            "lead": "CQA turns the quality plan into evidence: records, closed non-conformities and a reliable as-built at handover.",
            "sections": [
                ("From plan to as-built", ["ul:Preparation of the service quality plans.|Generation of the project PIE (inspection and test plan) for the engineering area, and review of contractors' PIEs.|QA execution and field engineering, including Construction Management.|Preparation and follow-up of NCRs and RAPs.|Support in handover walkdowns (punch list).|Preparation of as-built reports."]),
                ("Beyond the site", ["p:CQA is also carried out at the factory (geomembranes, piping, pumps and other equipment) and includes supervision of compliance with occupational health and safety standards."]),
                ("Complementary technical inspection", ["p:ITO accompanies the work from the review of background information to demobilization and service close-out, with field inspection of earthworks, concrete, geomembranes, mechanical and piping, and electrical works. It includes project control (planning and control, document control, safety) and support for labor audits."]),
            ],
        },
    },
    "tradeoff": {
        "service": "construction",
        "es": {
            "slug": "trade-off-capex-opex",
            "title": "Trade-off de ingeniería: decidir con CAPEX y OPEX",
            "meta_title": "Trade-off de ingeniería con CAPEX y OPEX | FHI",
            "desc": "Cómo comparar alternativas de ingeniería con un cuadro de decisión basado en costos de inversión y de operación.",
            "lead": "Comparar alternativas con costos de inversión y de operación evita decidir solo por el menor costo inicial.",
            "sections": [
                ("Qué información se necesita", ["p:Según la etapa (prefactibilidad, factibilidad o ingeniería de detalle), los insumos típicos son:",
                                                   "ul:Cubicaciones (MTO) y programa maestro.|Modalidad de turnos y estructura de trabajo.|Disponibilidad de servicios básicos e infraestructura existente.|Restricciones legales y de permisos."]),
                ("Qué se entrega", ["ul:Informe CAPEX e informe OPEX, con sus bases de estimación.|Informe de trade-off con un cuadro de toma de decisiones que compara las alternativas."]),
                ("Cómo se usa", ["p:El cuadro permite al cliente decidir con criterios explícitos. Se apoya en el programa maestro y en los demás insumos del proyecto."]),
            ],
        },
        "en": {
            "slug": "capex-opex-trade-off",
            "title": "Engineering trade-off: deciding with CAPEX and OPEX",
            "meta_title": "Engineering trade-off with CAPEX and OPEX | FHI",
            "desc": "How to compare engineering alternatives with a decision matrix based on investment and operating costs.",
            "lead": "Comparing alternatives with investment and operating costs avoids deciding on the lowest initial cost alone.",
            "sections": [
                ("What information is needed", ["p:Depending on the stage (pre-feasibility, feasibility or detailed engineering), typical inputs are:",
                                                  "ul:Quantities (MTO) and master schedule.|Shift mode and work structure.|Availability of basic services and existing infrastructure.|Legal and permit restrictions."]),
                ("What it delivers", ["ul:CAPEX report and OPEX report, with their estimating basis.|Trade-off report with a decision matrix that compares the alternatives."]),
                ("How it is used", ["p:The matrix lets the client decide with explicit criteria. It builds on the master schedule and the project's other inputs."]),
            ],
        },
    },
}
NOTE_ORDER = ["constructability", "campaigns", "cqa", "tradeoff"]

# --------------------------------------------------------------------------- work types
WORKS = {
    "tailings": {
        "services": ["construction", "campaigns", "ito", "backoffice"],
        "image": "proyecto-relave-1.webp",
        "es": {
            "slug": "tranques-de-relaves",
            "h1": "Ingeniería, terreno y control para tranques de relaves",
            "title": "Servicios para tranques de relaves | FHI",
            "desc": "Constructibilidad, campañas geotécnicas e hidrogeológicas, ITO y CQA para tranques de relaves en minería.",
            "lead": "Acompañamos un tranque de relaves desde la ingeniería hasta la entrega de la obra, con un único responsable y trazabilidad en cada etapa.",
            "covers": [
                ("Antes de construir", "Talleres e informes de constructibilidad, programa maestro, plan de ejecución y estimación de CAPEX y OPEX."),
                ("Conocer el terreno", "Campañas geotécnicas e hidrogeológicas: sondajes, calicatas, ensayos CPTu, geofísica, pruebas de permeabilidad e instalación de piezómetros."),
                ("Durante la obra", "Aseguramiento de calidad (CQA) con plan de calidad, PIE, seguimiento de NCR, punch list e informes as-built, incluido el CQA en fábrica."),
                ("Administración", "Control documental, acreditación, logística y control de proyecto con soporte Back Office."),
            ],
        },
        "en": {
            "slug": "tailings-dams",
            "h1": "Engineering, field work and control for tailings dams",
            "title": "Services for tailings dams | FHI",
            "desc": "Constructability, geotechnical and hydrogeological campaigns, ITO and CQA for tailings dams in mining.",
            "lead": "We support a tailings dam from engineering to handover, with one point of responsibility and traceability at every stage.",
            "covers": [
                ("Before building", "Constructability workshops and reports, master schedule, execution plan and CAPEX and OPEX estimate."),
                ("Knowing the ground", "Geotechnical and hydrogeological campaigns: drilling, test pits, CPTu tests, geophysics, permeability tests and piezometer installation."),
                ("During construction", "Quality assurance (CQA) with quality plan, PIE, NCR follow-up, punch list and as-built reports, including factory CQA."),
                ("Administration", "Document control, accreditation, logistics and project control with Back Office support."),
            ],
        },
    },
    "leach": {
        "services": ["construction", "ito", "backoffice"],
        "image": "constructibilidad.webp",
        "es": {
            "slug": "pilas-de-lixiviacion",
            "h1": "Ingeniería y control de obra para pilas de lixiviación",
            "title": "Servicios para pilas de lixiviación | FHI",
            "desc": "Constructibilidad, ITO y CQA, incluido el control de geomembranas, para pilas de lixiviación en minería.",
            "lead": "Apoyamos la construcción de pilas de lixiviación con constructibilidad, inspección técnica y aseguramiento de calidad.",
            "covers": [
                ("Planificación", "Constructibilidad, programa maestro y plan de ejecución, con análisis de interferencias y secuencia constructiva."),
                ("Inspección en obra", "ITO en movimiento de tierra, hormigones, geomembranas, mecánica y piping, y electricidad."),
                ("Calidad", "CQA con plan de calidad, seguimiento de NCR y RAP, punch list e informes as-built, incluido el CQA de geomembranas en fábrica."),
                ("Administración", "Control de proyecto, control documental y soporte Back Office."),
            ],
        },
        "en": {
            "slug": "leach-pads",
            "h1": "Engineering and works control for leach pads",
            "title": "Services for leach pads | FHI",
            "desc": "Constructability, ITO and CQA, including geomembrane control, for leach pads in mining.",
            "lead": "We support leach pad construction with constructability, technical inspection and quality assurance.",
            "covers": [
                ("Planning", "Constructability, master schedule and execution plan, with interference analysis and construction sequence."),
                ("Site inspection", "ITO on earthworks, concrete, geomembranes, mechanical and piping, and electrical works."),
                ("Quality", "CQA with quality plan, NCR and RAP follow-up, punch list and as-built reports, including factory CQA of geomembranes."),
                ("Administration", "Project control, document control and Back Office support."),
            ],
        },
    },
    "dumps": {
        "services": ["campaigns", "construction", "workshops"],
        "image": "campana-spt.webp",
        "es": {
            "slug": "botaderos",
            "h1": "Campañas de terreno e ingeniería para botaderos",
            "title": "Servicios para botaderos | FHI",
            "desc": "Campañas geotécnicas e hidrogeológicas, constructibilidad y talleres de valor para botaderos en minería.",
            "lead": "Conocer el terreno y decidir con datos confiables es la base de un botadero bien planificado.",
            "covers": [
                ("Terreno", "Calicatas, sondajes y ensayos in situ de densidad, permeabilidad y granulometría, con registro geotécnico y fotográfico."),
                ("Ingeniería", "Constructibilidad, programa maestro y trade-off de CAPEX y OPEX para comparar alternativas."),
                ("Talleres", "Talleres de riesgos, interferencias y trade-off de ingeniería, con moderación de los talleres."),
                ("Entregables", "Informe factual e informe geotécnico para sustentar las decisiones de ingeniería."),
            ],
        },
        "en": {
            "slug": "waste-dumps",
            "h1": "Field campaigns and engineering for waste dumps",
            "title": "Services for waste dumps | FHI",
            "desc": "Geotechnical and hydrogeological campaigns, constructability and value workshops for waste dumps in mining.",
            "lead": "Knowing the ground and deciding with reliable data is the basis of a well-planned waste dump.",
            "covers": [
                ("Field", "Test pits, drilling and in-situ density, permeability and grain-size tests, with geotechnical and photographic logging."),
                ("Engineering", "Constructability, master schedule and CAPEX and OPEX trade-off to compare alternatives."),
                ("Workshops", "Risk, interference and engineering trade-off workshops, with workshop moderation."),
                ("Deliverables", "Factual report and geotechnical report to support engineering decisions."),
            ],
        },
    },
    "associated": {
        "services": ["ito", "backoffice", "construction"],
        "image": "servicio-ito-cqa.webp",
        "es": {
            "slug": "obras-asociadas",
            "h1": "Inspección y control para obras asociadas",
            "title": "Servicios para obras asociadas | FHI",
            "desc": "ITO, CQA y control de proyecto para obras asociadas en minería: movimiento de tierra, hormigones, piping y electricidad.",
            "lead": "Inspección técnica, aseguramiento de calidad y control de proyecto para las obras que acompañan a una faena minera.",
            "covers": [
                ("Inspección", "ITO en movimiento de tierra, hormigones, geomembranas, mecánica y piping, y electricidad."),
                ("Control de proyecto", "Planificación y control, control documental y cumplimiento de normas de seguridad y salud ocupacional."),
                ("Cierre", "Soporte en auditorías laborales, caminatas de entrega, desmovilización y cierre del servicio."),
                ("Administración", "Acreditación, logística y control de documentos con soporte Back Office."),
            ],
        },
        "en": {
            "slug": "associated-works",
            "h1": "Inspection and control for associated works",
            "title": "Services for associated works | FHI",
            "desc": "ITO, CQA and project control for associated works in mining: earthworks, concrete, piping and electrical.",
            "lead": "Technical inspection, quality assurance and project control for the works that support a mine site.",
            "covers": [
                ("Inspection", "ITO on earthworks, concrete, geomembranes, mechanical and piping, and electrical works."),
                ("Project control", "Planning and control, document control and compliance with occupational health and safety standards."),
                ("Close-out", "Support for labor audits, handover walkdowns, demobilization and service close-out."),
                ("Administration", "Accreditation, logistics and document control with Back Office support."),
            ],
        },
    },
}
WORK_ORDER = ["tailings", "leach", "dumps", "associated"]


def note_url(lang, key):
    return f"{HUBS['notes'][lang]}{NOTES[key][lang]['slug']}/"


def work_url(lang, key):
    return f"{HUBS['works'][lang]}{WORKS[key][lang]['slug']}/"


def note_body(blocks):
    out = []
    for b in blocks:
        kind, _, txt = b.partition(":")
        if kind == "p":
            out.append(f"<p>{esc_t(txt)}</p>")
        else:
            out.append("<ul>" + "".join(f"<li>{esc_t(i)}</li>" for i in txt.split("|")) + "</ul>")
    return "\n          ".join(out)


def build_note(lang, key):
    n = NOTES[key]
    c = n[lang]
    L = LABELS[lang]
    ui = UI[lang]
    pre, post, hero_tpl, cta_tpl = read_shell(lang)
    es_path, en_path = note_url("es", key), note_url("en", key)
    pre = set_lang_links(pre, es_path, en_path)
    path = note_url(lang, key)
    trail = [(ui["home"], ui["home_path"]), (L["notes"], HUBS["notes"][lang]), (c["title"], path)]
    graph = [
        org_node(lang),
        {
            "@type": "Article",
            "@id": abs_url(path) + "#article",
            "headline": c["title"],
            "description": c["desc"],
            "datePublished": PUBLISHED,
            "dateModified": PUBLISHED,
            "inLanguage": lang,
            "author": {"@id": f"{bs.SITE}/#org"},
            "publisher": {"@id": f"{bs.SITE}/#org"},
            "mainEntityOfPage": abs_url(path),
            "image": OG_DEFAULT,
        },
        breadcrumb_ld(lang, trail),
    ]
    h = head(lang, path, es_path, en_path, c["meta_title"], c["desc"], OG_DEFAULT, {"@context": "https://schema.org", "@graph": graph})
    h = h.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">')
    svc_key = n["service"]
    svc_name = bs.svc(svc_key, lang)["nav"]
    sections = "\n".join(
        f"          <h2>{esc_t(t)}</h2>\n          {note_body(blocks)}" for t, blocks in c["sections"]
    )
    main = f"""{hero_html(hero_tpl, L['notes'], c['title'])}
{breadcrumb_html(lang, trail)}

    <section class="section"><div class="container">
      <article class="article">
        <p class="article__meta">{esc_t(L['note'])} · <time datetime="{PUBLISHED}">{esc_t(L['date'])}</time> · FHI</p>
        <p class="lead">{esc_t(c['lead'])}</p>
        <div class="article__body">
{sections}
        </div>
        <aside class="article__service"><strong>{esc_t(L['related'])}:</strong> <a href="{url(lang, svc_key)}">{esc_t(svc_name)}</a></aside>
        <a class="btn btn--outline-dark mt-32" href="{HUBS['notes'][lang]}">{esc_t(L['back_notes'])}</a>
      </article>
    </div></section>

{cta_html(cta_tpl, lang, L['cta_h2'])}"""
    return page(lang, h, pre, main, post), path


def build_work(lang, key):
    w = WORKS[key]
    c = w[lang]
    L = LABELS[lang]
    ui = UI[lang]
    pre, post, hero_tpl, cta_tpl = read_shell(lang)
    es_path, en_path = work_url("es", key), work_url("en", key)
    pre = set_lang_links(pre, es_path, en_path)
    path = work_url(lang, key)
    trail = [(ui["home"], ui["home_path"]), (L["works"], HUBS["works"][lang]), (c["h1"], path)]
    graph = [
        org_node(lang),
        {
            "@type": "Service",
            "@id": abs_url(path) + "#service",
            "name": c["h1"],
            "description": c["desc"],
            "provider": {"@id": f"{bs.SITE}/#org"},
            "areaServed": {"@type": "Country", "name": "Chile"},
            "url": abs_url(path),
        },
        breadcrumb_ld(lang, trail),
    ]
    h = head(lang, path, es_path, en_path, c["title"], c["desc"], OG_DEFAULT, {"@context": "https://schema.org", "@graph": graph})
    covers = "".join(
        f'<div class="value-item reveal{" reveal-delay-1" if i % 2 else ""}"><h3>{esc_t(t)}</h3><p>{esc_t(d)}</p></div>'
        for i, (t, d) in enumerate(c["covers"])
    )
    main = f"""{hero_html(hero_tpl, L['works'], c['h1'])}
{breadcrumb_html(lang, trail)}

    <section class="section"><div class="container">
      <div class="split split--narrow-text">
        <div class="split__body reveal">
          <span class="overline">{esc_t(L['covers_over'])}</span>
          <h2>{esc_t(c['h1'])}</h2>
          <p class="lead mt-24" style="max-width:none;color:var(--negro)">{esc_t(c['lead'])}</p>
          <a class="btn btn--primary mt-32" href="{ui['contact_path']}">{esc_t(ui['cta_btn'])}</a>
        </div>
        <div class="split__media reveal reveal-delay-2">
          <img src="/assets/img/{w['image']}" alt="" width="1600" height="900" loading="lazy">
        </div>
      </div>
    </div></section>

    <section class="section section--gray"><div class="container">
      <div class="section-header reveal"><span class="overline">{esc_t(L['covers_over'])}</span><h2>{esc_t(c['h1'])}</h2></div>
      <div class="values-grid">{covers}</div>
    </div></section>

    <section class="section"><div class="container">
      <div class="section-header reveal"><span class="overline">{esc_t(L['services_over'])}</span><h2>{esc_t(L['services_h2'])}</h2></div>
      <div class="services-grid services-grid--3">
{cards_html(lang, w['services'])}
      </div>
    </div></section>

{cta_html(cta_tpl, lang, L['cta_h2'])}"""
    return page(lang, h, pre, main, post), path


def sitemap_entries():
    """(es_path, en_path, changefreq, priority) for every page built here."""
    out = []
    for k in NOTE_ORDER:
        out.append((note_url("es", k), note_url("en", k), "monthly", "0.6"))
    for k in WORK_ORDER:
        out.append((work_url("es", k), work_url("en", k), "monthly", "0.7"))
    return out


def main():
    n = 0
    for lang in ("es", "en"):
        for k in NOTE_ORDER:
            content, path = build_note(lang, k)
            write(path_to_file(path), content)
            n += 1
        for k in WORK_ORDER:
            content, path = build_work(lang, k)
            write(path_to_file(path), content)
            n += 1
    print("content pages built:", n)


if __name__ == "__main__":
    main()
