# FHI Ingeniería y Construcción — Sitio web corporativo

Sitio estático bilingüe (ES/EN), publicado en Vercel (https://www.fhi.cl).
Stack: HTML5 · CSS3 · JavaScript vanilla · imágenes WebP. No requiere npm ni build en producción:
el HTML que está en el repositorio es lo que se publica.

## Estructura

```
/
├── index.html              → Redirección a /es/ o /en/
├── vercel.json             → URLs limpias, redirección fhi.cl → www, cabeceras de seguridad (CSP, etc.)
├── robots.txt · sitemap.xml · 404.html
├── es/                     → Español
│   ├── servicios/          → Hub + 5 páginas independientes por servicio
│   ├── proyectos/          → Tipologías de obra + 4 páginas por tipo de obra
│   └── publicaciones/      → Notas técnicas (4 artículos indexables, con fecha)
├── en/                     → Inglés (equivalente: services/, projects/, insights/)
├── _build/                 → Generadores y chequeos (fuente de verdad del contenido)
├── .github/workflows/      → CI: check-site.yml
└── assets/                 → css/, js/, img/ (.webp + variantes -800), logo/
```

## Flujo de trabajo

La fuente de verdad del contenido son los scripts de `_build/`. **No edite a mano el HTML generado**
(se sobrescribe). Después de cambiar un script:

```bash
python3 _build/build_all.py      # regenera todo en el orden correcto y corre los chequeos
python3 _build/build_all.py --no-check   # solo regenerar
python3 _build/check_site.py     # solo chequear
```

| Script | Qué genera / contiene |
|--------|-----------------------|
| `services_content.py` | Textos ES/EN de servicios, hub, textos del home |
| `build_home.py` | Home y Nosotros/About |
| `build_services.py` | Hub y 5 servicios, `sitemap.xml`, 404, selects de contacto |
| `build_content.py` | Notas técnicas (publicaciones) y páginas por tipo de obra |
| `build_pages.py` | Proyectos, Publicaciones (listado), Sostenibilidad, Empleo, Contacto, Portal |
| `seo_sitewide.py` | Normalización global e idempotente: URLs limpias, canonical/hreflang, títulos, metadatos sociales, footer, imágenes (`loading`, `decoding`, `srcset`) |
| `check_site.py` | Control de calidad (ver abajo) |
| `serve.py` | Servidor local con el mismo comportamiento que Vercel (incluye cabeceras y CSP) |

Para agregar un servicio: añadir su bloque en `SERVICES` y su clave en `ORDER` (`services_content.py`) y su slug en
`FOOTER_SERVICES` (`seo_sitewide.py`); luego `build_all.py`.
Para agregar una nota o tipo de obra: `NOTES`/`NOTE_ORDER` o `WORKS`/`WORK_ORDER` en `build_content.py`.

## Chequeos automáticos (`check_site.py` y GitHub Actions)

Se ejecutan en cada push y pull request (`.github/workflows/check-site.yml`):

- Todas las URLs del sitemap y todos los enlaces/recursos internos responden 200.
- Canonical igual a la URL del sitemap; destinos hreflang existen en el sitemap.
- Toda `<img>` tiene `alt`; todo JSON-LD es JSON válido.
- Sin enlaces `tel:` ni términos retirados del sitio (InSAR, GISTM, Maule, Región Metropolitana…).
- Títulos ≤ 70 caracteres y descripciones entre 50 y 165.
- Cabeceras de seguridad presentes (CSP, X-Content-Type-Options, Referrer-Policy).
- El HTML versionado coincide con lo que producen los generadores.

## Vista previa

Local (URLs limpias y cabeceras como en producción):

```bash
python3 _build/serve.py 8080     # http://localhost:8080/es/
```

Vercel: cada rama y pull request genera automáticamente una **preview deployment** con URL propia
(requiere el repositorio conectado al proyecto en Vercel; revise *Settings → Git* y *Deployment Protection*
para decidir si las previews son públicas o requieren login).

## Seguridad

`vercel.json` define `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`
y `Permissions-Policy`. Si se agrega un servicio externo (analítica, mapa, formulario), hay que permitir su
dominio en la CSP; si no, el navegador lo bloqueará (el panel de consola muestra la violación).

## Post-lanzamiento (acciones manuales, no automatizables desde el repo)

- [ ] **Google Search Console**: verificar la propiedad de dominio `fhi.cl` (registro DNS TXT) y enviar
      `https://www.fhi.cl/sitemap.xml`. Revisar cobertura de las ~50 URLs y hreflang ES/EN.
- [ ] **Google Business Profile**: crear/reclamar la ficha de FHI (categoría de servicios de ingeniería,
      área de servicio "Chile", enlace a `https://www.fhi.cl/es/`) para aparecer en búsquedas locales.
- [ ] Bing Webmaster Tools: importar la propiedad desde Search Console.
- [ ] Probar el formulario de contacto de extremo a extremo.
- [ ] Vercel: confirmar que las preview deployments por rama están activas.

## Paleta y tipografía

| Token | Valor |
|-------|-------|
| Negro | `#0A0A0A` |
| Naranja FHI | `#F58220` (fondos y texto sobre negro) |
| Naranja texto sobre claro | `#B45309` (contraste AA 5:1; el naranja de marca sobre blanco da solo 2.6:1) |
| Blanco | `#FFFFFF` |
| Gris claro | `#F5F5F5` |
| Gris medio | `#6B6B6B` |
| Gris línea | `#E0E0E0` |
| Títulos | Montserrat Bold/ExtraBold |
| Cuerpo | Inter Regular/Medium |

Los botones primarios usan texto negro sobre naranja (7.6:1); el texto blanco sobre ese naranja no cumple AA.

## Notas de contenido

- Los proyectos y notas se presentan como tipologías de trabajo sin nombrar clientes (confidencialidad).
- Las cifras y capacidades se limitan a lo que FHI puede respaldar; no se publican datos de trayectoria ajenos.
- El portal de clientes es una interfaz de ejemplo (sin autenticación real).

## Decisiones de arquitectura

Se evaluó migrar a un generador estático (Astro/Eleventy). Por ahora se mantiene el enfoque actual con un único
punto de entrada (`build_all.py`) y CI que impide que el HTML quede desactualizado; la migración sigue siendo
viable si el sitio crece (más idiomas, blog frecuente).
