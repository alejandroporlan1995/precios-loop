"""Agrega la búsqueda del día a data.json.

Uso:
  python3 scripts/add_snapshot.py FECHA RETIRO DEVOLUCION kayak_aeropuerto.txt "resumen" [--centro kayak_centro.txt] [--directo directo.json]

- kayak_*.txt: el texto que devuelve scripts/kayak_extract.js (precios TOTALES del alquiler).
- directo.json: {"Nombre": {"cats": {"economico": precio_por_dia, ...}, "note": "...", "centro": "...", "incl": {"impuestos": true/false, "seguro": true/false, "peajes": true/false}}, ...}
  con los precios por día cotizados en la web propia de cada rentadora. "Loop Rent a Car" actualiza las tarifas de Loop.
Las notas de rentadoras que hoy no se cotizaron en su web se copian de la búsqueda anterior, marcadas como "(dato anterior)".
"""
import json, sys
from datetime import date

args = sys.argv[1:]
opt = {}
for flag in ("--centro", "--directo"):
    if flag in args:
        i = args.index(flag); opt[flag] = args[i + 1]; del args[i:i + 2]
fecha, desde, hasta, archivo, resumen = args[:5]
dias = (date.fromisoformat(hasta) - date.fromisoformat(desde)).days
K = ['economico', 'compacto', 'intermedio', 'grande', 'suv', 'suv_grande', 'van', 'premium']
NOMBRES = {"MEXRENTACAR": "Mex Rent A Car", "GREEN MOTION": "Green Motion", "ADDCAR RENTAL": "AddCar", "SURPRICE CAR RENTAL": "Surprice", "DRIVUS": "Drivus", "Enterprise Rent-A-Car": "Enterprise", "drive365": "Drive365", "Autounion Car Rental": "Autounion", "Routes Car & Truck Rentals": "Routes", "CarWiz": "Carwiz", "Sixt": "SIXT", "Right Cars": "RightCars"}
EXCLUIR = {"Turo", "DISCOUNT.QUEBEC", "HDC Rent A Car", "HDC Rent a Car", "HDC RENT A CAR"}
GRANDES = {"Alamo", "Enterprise", "National", "Avis", "Budget", "Payless", "Hertz", "Dollar", "Thrifty", "SIXT", "Europcar"}

data = json.load(open('data.json', encoding='utf-8'))
anterior = data['snaps'][-1] if data['snaps'] else {}
ratings = {a['name']: a.get('rating') for s in data['snaps'] for a in s['agencies'] if a.get('rating')}


def leer_kayak(path):
    if path == '-':
        return []
    txt = open(path, encoding='utf-8').read().split('###', 1)[-1]
    out = []
    for part in txt.split(' ; '):
        if ':' not in part:
            continue
        n, v = part.rsplit(':', 1); n = n.strip()
        if n in EXCLUIR or n.upper().startswith('HDC'):
            continue
        n = NOMBRES.get(n, n)
        cats = {k: round(int(x) / dias, 2) for k, x in zip(K, v.strip().split(',')) if x.strip()}
        if cats:
            out.append({"name": n, "type": "Grande" if n in GRANDES else "Local", "rating": ratings.get(n), "cats": cats})
    return out


def minimos(ags, campo=lambda a: a['cats']):
    m, w = {}, {}
    for k in K:
        c = [a for a in ags if k in (campo(a) or {})]
        if c:
            b = min(c, key=lambda a: campo(a)[k]); m[k] = campo(b)[k]; w[k] = b['name']
    return m, w


ag = leer_kayak(archivo)
by = {a['name']: a for a in ag}
directo = json.load(open(opt['--directo'], encoding='utf-8')) if '--directo' in opt else {}
loop = directo.pop('Loop Rent a Car', None)
if loop and loop.get('incl') is not None:
    data.setdefault('cfg', {})['loopIncl'] = loop['incl']
if loop and loop.get('cats'):
    data.setdefault('cfg', {})['loopPrices'] = loop['cats']
    if loop.get('note'):
        data['cfg']['loopNote'] = loop['note']
for n, r in directo.items():
    if n in EXCLUIR or n.upper().startswith('HDC'):
        continue
    a = by.get(n) or by.setdefault(n, {"name": n, "type": "Grande" if n in GRANDES else "Local", "rating": ratings.get(n), "cats": {}})
    if a not in ag:
        ag.append(a)
    a['direct'] = {"cats": r.get('cats', {}), "note": r.get('note', ''), "centro": r.get('centro', ''), "incl": r.get('incl', {})}
# notas de rentadoras no cotizadas hoy en su web: se arrastran sin precio
for o in anterior.get('agencies', []):
    if o.get('direct') and o['name'] not in directo and not o['name'].upper().startswith('HDC'):
        a = by.get(o['name'])
        if a is None:
            a = {"name": o['name'], "type": o.get('type', 'Local'), "rating": o.get('rating'), "cats": {}}
            ag.append(a); by[a['name']] = a
        a['direct'] = {"cats": {}, "note": "(dato anterior, hoy no se cotizó su web) " + o['direct'].get('note', ''), "centro": o['direct'].get('centro', ''), "incl": o['direct'].get('incl', {})}

# valoraciones de Google: se arrastran de la búsqueda anterior (se actualizan a mano o con --google)
gprev = {a['name']: a.get('google') for a in anterior.get('agencies', []) if a.get('google')}
for a in ag:
    if a['name'] in gprev and not a.get('google'):
        a['google'] = gprev[a['name']]
cmin, cwho = minimos(ag)
dmin, dwho = minimos([a for a in ag if a.get('direct')], lambda a: a['direct']['cats'])
snap = {"date": fecha, "search": {"location": "Aeropuerto de Miami (MIA)", "from": desde, "to": hasta, "days": dias, "time": "10:00"},
        "source": "KAYAK (búsqueda real con fechas)", "priceNote": f"Precio por día = precio total del alquiler de {dias} días ÷ {dias}.",
        "agencies": ag, "categoryMin": cmin, "categoryWho": cwho, "categoryMinDirect": dmin, "categoryWhoDirect": dwho,
        "directSearch": {"note": "Cotización en la web propia de cada rentadora con las mismas fechas. Cada web informa el precio a su manera (con o sin impuestos y seguros): mirá el comentario.", "count": len(directo)},
        "summary": resumen,
        "estimate": anterior.get('estimate'), "kayakIncl": anterior.get('kayakIncl', {"impuestos": True})}
if '--centro' in opt:
    c = leer_kayak(opt['--centro'])
    for a in c:
        a['type'] = 'Grande' if a['name'] in GRANDES else a['type']
    gc = {a['name']: a.get('google') for a in anterior.get('centro', {}).get('agencies', []) if a.get('google')}
    for a in c:
        if a['name'] in gc:
            a['google'] = gc[a['name']]
    m, w = minimos(c)
    snap['centro'] = {"source": "KAYAK (sucursales a menos de 2 millas del centro, sin aeropuerto)", "note": "Sucursales del centro de Miami (Downtown/Brickell).", "agencies": c, "categoryMin": m, "categoryWho": w}
elif anterior.get('centro'):
    snap['centro'] = dict(anterior['centro'], note="(dato anterior, hoy no se buscó el centro) " + anterior['centro'].get('note', ''))
data['snaps'] = [s for s in data['snaps'] if s['date'] != fecha] + [snap]
data['snaps'].sort(key=lambda s: s['date'])
json.dump(data, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(ag), 'agencias;', cmin)
