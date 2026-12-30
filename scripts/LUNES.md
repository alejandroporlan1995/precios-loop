# Actualización semanal (todos los lunes)

Instrucciones para la tarea programada que renueva **toda** la información de la app
(https://alejandroporlan1995.github.io/precios-loop/app/). Se hace sin el dueño presente: nunca hay que esperar
respuestas. Escribir siempre en español rioplatense.

## Qué significa "renová todo"

Cuando el dueño pide renovar todo es **todo menos las promociones publicitadas** (esas las pide aparte): búsqueda del día,
calendario completo (quincenas + fechas clave) con KAYAK y las webs de Loop, Stride, Street, Clubs y Senda (Senda solo en
fechas de 3 días o más), y Google de todas las rentadoras.

## Reglas que no se rompen

- Nunca reservar, pagar, crear cuentas ni cargar datos personales: solo cotizar hasta la pantalla de precios.
- En los avisos de cookies, rechazar las opcionales.
- HDC Rent a Car está excluida.
- **Captcha o verificación humana: no resolverla nunca.** Registrar la alerta (ver abajo), dejar esa rentadora o esa
  búsqueda con el último dato que haya y seguir con lo demás. El dueño la va a repetir cuando esté presente.
- Si una web no carga o falla 2 veces, registrar una alerta "error" y seguir.
- No subir al repositorio los archivos de trabajo (.txt, d-*.json, google.json): trabajar en `/home/claude/semana/`.

## 0. Preparación

1. Repositorio en `/home/claude/precios-loop` (si no está: herramienta `add_repo` con owner `alejandroporlan1995`,
   repo `precios-loop`, access `push`, y clonar como indique). `git pull`.
2. Navegador: Claude in Chrome (cargar sus herramientas con ToolSearch en una sola llamada; `tabs_context_mcp` con
   `createIfEmpty: true`). Si la extensión no responde, registrar `alertas.py agregar HOY error diaria web - "Chrome no
   disponible"`, ejecutar `alertas.py fin`, hacer commit y push, avisar y terminar.
3. `HOY` = fecha de hoy en Buenos Aires (AAAA-MM-DD). `python3 scripts/alertas.py inicio HOY`.
4. Revisar `python3 scripts/alertas.py pendientes`: si hay pendientes de semanas anteriores, se reintentan dentro de
   la búsqueda correspondiente; si salen bien, `alertas.py resolver ID`.

## 1. Búsqueda del día (retiro = HOY+7, devolución = HOY+10, 10:00)

- **KAYAK aeropuerto**: `https://www.kayak.com/cars/MIA/RETIRO-10h/DEVOLUCION-10h?sort=price_a`.
  Patrón que funciona: un `browser_batch` con [navigate, computer wait 10 s, `javascript_tool` con
  `scripts/kayak_cargar.js` ×3 (repetir hasta que diga "listo"), `javascript_tool` con `scripts/kayak_extract.js`].
  Hay que cargar TODAS las ofertas (300 a 460): con solo las primeras ~185 faltan las cadenas grandes.
  La extracción devuelve una lista: unirla con " ; " y guardarla en `k.txt`. KAYAK bloquea `eval`: pegar el código entero.
  Después de filtrar las irreales, correr también `python3 scripts/filtrar_altos.py ARCHIVO ARCHIVO` (saca precios
  de más de 3 veces la mediana de su categoría, como SUV de lujo etiquetados "SUV"). Si empieza con `CAPTCHA` → alerta
  `captcha diaria KAYAK -` y usar `-` como archivo de KAYAK.
- **Webs propias** (una rentadora por batch; precio por día = total ÷ días). Cómo y con qué enlace se cotiza cada una
  está en `scripts/sitios.json → cotizacion`. Siempre: **Loop, Senda, NU Car, Capital, Stride, Street, Clubs,
  Americars**, y además las demás de `sitios.json` que ese día se puedan cotizar.
  - Loop y Americars usan HQ Rentals: abrir directamente la URL del iframe de reservas, esperar 9 s antes de leer; si
    el primer javascript en el dominio nuevo falla, repetirlo una vez igual.
  - Senda (sendarent.com): buscar retiro en Miami aeropuerto con esas fechas y anotar cómo se cotizó en
    `sitios.json` para la próxima vez.
  - Guardar cada una con `python3 scripts/directo.py HOY "Nombre" '{"modelo":precio_dia,...}' MAPA "nota" '{"impuestos":..,"seguro":..,"peajes":..}'`
    (desde `/home/claude/semana/`, deja `d-HOY.json`). "Loop Rent a Car" actualiza las tarifas de Loop.
- Guardar: `python3 scripts/add_snapshot.py HOY RETIRO DEVOLUCION /home/claude/semana/k.txt "resumen corto" --directo /home/claude/semana/d-HOY.json`
  (no usar `--centro`: la app es solo aeropuerto).

## 2. Calendario (próximos 6 meses)

- Fechas: `python3 scripts/quincenas.py HOY 6` (retiro el 5 y el 18, devolución al día siguiente, 10:00).
- Para cada fecha: KAYAK igual que arriba → `k-FECHA.txt`, y después
  `python3 scripts/filtrar_kayak.py k-FECHA.txt f/k-FECHA.txt` (saca ofertas irreales de menos de $15).
- Webs propias para alquiler de 1 día: **Loop, Senda, Stride, Street, Clubs**. (NU Car no alquila 1 día, Capital
  muestra la flota sin tarifas y Americars bloquea con tarifas de más de $1.000: anotarlo como nota, sin precio.)
  Guardar con `directo.py FECHA_RETIRO ...` → `d-FECHA.json`.
- Guardar cada fecha: `python3 scripts/add_calendar.py HOY RETIRO DEVOLUCION f/k-FECHA.txt --directo d-FECHA.json --resumen "texto"`
  (`-` si KAYAK falló).
- Captcha en KAYAK de una fecha → alerta `captcha FECHA_RETIRO KAYAK -`; en una web → `captcha FECHA_RETIRO web NOMBRE`.

- **Fechas clave** (además de las quincenas; retiro a las 10:00): 8→11 ene, 11→14 feb (Boat Show), 25→28 mar (Semana
  Santa + Ultra), 29 abr→2 may (Fórmula 1), 28→31 may (Memorial Day), 2→5 jul (4 de julio), 19→26 jul (vacaciones de
  invierno de Argentina y Brasil, 7 días), 24→28 nov (Thanksgiving), 2→5 dic (Art Basel), 20→23 dic (Navidad).
  Se saltean las que ya pasaron; KAYAK no muestra fechas a más de ~330 días. Guardar igual que una quincena, con
  `--resumen "Fecha clave: ..."`. Filtro de ofertas irreales: total menor a $15 × días.
- Loop en el calendario: ver `sitios.json → cotizacion → Loop Rent a Car → como` (se puede encadenar varias fechas en
  un mismo batch porque es el mismo sitio).

- **Webs que no cambian con la fecha** (comprobado el 30/12/2026): Stride (1 día $26,64 / 3-6 días $18,08 en Económico),
  Street (1 día $46 / 3 días $36,67), Clubs (precio "desde" fijo) y Senda (fijo por temporada). Basta revisar 2 o 3
  fechas; si dan igual que la semana anterior, usar esos mismos valores para todo el calendario.
- **Loop**: sus tarifas web por fecha salen de `app/tarifas.json` (calendario de HQ, sección 3c), no hace falta cotizar
  cada fecha en su web.

## 3. Google Maps (todas las rentadoras)

- Lista y direcciones: `scripts/sitios.json → google_maps` (las de `google_sin_ficha` se saltean).
- Para cada una: abrir `https://www.google.com/maps/search/NOMBRE+DIRECCION+Miami` (batch: navigate + wait 5 s +
  `javascript_tool` con `scripts/google_maps.js`, cambiando `W`). Se pueden encadenar 2 o 3 rentadoras por batch.
- Anotar en `/home/claude/semana/google.json`: `{"Nombre": {"rating": 4.3, "reviews": 1234}}`. Si aparecen quejas
  nuevas que cambian el resumen, agregar `"items": [...]` con 3-4 frases propias (nunca copiar reseñas textuales).
- Guardar: `python3 scripts/add_google.py HOY /home/claude/semana/google.json`.

## 3b. Promociones publicitadas (app/promos.json)

- Fuente: Biblioteca de anuncios de Meta (pública, no hace falta iniciar sesión; no tocar nada de la cuenta).
- `python3 scripts/promos_batch.py TABID 0 8` genera el batch de las primeras 8 páginas (después `8 8`, `16 8`, …).
  Cada resultado trae "N resultados · act M" y hasta 7 textos de anuncios distintos.
- Actualizar en `app/promos.json → ag[Nombre]`: `n` (los "~N resultados"; si no hay, los activos contados),
  `items` = 2 a 5 frases **propias** que resuman cada promoción distinta, con `since` (fecha "en circulación desde",
  formato AAAA-MM-DD), y `tags` = 2 a 5 etiquetas cortas. Si dice "SIN": `n: 0, items: [], tags: []`.
  Nunca copiar textual el anuncio; precios, % y códigos sí se pueden poner.
- Las de `"nf": 1` no tienen página identificada: una vez por mes probar buscarlas en el buscador de la biblioteca
  (foco en el campo "Buscar por palabra clave o anunciante" con JS, escribir el nombre, esperar 4 s, leer
  `[role=option]`; el id de la página es el primer número de 6 a 20 dígitos del outerHTML de la opción).
- Ojo: en facebook.com el localStorage se borra al navegar; guardar la función de lectura en `sessionStorage` y llamarla con `await eval(sessionStorage.__pe)('Nombre')`.
- Las `nf` revisadas el 29/12/2026 sin resultado útil: Elite (solo pauta su sucursal de Houston), Drive365 (el anunciante es de Kentucky), NextCar (el que aparece es una concesionaria).
- Revisar `ins` (lo que más se repite) si cambió algo importante, y poner `updated` = HOY.
- Las cadenas grandes llevan `"country": "US"` para ver solo lo que pautan en EE.UU.

## 3c. Tarifas de Loop en HQ (app/tarifas.json) — solo lectura
- Abrir https://loop-rent-a-car.us5.hqrentals.app/settings/car-rental/rate-calendar/5 en Chrome. Si pide iniciar sesión, NO escribir la contraseña: registrar alerta (`python3 scripts/alertas.py agregar FECHA sin_datos tarifas web "Loop Rent a Car" "HQ pidió iniciar sesión"`) y seguir; el dueño entra y se reintenta.
- **Nunca** tocar celdas, Autopilot, Acciones ni guardar nada. Solo se cambia el filtro de vista "Tipo de tarifa" a "RATES WEB".
- Con JS: elegir la opción "RATES WEB" del select `.rcc-rate-type-filter` (disparar change), esperar 2,5 s y leer el `aria-label` de cada celda de la tabla de 8 filas (`Clase, AAAA-MM-DD: USD min-max`). min = 22+ días, max = 1 a 7 días. Agrupar días seguidos iguales y devolver una línea por clase con separadores " | " y " a " (no usar "=" ni ";", el navegador lo bloquea):
  `Economy Sedan :: 01-01 a 01-04 21.9 / 36.5 | 01-05 11.81 / 19.69 | ...`
- Guardar esas líneas en /home/claude/semana/grid.txt y correr `python3 scripts/tarifas_hq.py /home/claude/semana/grid.txt FECHA`.
- Si el calendario se extiende a 2028, cambiar AN en el script.
- La solapa "Tarifas 2027" de la app compara esto con las sugeridas; no publicar tarifas internas ("RATES INTERNOS") ni la ocupación de HQ.

## 3d. Extras y precio final (app/extras.json)
- Guarda por rentadora lo que se suma al precio publicado: seguro básico (s), peajes (p), cargos obligatorios (c, con `tax` si el precio publicado no trae impuestos), depósito, otros, fuentes y calidad (`q`: web / políticas / reseñas / estimado). `extra` = lo que se suma por día.
- Precio final = KAYAK por día + c.d + s.d + p.d. Para precios de web sin impuestos: (precio + c.d) × (1 + tax) + s.d + p.d. Loop: (tarifa HQ + 39,66) × 1,07.
- Todas las solapas (Comparar, ficha, Tarifas 2027) usan estos finales. Si aparece una rentadora nueva y no está en `ag`, la app usa `def` (Local $25+$15, Grande $30+$10) y la marca como estimado.
- Revisarlo una vez por mes o cuando una rentadora cambie sus cargos: si al cotizar en su web se ven los extras, actualizar su entrada, pasar `q` a "web" y cambiar `updated`. Si Loop cambia sus cargos en HQ, actualizar `ag["Loop Rent a Car"].c.d`.
- Nunca reservar ni cargar datos: mirar solo hasta la pantalla de extras.

## 3e. Ocupación (app/ocupacion.json)
- El dueño manda captura del "Gráfico de utilización" de HQ (360 días, autos alquilados por día sobre 105). Leerla con tesseract + largo de barra (filas cada ~22 px; la 1.ª fila es el título).
- Flota que se usa: la que figura en ocupacion.json (hoy 100; los 5 subalquilados no cuentan). % = autos / flota, tope 100.
- Cargar en "meses" el promedio de cada quincena (q1 = 1 al 15, q2 = 16 a fin), con fecha y ts de la carga, y sumar una entrada a "historial" para ver el ritmo de reservas entre cargas.
- El detalle día por día NO se sube al repo (es público): queda en /home/claude/semana/ocupacion_dias.json.
- La proyección de cierre solo se usa para quincenas a 120 días o menos.

## 3f. Precio final real de las webs (checkout)
- Nunca tomar el precio de la lista de autos como final: simular la reserva hasta la pantalla de pago (sin datos personales, sin pagar) y anotar el desglose.
- Senda (sendarent.com, usa HQ Rentals): la lista miente. Cotizar con su API desde la misma pestaña: `/api/hq/price?vehicle_class_id=ID&pick_up_date=AAAA-MM-DD&return_date=...&pick_up_time=10:00&return_time=10:00&locale=es&pick_up_loc=1&return_loc=1&additional_charges=15&additional_charges=39&additional_charges=50&additional_charges=35&additional_charges=36&additional_charges=37` (15 = CDW $30, el mínimo obligatorio). IDs: ECAR 84, IDAR 81, CFAR 89, MVAR 88, FFAR 92, LFAR 90. IR DESPACIO (1 consulta cada 2-3 s): con muchas seguidas devuelve 429. Al 30/12 la tarifa era fija todo el año (50/55/60/65/80/110).
- Stride (rentcar.rent) y Street (streetrentacar.com) usan el mismo sistema (Rently) y la misma flota. Stride: precio con impuestos, sin CDW ni peajes. Street: precio con CDW+SLI+impuestos, sin peajes.
- Clubs: elegir "Other country"; para turistas trae CDW. Final = (tarifa + $2 + peaje $19,95) × 1,07.
- La regla de cada web está en `extras.json → ag[NOMBRE].w` (mul, add, cat, tax). Si cambian los cargos, actualizar ahí.
- KAYAK ya trae impuestos y recargos: al final solo se suman seguro (s) y peajes (p), nunca los cargos (c).

## 4. Cerrar

1. `python3 scripts/alertas.py fin HOY "Actualizado: búsqueda del día, N quincenas y Google de M rentadoras. X alertas."`
2. Verificar que `data.json`, `app/reviews.json`, `app/promos.json` y `app/alerts.json` sean JSON válidos.
3. `git add data.json app/reviews.json app/promos.json app/alerts.json scripts/sitios.json && git commit -m "Actualización semanal HOY" && git push`.
4. Mensaje final corto para el dueño: qué se actualizó, lo más llamativo de los precios (más barato y más caro por
   categoría, dónde quedó Loop) y la lista de alertas pendientes. Si hay alertas, aclarar que quedan en la app,
   en **Ajustes → Alertas**, y que cuando esté presente le pida a Claude "reintentá las búsquedas con alertas".

## Reintento con el dueño presente

Cuando el dueño pida reintentar: `alertas.py pendientes`, rehacer solo esas búsquedas; si aparece un captcha,
**pedirle que lo resuelva** y seguir; guardar con los mismos scripts, `alertas.py resolver ID`, commit y push.

## Recomendaciones (app/recos.json)

Los precios sugeridos se calculan solos en la app con cada actualización. El contenido fijo (temporadas, eventos,
mercados, análisis de reseñas de Loop) está en `app/recos.json`: el primer lunes de cada mes, revisar si hay eventos
nuevos o con fechas cambiadas para los próximos 6 meses y actualizar `months[].ev`; cuando cambie el año, renovar
todas las fechas.
- Las **tarifas sugeridas** se recalculan solas en la app con el calendario (no hay que tocar nada). Una vez por año, o si cambia una fecha, actualizar `picos` en `app/recos.json` (eventos, fechas y % de suba).
