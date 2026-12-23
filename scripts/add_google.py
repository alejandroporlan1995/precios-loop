"""Actualiza app/reviews.json con una nueva medición de Google Maps.

Uso (desde la raíz del repo): python3 scripts/add_google.py FECHA google.json
google.json: {"Nombre": {"rating": 4.3, "reviews": 1234, "address": "...", "items": ["queja 1", ...], "note": "..."}, ...}
- "rating" y "reviews" agregan un punto al historial (history) de esa rentadora para FECHA (si ya hay uno de esa fecha, lo reemplaza).
- "items" y "note" son opcionales: si vienen, reemplazan el resumen de quejas; si no, queda el anterior.
Los nombres tienen que ser los mismos que ya usa reviews.json (los de data.json; Loop es "Loop Rent a Car").
"""
import json, sys
from datetime import date
fecha, path = sys.argv[1:3]; date.fromisoformat(fecha)
R = json.load(open('app/reviews.json', encoding='utf-8'))
new = json.load(open(path, encoding='utf-8'))
A = R.setdefault('agencies', {})
for n, v in new.items():
    e = A.setdefault(n, {"items": []})
    if v.get('rating') is not None and v.get('reviews') is not None:
        e['rating'], e['reviews'] = v['rating'], v['reviews']
        h = [x for x in e.get('history', []) if x['date'] != fecha]
        h.append({"date": fecha, "rating": v['rating'], "reviews": v['reviews']})
        e['history'] = sorted(h, key=lambda x: x['date'])
    if v.get('address'): e['address'] = v['address']
    if 'items' in v: e['items'] = v['items']
    if v.get('note'): e['note'] = v['note']
R['date'] = fecha
R['note'] = f"Resumen propio de las reseñas de 1 y 2 estrellas más recientes de su ficha de Google Maps, consultadas el {date.fromisoformat(fecha).day} de " + ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"][date.fromisoformat(fecha).month-1] + f" de {date.fromisoformat(fecha).year}. Son opiniones de clientes, no hechos comprobados."
json.dump(R, open('app/reviews.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"{len(new)} rentadoras actualizadas en app/reviews.json")
