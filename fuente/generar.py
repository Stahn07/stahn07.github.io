#!/usr/bin/env python3
"""Crea index.html y juegos/*.html a partir de sitio.toml y juegos/*.toml.

El tamaño y la huella de cada parche se calculan con los .zip que haya en zips/
y se guardan en huellas.json, así que la web se puede regenerar sin tenerlos delante.
Las capturas se cogen solas de img/capturas/<juego>/.
"""
import datetime, hashlib, html, json, re, tomllib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
AQUI = RAIZ / "fuente"
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()

def lee(p): return tomllib.loads(p.read_text("utf-8"))
def esc(s): return html.escape(str(s))
def rico(s):
    """Texto con `código` y [enlaces](https://…)."""
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
def lista(xs, clase=""): return f'<ul class="{clase}">' + "".join(f"<li>{rico(x)}</li>" for x in xs) + "</ul>"
def miles(n): return f"{n:,}".replace(",", ".")
def fecha(f):
    d = datetime.date.fromisoformat(f)
    return f'<time datetime="{f}">{d.day} de {MESES[d.month-1]} de {d.year}</time>'
def nombre_version(v): return f"Versión {v}" if "/" not in v else f"Versión del {v}"
def nombre_cambio(x): return x.get("nombre") or nombre_version(x["version"])

sitio = lee(AQUI / "sitio.toml")
juegos = [{"id": i, **lee(AQUI / "juegos" / f"{i}.toml")} for i in sitio["juegos"]]
# Orden en la web: por la fecha de la primera versión publicada, el más nuevo delante. Actualizar un juego no lo mueve.
juegos.sort(key=lambda j: min((x["fecha"], x.get("hora", "")) for x in j["versiones"]), reverse=True)
usuario = sitio["usuario"].strip()
WEB = f"https://{usuario.lower()}.github.io" if usuario else ""
REPO = f"https://github.com/{usuario}/{usuario.lower()}.github.io" if usuario else ""

f_huellas = AQUI / "huellas.json"
huellas = json.loads(f_huellas.read_text()) if f_huellas.exists() else {}
for j in juegos:
    z = RAIZ / "zips" / j["archivo"]
    if z.exists():
        with z.open("rb") as f:
            huellas[j["archivo"]] = {"bytes": z.stat().st_size, "sha256": hashlib.file_digest(f, "sha256").hexdigest()}
    if j["archivo"] not in huellas:
        raise SystemExit(f"Falta zips/{j['archivo']}: hace falta una vez para calcular su tamaño y su huella.")
    j |= huellas[j["archivo"]]
    for x in (d for e in j.get("extras", []) for d in e["descargas"]):
        z = RAIZ / "zips" / x["archivo"]
        if z.exists():
            with z.open("rb") as f:
                huellas[x["archivo"]] = {"bytes": z.stat().st_size, "sha256": hashlib.file_digest(f, "sha256").hexdigest()}
        x |= huellas[x["archivo"]]
    # Las descargas opcionales tienen sus propias versiones, que también salen en las novedades de la portada.
    j["cambios"] = sorted(j["versiones"] + [{**y, "nombre": e["nombre"]} for e in j.get("extras", []) for y in e["versiones"]], key=lambda y: (y["fecha"], y.get("hora", "")), reverse=True)
    oficial = RAIZ / "img" / "juegos" / f"{j['id']}.webp"
    j["img"] = f"img/juegos/{j['id']}.webp" if oficial.exists() else f"img/portadas/{j['id']}.svg"
    arte = f"img/arte/{j['id']}.webp"
    j["arte"] = arte if (RAIZ / arte).exists() else j["img"]
    j["mb"] = f"{round(j['bytes'] / 1e6)} MB"
f_huellas.write_text(json.dumps(huellas, indent=1) + "\n")

def v(ruta):
    """Ruta con una marca del contenido, para que el navegador no use una copia vieja."""
    return f"{ruta}?v={hashlib.sha256((RAIZ / ruta).read_bytes()).hexdigest()[:8]}"

def pagina(titulo, desc, cuerpo, base="", ruta="", imagen="portada.jpg", estilo=""):
    og = f'<meta property="og:url" content="{WEB}/{ruta}"><link rel="canonical" href="{WEB}/{ruta}"><meta property="og:image" content="{WEB}/img/{imagen}"><meta name="twitter:card" content="summary_large_image">' if WEB else ""
    errores = f'<a href="{REPO}/issues">Avisar de un error</a>' if REPO else ""
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark"><meta name="theme-color" content="#000000">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:type" content="website"><meta property="og:locale" content="es_ES"><meta property="og:title" content="{esc(titulo)}"><meta property="og:description" content="{esc(desc)}">{og}
<link rel="icon" href="{base}img/icono.svg" type="image/svg+xml">
<link rel="stylesheet" href="{base}letras/letras.css">
<link rel="stylesheet" href="{base}{v("estilo.css")}">
</head>
<body{f' style="{estilo}"' if estilo else ""}>
<a class="saltar" href="#contenido">Saltar al contenido</a>
<header class="barra banda">
<a class="marca" href="{base}index.html"><img src="{base}img/icono.svg" alt="" width="34" height="34">{esc(sitio["nombre"])}<span> · traducciones</span></a>
<nav aria-label="Principal"><a href="{base}index.html#traducciones">Juegos</a><a href="{base}index.html#instalar">Instalar</a><a href="{base}index.html#preguntas">Preguntas</a></nav>
</header>
<main id="contenido">
{cuerpo}
</main>
<footer class="pie banda">
<p>Traducciones de fans, gratuitas y sin relación con los estudios ni las distribuidoras. Los juegos, sus imágenes y sus marcas son de sus dueños: {esc("; ".join(j["titulo"] + ", " + j["derechos"] for j in juegos))}.</p>
<p class="pie-enlaces">{errores}<a href="{base}index.html">Todas las traducciones</a></p>
</footer>
</body>
</html>
"""

def boton(j):
    if not REPO:
        return f'<span class="boton apagado">Descarga pendiente de publicar</span>'
    if j.get("enlace"):  # descarga alojada fuera de GitHub
        return f'<a class="boton" href="{esc(j["enlace"])}" rel="noreferrer">Descargar el parche ({j["mb"]})</a>'
    return f'<a class="boton" href="{REPO}/releases/download/{j["etiqueta"]}/{j["archivo"]}">Descargar el parche ({j["mb"]})</a>'

# --- Portada ---------------------------------------------------------------------
carteles = "".join(f"""<a class="cartel" href="juegos/{j['id']}.html" style="--c:{j['color']}">
<img src="{v(j['img'])}" alt="" style="object-position:{j['encuadre']}">
<span class="cartel-txt"><b>{esc(j['titulo'])}</b><span>{esc(' · '.join(j['plataformas']))}</span><span class="cartel-estado">{esc(j['corto'])}</span></span></a>""" for j in juegos)
# Novedades: cada juego sale una sola vez, ordenado por su último cambio. El más reciente va en grande;
# los demás, en una línea que se abre con todos sus cambios, del más nuevo al más antiguo.
def cuando(x): return f"""<span class="cuando">{esc(nombre_cambio(x)) + ' · ' if '/' not in x['version'] else ''}{fecha(x['fecha'])}</span>"""
def lista_cambios(xs): return '<ul>' + "".join(f"<li>{cuando(x)}<p>{rico(x['cambios'])}</p></li>" for x in xs) + '</ul>'
ultima, *demas = sorted(juegos, key=lambda j: (j["cambios"][0]["fecha"], j["cambios"][0].get("hora", "")), reverse=True)
x, *previos = ultima["cambios"]
novedades = f"""<li class="ultima"><a href="juegos/{ultima['id']}.html"><img src="{v(ultima['arte'])}" alt="" style="object-position:{ultima['encuadre_ficha']}" loading="lazy"><span class="ultima-txt"><b>{esc(ultima['titulo'])}</b>{cuando(x)}<span>{rico(x['cambios'])}</span></span></a>"""
if previos:
    novedades += f"""<details><summary>{'Ver el cambio anterior' if len(previos) == 1 else f'Ver los {len(previos)} cambios anteriores'}</summary>{lista_cambios(previos)}</details>"""
novedades += "</li>" + "".join(f"""<li><details><summary><img src="{v(j['img'])}" alt="" width="48" height="48" loading="lazy"><b>{esc(j['titulo'])}</b>{cuando(j['cambios'][0])}</summary>{lista_cambios(j['cambios'])}<a href="juegos/{j['id']}.html">Ver la ficha de {esc(j['titulo'])}</a></details></li>""" for j in demas)
donde = "".join(f"""<li><a href="juegos/{j['id']}.html#instalar"><b>{esc(j['titulo'])}</b><span>{esc(', '.join(i['donde'] for i in j['instalar']))}</span></a></li>""" for j in juegos)
preguntas = "".join(f"<details><summary>{esc(q['p'])}</summary><p>{rico(q['r'])}</p></details>" for q in sitio["preguntas"])
# Totales de la columna de Novedades: suman lo que pone cada ficha, redondeado hacia abajo.
suma = lambda clave, paso: sum(j[clave] for j in juegos) // paso * paso
palabras = suma("palabras", 1)
QUIJOTE = 383641  # palabras de las dos partes, según el texto del Proyecto Gutenberg
cifras = [
    (f"{palabras // 100000 / 10:.1f}".replace(".", ",") + " millones", f"de palabras en castellano, como leer el Quijote {palabras // QUIJOTE} veces"),
    (miles(suma("lineas", 1000)), f"líneas de texto entre los {len(juegos)} juegos"),
    (miles(suma("imagenes", 100)), "imágenes traducidas: menús, rótulos, carteles y créditos"),
    (miles(suma("subtitulos", 100)), "subtítulos para vídeos, voces de fondo y grabaciones"),
]
cifras = "".join(f"<li><b>{a}</b><span>{esc(b)}</span></li>" for a, b in cifras)
mayor = max(j["palabras"] for j in juegos)
barras = "".join(f"""<li><a href="juegos/{j['id']}.html"><span>{esc(j['titulo'])}</span><span class="valor">{miles(round(j['palabras'], -3))}</span><i style="width:{j['palabras'] / mayor * 100:.1f}%"></i></a></li>""" for j in sorted(juegos, key=lambda j: -j["palabras"]))
portada = f"""<section class="inicio banda">
<div class="titular"><h1>{esc(sitio['titular'])}</h1><p>{esc(sitio['entradilla'])}</p></div>
<div class="carteles" id="traducciones">{carteles}</div>
</section>
<section class="banda dos nuevo">
<h2>Novedades</h2>
<ul class="novedades">{novedades}</ul>
<aside class="cifras"><h3>En total, más de</h3><ul>{cifras}</ul><h3>Palabras por juego</h3><ul class="barras">{barras}</ul></aside>
</section>
<section class="franja" id="instalar"><div class="banda dos">
<div><h2>Cómo se instala</h2><p>Cada parche trae su propio instalador y un <code>LEEME.txt</code>. En general se hace así:</p></div>
<div><ol class="pasos"><li><b>Mira qué versión del juego necesitas.</b> Está en la ficha, en «Qué necesitas».</li><li><b>Descarga el .zip y extráelo entero.</b> No abras el instalador desde dentro del .zip.</li><li><b>Ejecuta el instalador de tu sistema.</b> Si tu juego no es de la versión esperada, se para sin modificar los archivos originales.</li></ol>
<ul class="guias">{donde}</ul></div>
</div></section>
<section class="banda dos" id="preguntas"><h2>Preguntas</h2><div class="preguntas">{preguntas}</div></section>"""
(RAIZ / "index.html").write_text(pagina(f"{sitio['nombre']} · Traducciones de juegos al castellano", sitio["entradilla"], portada), "utf-8")

# --- Fichas ----------------------------------------------------------------------
for j in juegos:
    c = RAIZ / "img" / "capturas" / j["id"]
    fotos = sorted(p for p in c.glob("*") if p.suffix.lower() in (".webp", ".png", ".jpg", ".jpeg", ".avif")) if c.is_dir() else []
    capturas = f'<section class="banda"><h2>Capturas</h2><div class="capturas">' + "".join(f'<a href="../img/capturas/{j["id"]}/{esc(p.name)}"><img src="../img/capturas/{j["id"]}/{esc(p.name)}" alt="{esc(j["titulo"])} en castellano, captura {n}" loading="lazy"></a>' for n, p in enumerate(fotos, 1)) + "</div></section>" if fotos else ""
    actual = j["versiones"][0]
    datos = [("Plataforma", ", ".join(j["plataformas"])), ("Versión", actual["version"]), ("Líneas traducidas", miles(j["lineas"])), ("Género", j["genero"]), ("Estudio", j["estudio"])]
    instalar = "".join(f"<div><h3>{esc(i['donde'])}</h3><ol class='pasos'>" + "".join(f"<li>{rico(p)}</li>" for p in i["pasos"]) + "</ol></div>" for i in j["instalar"])
    pend = f'<div><h2>Qué no está en castellano</h2>{lista(j["pendiente"], "no")}</div>' if j["pendiente"] else ""
    origen = f'<section class="banda pareja"><div><h2>Traducido del japonés</h2>{lista(j["del_japones"])}</div><div><h2>Traducido del inglés</h2>{lista(j["del_ingles"])}</div></section>\n' if j.get("del_japones") and j.get("del_ingles") else ""
    avisos = f"<h3>Ten en cuenta</h3>{lista(j['avisos'])}" if j["avisos"] else ""
    apoyo = f'<aside class="apoyo"><h2>Apoya a sus creadores</h2><p>{esc(j["apoyo"])}</p></aside>' if j.get("apoyo") else ""
    creditos = f"<h2>Créditos</h2><p>{rico(j['creditos'])}</p>" if j.get("creditos") else ""
    extras = "".join(f"""<section class="banda extra" id="{x['id']}"><h2>{esc(x['titulo'])}</h2><div class="pareja"><div>{"".join(f"<p>{rico(p)}</p>" for p in x['texto'])}</div><div><h3>Cómo se usa</h3>{lista(x['uso'])}</div></div>
<div class="sistemas">{"".join(f"""<div><h3>{esc(d['donde'])}</h3><p class="acciones"><a class="boton" href="{REPO}/releases/download/{d['etiqueta']}/{d['archivo']}">Descargar para {esc(d['donde'])} ({round(d['bytes'] / 1e6)} MB)</a></p><ol class="pasos">{"".join(f"<li>{rico(p)}</li>" for p in d['pasos'])}</ol><p class="nota">{rico(d['nota'])}</p><p class="nota">Huella SHA-256:<br><code class="huella">{d['sha256']}</code></p></div>""" for d in x['descargas'])}</div><p class="nota">{rico(x['nota'])}</p></section>
""" for x in j.get("extras", []))
    versiones = "".join(f"<li><b>{esc(nombre_cambio(x))}</b><span>{fecha(x['fecha']) + '. ' if '/' not in x['version'] else ''}{rico(x['cambios'])}</span></li>" for x in j["cambios"])
    cuerpo = f"""<section class="ficha-cab"><img src="../{v(j['arte'])}" alt="Ilustración oficial de {esc(j['titulo'])}" style="object-position:{j['encuadre_ficha']};--movil:{j.get('encuadre_movil', j['encuadre_ficha'])}">
<div class="ficha-txt"><h1>{esc(j['titulo'])}</h1>{f"<p class='sub'>{esc(j['subtitulo'])}</p>" if j['subtitulo'] else ""}<p>{esc(j['resumen'])}</p>
<p class="acciones">{boton(j)}<a class="boton claro" href="#instalar">Cómo se instala</a>{"".join(f'<a class="boton claro" href="#{x["id"]}">{esc(x["corto"])}</a>' for x in j.get("extras", []))}</p><p class="nota">{rico(j.get('nota', 'El parche no incluye el juego.'))}</p></div></section>
<dl class="datos banda">{"".join(f"<div><dt>{a}</dt><dd>{esc(b)}</dd></div>" for a, b in datos)}</dl>
<section class="banda sinopsis"><figure class="portada"><img class="luz" src="../{v(j['img'])}" alt="" aria-hidden="true"><img src="../{v(j['img'])}" alt="Portada oficial de {esc(j['titulo'])}"></figure><div><h2>De qué va</h2>{"".join(f"<p>{rico(p)}</p>" for p in j['descripcion'])}</div></section>
<section class="banda pareja"><div><h2>Qué está en castellano</h2>{lista(j['traducido'], 'si')}</div>{pend}</section>
{origen}{capturas}
<section class="franja" id="instalar"><div class="banda">{apoyo}<div class="pareja necesitas"><div><h2>Qué necesitas</h2>{lista(j['necesitas'])}</div><div><h2>Cómo quitarlo</h2><p>{rico(j['quitar'])}</p></div></div>
<h2>Instalación</h2><div class="sistemas">{instalar}</div></div></section>
{extras}<section class="banda pareja"><div><h2>Qué se ha probado</h2>{lista(j['probado'], 'si')}{avisos}</div><div><h2>Qué falta por probar</h2>{lista(j['sin_probar'], 'no')}</div></section>
<section class="banda pareja"><div><h2>Versiones</h2><ul class="versiones">{versiones}</ul>{creditos}</div>
<div><h2>Comprobar la descarga</h2><p><b>{esc(j['archivo'])}</b><br>{j['mb']} ({miles(j['bytes'])} bytes)</p><p>Huella SHA-256:<br><code class="huella">{j['sha256']}</code></p></div></section>"""
    (RAIZ / "juegos" / f"{j['id']}.html").write_text(pagina(f"{j['titulo']} en castellano · {sitio['nombre']}", j["resumen"], cuerpo, "../", f"juegos/{j['id']}.html", f"compartir-{j['id']}.jpg", f"--c:{j['color']}"), "utf-8")
print("Web generada:", RAIZ / "index.html", "" if usuario else "(sin usuario de GitHub: descargas pendientes)")
