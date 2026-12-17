"""Guarda en el calendario (data.json -> "calendar") una búsqueda para una fecha de retiro.

Uso (desde la raíz del repositorio):
  python3 scripts/add_calendar.py FECHA_BUSQUEDA RETIRO DEVOLUCION kayak.txt [--centro centro.txt] [--directo directo.json] [--resumen "texto"]

- FECHA_BUSQUEDA: el día en que se hizo la búsqueda (AAAA-MM-DD, hora de Buenos Aires).
- RETIRO / DEVOLUCION: fechas del alquiler (AAAA-MM-DD, 10:00). Ej.: 2027-01-05 2027-01-06.
- kayak.txt: salida de scripts/kayak_extract.js (precios TOTALES del alquiler). Usá "-" si no hay KAYAK.
- directo.json: mismo formato que en add_snapshot.py. "Loop Rent a Car" se guarda como tarifa de Loop de esa fecha.

Cada fecha de retiro tiene una sola entrada con la búsqueda más reciente. Las búsquedas anteriores
de esa misma fecha quedan en "history" (el más barato por categoría y la tarifa de Loop), para ver cómo
fue cambiando el precio de esa quincena a medida que se acerca.
"""
import json, sys
from datetime import date

args = sys.argv[1:]
opt = {}
for flag in ("--centro", "--directo", "--resumen"):
    if flag in args:
        i = args.index(flag); opt[flag] = args[i + 1]; del args[i:i + 2]
if len(args) < 4:
    sys.exit(__doc__)
fecha, desde, hasta, archivo = args[:4]
for d in (fecha, desde, hasta):
    date.fromisoformat(d)
dias = (date.fromisoformat(hasta) - date.fromisoformat(desde)).days
if dias < 1:
    sys.exit('La devolución tiene que ser posterior al retiro.')
K = ['economico', 'compacto', 'intermedio', 'grande', 'suv', 'suv_grande', 'van', 'premium']
NOMBRES = {"MEXRENTACAR": "Mex Rent A Car", "GREEN MOTION": "Green Motion", "ADDCAR RENTAL": "AddCar", "SURPRICE CAR RENTAL": "Surprice", "DRIVUS": "Drivus", "Enterprise Rent-A-Car": "Enterprise", "drive365": "Drive365", "Autounion Car Rental": "Autounion", "Routes Car & Truck Rentals": "Routes", "CarWiz": "Carwiz", "Sixt": "SIXT", "Right Cars": "RightCars"}
EXCLUIR = {"Turo", "DISCOUNT.QUEBEC"}
GRANDES = {"Alamo", "Enterprise", "National", "Avis", "Budget", "Payless", "Hertz", "Dollar", "Thrifty", "SIXT", "Europcar"}
hdc = lambda n: n.upper().startswith('HDC')

data = json.load(open('data.json', encoding='utf-8'))
ratings, google = {}, {}
for s in data.get('snaps', []):
    for a in s.get('agencies', []):
        if a.get('rating'): ratings[a['name']] = a['rating']
        if a.get('google'): google[a['name']] = a['google']


def leer_kayak(path):
    if path == '-':
        return []
    txt = open(path, encoding='utf-8').read().split('###', 1)[-1]
    out = []
    for part in txt.split(' ; '):
        if ':' not in part:
            continue
        n, v = part.rsplit(':', 1); n = n.strip()
        if n in EXCLUIR or hdc(n):
            continue
        n = NOMBRES.get(n, n)
        cats = {k: round(int(x) / dias, 2) for k, x in zip(K, v.strip().split(',')) if x.strip()}
        if cats:
            out.append({"name": n, "type": "Grande" if n in GRANDES else "Local", "rating": ratings.get(n), "google": google.get(n), "cats": cats})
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
for n, r in directo.items():
    if n in EXCLUIR or hdc(n):
        continue
    a = by.get(n)
    if a is None:
        a = by[n] = {"name": n, "type": "Grande" if n in GRANDES else "Local", "rating": ratings.get(n), "google": google.get(n), "cats": {}}
        ag.append(a)
    a['direct'] = {"cats": r.get('cats', {}), "note": r.get('note', ''), "centro": r.get('centro', ''), "incl": r.get('incl', {})}

cmin, cwho = minimos(ag)
dmin, dwho = minimos([a for a in ag if a.get('direct')], lambda a: a['direct']['cats'])
entry = {"date": fecha, "search": {"location": "Aeropuerto de Miami (MIA)", "from": desde, "to": hasta, "days": dias, "time": "10:00"},
         "source": "KAYAK" + (" y web de cada rentadora" if directo else ""),
         "priceNote": f"Precio por día = precio total del alquiler de {dias} día{'s' if dias > 1 else ''} ÷ {dias}.",
         "agencies": ag, "categoryMin": cmin, "categoryWho": cwho, "categoryMinDirect": dmin, "categoryWhoDirect": dwho}
if loop:
    entry['loop'] = {"cats": loop.get('cats', {}), "note": loop.get('note', ''), "incl": loop.get('incl', {})}
if opt.get('--resumen'):
    entry['summary'] = opt['--resumen']
if '--centro' in opt:
    c = leer_kayak(opt['--centro'])
    m, w = minimos(c)
    entry['centro'] = {"source": "KAYAK (sucursales a menos de 2 millas del centro, sin aeropuerto)", "agencies": c, "categoryMin": m, "categoryWho": w}

cal = data.setdefault('calendar', [])
old = next((e for e in cal if e['search']['from'] == desde and e['search']['to'] == hasta), None)
hist = []
if old:
    hist = [h for h in old.get('history', []) if h['date'] != fecha]
    if old['date'] != fecha:
        hist.append({"date": old['date'], "categoryMin": old.get('categoryMin', {}), "categoryWho": old.get('categoryWho', {}),
                     "categoryMinDirect": old.get('categoryMinDirect', {}), "loop": (old.get('loop') or {}).get('cats', {})})
    cal.remove(old)
entry['history'] = sorted(hist, key=lambda h: h['date'])
cal.append(entry)
cal.sort(key=lambda e: e['search']['from'])
json.dump(data, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"{desde} → {hasta}: {len(ag)} agencias; más barato {cmin}")
