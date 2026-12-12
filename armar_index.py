"""Regenera index.html leyendo las carpetas del repo.

Para cargar un análisis nuevo:
  1. dejás el .html dentro de  <año>/<nn>-<circuito>/
  2. corrés:  python3 armar_index.py
  3. commit y push

No hay que tocar index.html a mano: se arma solo con lo que haya en las carpetas.
El nombre del archivo manda el orden y la etiqueta, con este formato:

  cpp-tc-ent2.html        -> CPP · Turismo Carretera · 2do Entrenamiento
  ritmo-tcp-final.html    -> Ritmo · TC Pista · Final
  evolucion-tc.html       -> Evolución · Turismo Carretera

  <tipo>-<categoría>-<sesión>.html
     tipo      : cpp | ritmo | evolucion
     categoría : tc (Turismo Carretera) | tcp (TC Pista) | t4000 (Turismo 4000 Argentino)
     sesión    : ent1 ent2 ent3 clas serie1 serie2 serie3 final  (opcional)

La evolución lleva la sesión HASTA donde llega: evolucion-t4000-ent2.html es la
del 1er al 2do entrenamiento, y así queda ordenada justo detrás del CPP de esa
sesión (entrenamiento, evolución, entrenamiento 2, evolución...).
"""
import html as H
import json
import re
from pathlib import Path

RAIZ = Path(__file__).parent

# Encabezado del sitio. Cambiando estas dos líneas el mismo script sirve para
# cualquier categoría.
TITULO = 'Turismo 4000 Argentino'
SUBTITULO = 'CPP y evolución de parciales, evento por evento'

TIPO = {'cpp': ('CPP', 'Clasificación Por Parciales', '#C8A84B'),
        'ritmo': ('Ritmo', 'Ritmo de carrera vuelta a vuelta', '#2196F3'),
        'evolucion': ('Evolución', 'Cómo evolucionaron los parciales', '#16A34A')}
CAT = {'tc': 'Turismo Carretera', 'tcp': 'TC Pista', 't4000': 'Turismo 4000 Argentino'}
SESION = {'ent1': '1er Entrenamiento', 'ent2': '2do Entrenamiento', 'ent3': '3er Entrenamiento',
          'clas': 'Clasificación', 'serie1': '1ra Serie', 'serie2': '2da Serie',
          'serie3': '3ra Serie', 'final': 'Final'}
ORDEN_SES = list(SESION) + ['']
ORDEN_TIPO = list(TIPO)


def leer(p):
    """Datos del análisis: del nombre del archivo y del encabezado del HTML."""
    m = re.match(r'^(cpp|ritmo|evolucion)-(tc|tcp|t4000)(?:-([a-z0-9]+))?$', p.stem)
    if not m: return None
    tipo, cat, ses = m.group(1), m.group(2), m.group(3) or ''
    txt = p.read_text(encoding='utf-8', errors='ignore')
    sub = re.search(r'class="header-sub">(.*?)</div>', txt)
    sub = re.sub(r'<.*?>', '', sub.group(1)) if sub else ''
    npil = len(set(re.findall(r'"name":\s*"(.*?)"', txt))) or None
    circ = re.search(r'Autódromo\s+([^·<]+)', sub)
    return {'arch': p.name, 'tipo': tipo, 'cat': cat, 'ses': ses, 'sub': sub, 'pilotos': npil,
            'circuito': circ.group(1).strip() if circ else '',
            'orden': (ORDEN_SES.index(ses), ORDEN_TIPO.index(tipo), cat)}


def fechas():
    out = []
    # Si los análisis están sueltos en la raíz (sin carpeta de fecha todavía),
    # igual se arma el índice con ellos.
    sueltos = [a for a in (leer(p) for p in sorted(RAIZ.glob('*.html'))) if a]
    if sueltos:
        sueltos.sort(key=lambda a: a['orden'])
        nombre = next((a['circuito'] for a in sueltos if a['circuito']), '') or 'Entrenamientos'
        out.append({'anio': '', 'carpeta': '.', 'nro': '', 'nombre': nombre, 'analisis': sueltos})
    for anio in sorted([d for d in RAIZ.iterdir() if d.is_dir() and re.fullmatch(r'20\d\d', d.name)],
                       reverse=True):
        for f in sorted([d for d in anio.iterdir() if d.is_dir()],
                        key=lambda d: int(re.match(r'(\d+)', d.name).group(1)) if re.match(r'\d', d.name) else 0,
                        reverse=True):
            an = [a for a in (leer(p) for p in sorted(f.glob('*.html'))) if a]
            if not an: continue
            an.sort(key=lambda a: a['orden'])
            m = re.match(r'(\d+)-(.+)', f.name)
            # el nombre lindo del autódromo sale del propio análisis (con acentos);
            # si no está, se arma con el nombre de la carpeta
            nombre = next((a['circuito'] for a in an if a['circuito']), '')
            if not nombre: nombre = m.group(2).replace('-', ' ').title() if m else f.name
            out.append({'anio': anio.name, 'carpeta': f'{anio.name}/{f.name}',
                        'nro': m.group(1) if m else '', 'nombre': nombre, 'analisis': an})
    return out


def b64(n):
    p = RAIZ / n
    return p.read_text().strip() if p.exists() else ''

LOGO_PV = b64('logo.txt')     # Pedro Viglietti
LOGO_AMS = b64('ams.txt')     # Azar Motorsports

CSS = '''*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{color-scheme:light only}
body{font-family:Arial,Helvetica,sans-serif;background:#EFEFEC;color:#111;font-size:13px;min-height:100vh}
header{background:#0D1B2A;border-bottom:3px solid #C8A84B;padding:10px 14px;display:flex;align-items:center;gap:12px}
.logo-plaque{background:#fff;border-radius:4px;padding:3px 6px;display:flex;align-items:center}
.logo-plaque img{height:24px;width:auto;display:block}
.header-title{font:700 16px Arial;color:#fff;letter-spacing:.02em}
.header-title em{color:#C8A84B;font-style:normal}
.header-sub{font:400 10.5px Arial;color:#9FB0C4;margin-top:2px}
.hint{background:#13263a;color:#C8D4E0;font-size:11px;padding:6px 14px;border-bottom:1px solid #24364c}
.hint b{color:#C8A84B}
main{max-width:1100px;margin:0 auto;padding:16px 14px 40px}
.fecha{margin-bottom:22px}
.fecha-head{display:flex;align-items:baseline;gap:10px;border-bottom:2px solid #0D1B2A;padding-bottom:5px;margin-bottom:10px}
.fecha-nro{font:700 11px Arial;background:#0D1B2A;color:#C8A84B;border-radius:4px;padding:3px 8px}
.fecha-nombre{font:700 17px Arial;color:#0D1B2A}
.fecha-sub{font:400 11px Arial;color:#777;margin-left:auto;text-align:right}
.tarjetas{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:9px}
a.t{display:block;background:#fff;border-radius:6px;border-top:4px solid var(--c);padding:9px 11px;
    box-shadow:0 1px 3px rgba(0,0,0,.09);text-decoration:none;color:inherit;transition:transform .08s,box-shadow .08s}
a.t:hover{transform:translateY(-2px);box-shadow:0 4px 12px rgba(0,0,0,.16)}
.t-tipo{font:700 10px Arial;color:var(--c);text-transform:uppercase;letter-spacing:.06em}
.t-ses{font:700 14.5px Arial;color:#0D1B2A;margin:2px 0 1px}
.t-cat{font:700 10.5px Arial;color:#555}
.t-pie{font:400 10px Arial;color:#999;margin-top:5px;border-top:1px solid #eee;padding-top:4px}
footer{text-align:center;font:400 10.5px Arial;color:#999;padding:14px}
.vacio{background:#fff;border-radius:6px;padding:18px;text-align:center;color:#888}
@media(max-width:560px){.fecha-sub{display:none}main{padding:12px 10px 30px}}'''


def armar():
    fs = fechas()
    cuerpo = []
    for f in fs:
        tarj = []
        for a in f['analisis']:
            nom, desc, col = TIPO[a['tipo']]
            pie = f"{a['pilotos']} pilotos" if a['pilotos'] else desc
            tarj.append(
                f'<a class="t" href="{(H.escape(f["carpeta"]) + "/") if f["carpeta"] != "." else ""}{H.escape(a["arch"])}" style="--c:{col}">'
                f'<div class="t-tipo">{nom}</div>'
                f'<div class="t-ses">{H.escape(SESION.get(a["ses"], "Fin de semana"))}</div>'
                f'<div class="t-cat">{H.escape(CAT[a["cat"]])}</div>'
                f'<div class="t-pie">{H.escape(pie)}</div></a>')
        sub = f['analisis'][0]['sub']
        cuerpo.append(
            f'<section class="fecha"><div class="fecha-head">'
            + (f'<span class="fecha-nro">Fecha {H.escape(f["nro"])}</span>' if f["nro"] else '') +
            f'<span class="fecha-nombre">{H.escape(f["nombre"])}</span>'
            f'<span class="fecha-sub">{H.escape(sub)}</span></div>'
            f'<div class="tarjetas">{"".join(tarj)}</div></section>')
    if not cuerpo:
        cuerpo = ['<div class="vacio">Todavía no hay análisis cargados.</div>']
    logo = ''.join(f'<div class="logo-plaque"><img src="data:image/png;base64,{b}" alt=""></div>'
                   for b in (LOGO_AMS, LOGO_PV) if b)
    doc = ('<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8">'
           '<meta name="viewport" content="width=device-width,initial-scale=1.0">'
           '<meta name="color-scheme" content="light">'
           f'<title>{TITULO} · Análisis de tiempos</title>'
           f'<style>{CSS}</style></head><body>'
           f'<header>{logo}<div><div class="header-title">{TITULO.upper()} &nbsp;·&nbsp; '
           '<em>Análisis de tiempos</em></div>'
           f'<div class="header-sub">{SUBTITULO}</div>'
           '</div></header>'
           '<div class="hint"><b>Tocá un análisis para abrirlo.</b> Cada uno es interactivo: '
           'elegís pilotos, les ponés color y lo podés imprimir en una hoja.</div>'
           f'<main>{"".join(cuerpo)}</main>'
           '<footer>Análisis de tiempos · Pedro Viglietti</footer>'
           '</body></html>')
    (RAIZ / 'index.html').write_text(doc, encoding='utf-8')
    n = sum(len(f['analisis']) for f in fs)
    print(f'index.html listo · {len(fs)} fecha(s) · {n} análisis')
    for f in fs:
        print(f'  Fecha {f["nro"]} {f["nombre"]}: ' +
              ', '.join(f'{TIPO[a["tipo"]][0]} {CAT[a["cat"]]} {SESION.get(a["ses"], "")}'.strip()
                        for a in f['analisis']))


if __name__ == '__main__':
    armar()
