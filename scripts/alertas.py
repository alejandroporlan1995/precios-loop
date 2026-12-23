"""Alertas de la app (app/alerts.json): búsquedas que no se pudieron hacer (captcha, web caída, etc.).

Uso (desde la raíz del repo):
  python3 scripts/alertas.py inicio FECHA                      # marca que empezó la actualización automática
  python3 scripts/alertas.py agregar FECHA TIPO BUSQUEDA FUENTE RENTADORA "detalle"
        TIPO: captcha | error | sin_datos     BUSQUEDA: "diaria" o la fecha de retiro de la quincena (AAAA-MM-DD)
        FUENTE: KAYAK | web | Google            RENTADORA: nombre o "-" si es toda la búsqueda de KAYAK
  python3 scripts/alertas.py resolver ID [ID ...]              # cuando se repitió la búsqueda con éxito
  python3 scripts/alertas.py fin FECHA "resumen"               # cierra la corrida con un resumen corto
  python3 scripts/alertas.py pendientes                        # lista las alertas pendientes (para reintentar)
"""
import json, sys, os
from datetime import datetime, timezone, timedelta
P = 'app/alerts.json'
D = json.load(open(P, encoding='utf-8')) if os.path.exists(P) else {"items": [], "lastRun": None}
ahora = datetime.now(timezone(timedelta(hours=-3))).strftime('%Y-%m-%d %H:%M')
cmd, a = sys.argv[1], sys.argv[2:]
if cmd == 'inicio':
    D['lastRun'] = {"date": a[0], "start": ahora, "end": None, "summary": "En curso…"}
elif cmd == 'agregar':
    fecha, tipo, busq, fuente, rent, det = a[:6]
    for x in D['items']:
        if x['estado'] == 'pendiente' and (x['busqueda'], x['fuente'], x['rentadora']) == (busq, fuente, rent):
            x.update(fecha=fecha, tipo=tipo, detalle=det); break
    else:
        n = max([x['id'] for x in D['items']] + [0]) + 1
        D['items'].append({"id": n, "fecha": fecha, "tipo": tipo, "busqueda": busq, "fuente": fuente, "rentadora": rent, "detalle": det, "estado": "pendiente"})
elif cmd == 'resolver':
    for x in D['items']:
        if str(x['id']) in a: x['estado'] = 'resuelta'; x['resuelta'] = ahora
elif cmd == 'fin':
    lr = D.get('lastRun') or {"date": a[0], "start": None}
    lr.update(date=a[0], end=ahora, summary=a[1]); D['lastRun'] = lr
elif cmd == 'pendientes':
    for x in D['items']:
        if x['estado'] == 'pendiente': print(x['id'], x['busqueda'], x['fuente'], x['rentadora'], '-', x['tipo'], '-', x['detalle'])
    sys.exit()
else:
    sys.exit(__doc__)
# deja solo las resueltas de los últimos 30 días
lim = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
D['items'] = [x for x in D['items'] if x['estado'] == 'pendiente' or x.get('resuelta', '9') >= lim]
json.dump(D, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', cmd)
