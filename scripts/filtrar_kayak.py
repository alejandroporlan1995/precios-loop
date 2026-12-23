import sys
# Deja afuera precios TOTALES de 1 día por debajo de $15 (ofertas irreales en KAYAK)
src,dst=sys.argv[1:3]
h,b=open(src).read().strip().split('###',1)
out=[]
for p in b.split(' ; '):
    n,v=p.rsplit(':',1)
    vals=[x if (x.strip() and int(x)>=15) else '' for x in v.split(',')]
    if any(vals): out.append(n.strip()+':'+','.join(vals))
open(dst,'w').write(h+'### '+' ; '.join(out))
