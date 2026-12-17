# Calendario de precios por quincena

Cada vez que el dueño pide una búsqueda se hacen dos cosas.

1. **Búsqueda del día** (igual que siempre): retiro = hoy + 7 días y devolución = hoy + 10 días, a las 10:00.
   Se guarda con `scripts/add_snapshot.py`. También aparece sola en el calendario.
2. **Quincenas de 2027**: para cada mes de enero a diciembre de 2027 se hacen dos búsquedas:
   - retiro el **5** y devolución el **6**, a las 10:00;
   - retiro el **18** y devolución el **19**, a las 10:00.

   Se saltean las fechas que ya pasaron. Las fechas están en `data.json → cfg.calendarPlan`.

## Cómo buscar cada fecha

- KAYAK aeropuerto: `https://www.kayak.com/cars/MIA/RETIRO-10h/DEVOLUCION-10h?sort=price_a`, esperar "Results ready"
  y ejecutar `scripts/kayak_extract.js`. Guardar la salida en un archivo (por ejemplo `k-2027-01-05.txt`).
- KAYAK centro: misma URL que la búsqueda diaria del centro, con las fechas de la quincena.
- Webs propias: **todas**, igual que en la búsqueda diaria: las de `scripts/sitios.json`, Loop Rent a Car (iframe
  de hqrentals) y Super Nice. El formato de `directo.json` es el mismo de `add_snapshot.py`.
- HDC Rent a Car está excluida. Nunca reservar, pagar, crear cuentas ni cargar datos personales.
- **Captcha:** en estas búsquedas el dueño está presente. Si aparece un captcha, frenar, pedirle que lo resuelva
  y seguir después con esa misma rentadora. Nunca resolverlo uno mismo.

## Guardar

```
python3 scripts/add_calendar.py FECHA_HOY 2027-01-05 2027-01-06 k-2027-01-05.txt [--centro c.txt] [--directo d.json] [--resumen "texto"]
```

Si una fecha ya se había buscado, la búsqueda anterior queda en `history` y la página muestra cuánto subió o bajó.
No subir los .txt ni los directo.json al repositorio. Hacer commit ("Precios AAAA-MM-DD") y push a main.
