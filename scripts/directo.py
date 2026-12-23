import json,sys,os
# Guarda en d-FECHA.json (carpeta de trabajo, fuera del repo) los precios de la web propia de una rentadora para una fecha.
# Mapas: capital, nu, stride, street, hq (Loop y Americars, sistema HQ Rentals), clubs, raw (ya en categorías de la app).
# uso: python3 dd.py FECHA "Nombre" '{"model":price,...}' MAPA "nota" '{"impuestos":true}'
MAPS={
"capital":{"Economy Car":"economico","Compact Car":"compacto","Intermediate Car":"intermedio","Standard Car":"intermedio","Full Size Car":"grande","Compact SUV":"suv","Intermediate SUV":"suv","Standard SUV":"suv","Full Size SUV":"suv_grande","Minivan":"van","Convertible":"premium"},
"nu":{"Chevy Spark":"economico","Toyota Yaris":"compacto","Kia Forte":"intermedio","Nissan Kicks":"suv"},
"stride":{"ICAR":"intermedio","IDAR":"intermedio","SCAR":"intermedio","CCAR":"compacto","CDAR":"compacto","ECAR":"economico","FCAR":"grande","IFAR":"suv","SFAR":"suv","CFAR":"suv","EFAR":"suv","FFAR":"suv_grande","PFAR":"premium","STAR":"premium","MVAR":"van"},
"street":{"Nissan Versa":"compacto","Toyota Corolla":"intermedio","Kia Rio":"economico","Nissan Altima":"grande","Toyota Rav4":"suv","Toyota Highlander":"suv_grande","Chevrolet Spark":"economico","Hyundai Accent":"compacto"},
"hq":{"Compact":"compacto","Mid Size":"intermedio","Full Size":"grande","Mid Size SUV":"suv","Full Size SUV":"suv_grande","Minivan":"van","Premium Sport Auto":"premium","Economy Sedan":"intermedio","Large Sedan":"grande","Standard SUV":"suv","Large SUV":"suv_grande","Convertible":"premium","Economy":"economico","Intermediate":"intermedio","Standard":"intermedio","Midsize":"intermedio","Economy Car":"economico","Compact Car":"compacto","Intermediate Car":"intermedio","Fullsize Car":"grande","Intermediate SUV":"suv","Standard Suv":"suv","Mini Van":"van"},
"clubs":{"midsize":"intermedio","midsize_c":"compacto","midsize_g":"grande","suv":"suv","minivan":"van"},
"raw":{}}
fecha,name,raw,mp,note,incl=sys.argv[1:7]
# El "Economy Sedan" de Loop (Toyota Corolla) es su auto más barato: cuenta como Económico y como Intermedio.
EXTRA={"hq":{"Economy Sedan":["economico"]}}
raw=json.loads(raw);M=MAPS[mp];cats={}
for k,v in raw.items():
    cs=[k] if mp=="raw" else [M.get(k)]+EXTRA.get(mp,{}).get(k,[])
    for c in cs:
        if c and v is not None and (c not in cats or v<cats[c]): cats[c]=round(float(v),2)
f=f"d-{fecha}.json";d=json.load(open(f)) if os.path.exists(f) else {}
d[name]={"cats":cats,"note":note,"incl":json.loads(incl)}
json.dump(d,open(f,'w'),ensure_ascii=False,indent=1);print(name,cats)
