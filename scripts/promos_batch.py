"""Genera acciones de browser_batch para revisar anuncios activos en la Biblioteca de anuncios de Meta.
Uso: python3 scripts/promos_batch.py TABID [desde] [cuantas]
Toma las páginas (id, country) de app/promos.json y saltea las que no tienen página (nf).
Cada rentadora = navigate + wait 5 s + javascript que devuelve: cantidad de resultados, activos y hasta 7 textos."""
import json,sys,os
tab=int(sys.argv[1]);a=int(sys.argv[2]) if len(sys.argv)>2 else 0;n=int(sys.argv[3]) if len(sys.argv)>3 else 8
P=json.load(open(os.path.join(os.path.dirname(__file__),'..','app','promos.json')))['ag']
L=[(k,v) for k,v in P.items() if v.get('id')][a:a+n]
js=r"""await new Promise(r=>setTimeout(r,1500));for(let i=0;i<3;i++){scrollBy(0,5000);await new Promise(r=>setTimeout(r,1300))}const t=document.body.innerText,S=new Set(),O=[];let n=0;for(const x of t.split(/\n(?=Activo\n)/).slice(1)){n++;const s=(x.match(/desde el ([^\n]+)/)||[])[1];const b=x.split('Publicidad\n')[1]||'';const k=b.slice(0,70);if(S.has(k))continue;S.add(k);O.push(s+' | '+b.replace(/\n+/g,' / ').slice(0,200))}['TAG · '+(t.match(/~?[\d.,]+ (mil )?resultados?/)||[''])[0]+' · act '+n+(/No hay ningún anuncio/.test(t)?' · SIN':'')].concat(O.slice(0,7))"""
A=[]
for k,v in L:
    A+=[{"name":"navigate","input":{"url":f"https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country={v.get('country','ALL')}&media_type=all&search_type=page&view_all_page_id={v['id']}","tabId":tab}},
        {"name":"computer","input":{"action":"wait","duration":5,"tabId":tab}},
        {"name":"javascript_tool","input":{"action":"javascript_exec","tabId":tab,"text":js.replace('TAG',k.replace("'",""))}}]
print(json.dumps(A,ensure_ascii=False))
print(f"# {len(L)} rentadoras ({a}..{a+len(L)-1}) de {sum(1 for v in P.values() if v.get('id'))}",file=sys.stderr)
