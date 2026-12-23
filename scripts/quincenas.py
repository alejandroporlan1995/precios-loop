"""Lista las quincenas a buscar: retiro el 5 y el 18 de cada mes (devolución al día siguiente, 10:00),
desde mañana hasta MESES meses hacia adelante (por defecto 6).
Uso: python3 scripts/quincenas.py [FECHA_HOY] [MESES]   ->  imprime "RETIRO DEVOLUCION" por línea."""
import sys
from datetime import date, timedelta
hoy = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()
meses = int(sys.argv[2]) if len(sys.argv) > 2 else 6
y, m = hoy.year, hoy.month
for i in range(meses + 1):
    for d in (5, 18):
        f = date(y, m, d)
        if hoy < f and (i < meses or f.day <= hoy.day):
            print(f.isoformat(), (f + timedelta(days=1)).isoformat())
    m += 1
    if m > 12: y, m = y + 1, 1
