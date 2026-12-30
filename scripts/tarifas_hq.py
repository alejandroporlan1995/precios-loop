"""Convierte lo leído del Calendario de Tarifas de HQ (tipo de tarifa "RATES WEB") en app/tarifas.json.

Uso (desde la raíz del repo):
  python3 scripts/tarifas_hq.py ARCHIVO_LEIDO.txt AAAA-MM-DD

ARCHIVO_LEIDO.txt: una línea por clase, tal como la devuelve el extractor de LUNES.md:
  Economy Sedan :: 01-01 a 01-04 21.9 / 36.5 | 01-05 11.81 / 19.69 | ...
  (fecha o rango MM-DD, después "tarifa 22+ días / tarifa 1-7 días" por día, sin impuestos)
"""
import json, re, sys
src, fecha = sys.argv[1], sys.argv[2]
AN = 2027
MAP = {'Economy Sedan': 'economico', 'Large Sedan': 'grande', 'Standard SUV': 'suv', 'Full Size SUV': 'suv_grande',
       'Large SUV': 'suv_grande', 'Minivan': 'van', 'Convertible': 'premium'}
ORD = ['Economy Sedan', 'Large Sedan', 'Standard SUV', 'Large SUV', 'Full Size SUV', 'Minivan', 'Convertible']
C, hasta = {}, ''
for l in open(src, encoding='utf-8'):
    if '::' not in l: continue
    n, r = [x.strip() for x in l.split('::', 1)]
    R = []
    for seg in r.split('|'):
        m = re.match(r'\s*(\d\d-\d\d)(?: a (\d\d-\d\d))? ([\d.]+) / ([\d.]+)', seg)
        if not m: continue
        a, b = f'{AN}-{m[1]}', f'{AN}-{m[2] or m[1]}'
        R.append([a, b, round(float(m[4]), 2), round(float(m[3]), 2)])
        hasta = max(hasta, b)
    C[n] = {'n': n, 'k': MAP.get(n), 'r': R}
out = {'updated': fecha, 'hasta': hasta, 'fuente': 'Calendario de tarifas de HQ Rentals, tipo "RATES WEB"',
       'nota': 'Tarifa por día de tu web, sin impuestos, como la ve el cliente. "1 a 7 días" es la de alquileres cortos y "22 días o más" la más baja de la escala. Ya incluye el ajuste automático por ocupación que tenga cargado HQ el día de la lectura.',
       'clases': [C[n] for n in ORD if n in C] + [v for k, v in C.items() if k not in ORD]}
json.dump(out, open('app/tarifas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(out['clases']), 'clases hasta', hasta)
