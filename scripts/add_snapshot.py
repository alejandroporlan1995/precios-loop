"""Agrega la búsqueda del día a data.json.
Uso: python3 scripts/add_snapshot.py FECHA RETIRO DEVOLUCION salida_kayak.txt "resumen"
salida_kayak.txt = el texto que devuelve kayak_extract.js (precios TOTALES)."""
import json,sys
fecha,desde,hasta,archivo,resumen=sys.argv[1:6]
from datetime import date
dias=(date.fromisoformat(hasta)-date.fromisoformat(desde)).days
K=['economico','compacto','intermedio','grande','suv','suv_grande','van','premium']
NOMBRES={"MEXRENTACAR":"Mex Rent A Car","GREEN MOTION":"Green Motion","ADDCAR RENTAL":"AddCar","SURPRICE CAR RENTAL":"Surprice","DRIVUS":"Drivus","Enterprise Rent-A-Car":"Enterprise","drive365":"Drive365","Autounion Car Rental":"Autounion","Routes Car & Truck Rentals":"Routes","CarWiz":"Carwiz","Sixt":"SIXT","Right Cars":"RightCars"}
EXCLUIR={"Turo","DISCOUNT.QUEBEC"}
GRANDES={"Alamo","Enterprise","National","Avis","Budget","Payless","Hertz","Dollar","Thrifty","SIXT","Europcar"}
data=json.load(open('data.json',encoding='utf-8'))
ratings={a['name']:a.get('rating') for s in data['snaps'] for a in s['agencies'] if a.get('rating')}
txt=open(archivo,encoding='utf-8').read().split('###',1)[-1]
ag=[]
for part in txt.split(' ; '):
    if ':' not in part: continue
    n,v=part.rsplit(':',1); n=n.strip()
    if n in EXCLUIR: continue
    n=NOMBRES.get(n,n)
    cats={k:round(int(x)/dias,2) for k,x in zip(K,v.strip().split(',')) if x.strip()}
    if cats: ag.append({"name":n,"type":"Grande" if n in GRANDES else "Local","rating":ratings.get(n),"cats":cats})
cmin,cwho={},{}
for k in K:
    c=[a for a in ag if k in a['cats']]
    if c: b=min(c,key=lambda a:a['cats'][k]); cmin[k]=b['cats'][k]; cwho[k]=b['name']
snap={"date":fecha,"search":{"location":"Aeropuerto de Miami (MIA)","from":desde,"to":hasta,"days":dias,"time":"10:00"},
 "source":"KAYAK (búsqueda real con fechas)","priceNote":f"Precio por día = precio total del alquiler de {dias} días ÷ {dias}, tal como lo muestra KAYAK.",
 "agencies":ag,"categoryMin":cmin,"categoryWho":cwho,"summary":resumen}
data['snaps']=[s for s in data['snaps'] if s['date']!=fecha]+[snap]
data['snaps'].sort(key=lambda s:s['date'])
json.dump(data,open('data.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(ag),'agencias;',cmin)
