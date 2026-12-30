"""Saca de una salida de KAYAK los precios disparados: en cada categoría, los que superan 3 veces la mediana
de esa categoría en esa misma búsqueda (por ejemplo SUV de lujo que KAYAK etiqueta como "SUV").
Uso: python3 scripts/filtrar_altos.py entrada.txt salida.txt
"""
import sys, statistics
src, dst = sys.argv[1:3]
h, body = open(src).read().strip().split('###', 1)
rows = []
for p in body.split(' ; '):
    if ':' not in p: continue
    n, v = p.rsplit(':', 1)
    rows.append([n.strip(), [int(x) if x.strip() else None for x in v.split(',')]])
for i in range(8):
    vals = [r[1][i] for r in rows if i < len(r[1]) and r[1][i]]
    if len(vals) < 4: continue
    md = statistics.median(vals)
    for r in rows:
        if i < len(r[1]) and r[1][i] and r[1][i] > 3 * md: r[1][i] = None
out = [n + ':' + ','.join('' if x is None else str(x) for x in v) for n, v in rows if any(v)]
open(dst, 'w').write(h + '### ' + ' ; '.join(out))
print(len(out), 'agencias')
