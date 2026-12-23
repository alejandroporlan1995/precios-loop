// Pegar en javascript_tool con una búsqueda de Google Maps abierta (https://www.google.com/maps/search/NOMBRE+DIRECCION+Miami).
// Cambiar W por el nombre de la rentadora en minúsculas y sin espacios ni signos (ej. 'nextcar'). Si hay una lista de
// resultados, abre el que coincide; devuelve título, nota, cantidad de reseñas, dirección y las reseñas de 1-2 estrellas más recientes.
const W='CAMBIAR';
const sl=ms=>new Promise(r=>setTimeout(r,ms));
const nm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'');
let links=[...document.querySelectorAll('a.hfpxzc')];
if(links.length&&!document.querySelector('h1.DUwDvf')){const l=links.find(a=>nm(a.getAttribute('aria-label')||'').includes(W));if(l){l.click();await sl(4000)}}
let out;
if(!document.querySelector('h1.DUwDvf')){out=['NO PLACE: '+links.map(a=>a.getAttribute('aria-label')).slice(0,5).join('; ')]}else{
const title=document.querySelector('h1.DUwDvf')?.innerText;const rating=document.querySelector('.F7nice')?.innerText;const addr=document.querySelector('button[data-item-id=address]')?.innerText;
const tab=[...document.querySelectorAll('button[role=tab]')].find(b=>/Revisiones|Reseñas|Reviews|Opiniones/.test(b.getAttribute('aria-label')||''));tab&&tab.click();await sl(2500);
const sb=[...document.querySelectorAll('button')].find(b=>/Ordenar|Sort/i.test(b.getAttribute('aria-label')||''));if(sb){sb.click();await sl(1200);const low=[...document.querySelectorAll('[role=menuitemradio]')].find(x=>/más baja|lowest/i.test(x.innerText));low&&low.click();await sl(3000)}
const pane=[...document.querySelectorAll('div.m6QErb')].find(d=>d.scrollHeight>d.clientHeight+50);
for(let i=0;i<2;i++){pane&&pane.scrollBy(0,5000);await sl(1200)}
document.querySelectorAll('button.w8nwRe').forEach(b=>b.click());await sl(300);
const R=[...document.querySelectorAll('div.jftiEf')].map(r=>{const st=(r.querySelector('.kvMYJc')?.getAttribute('aria-label')||'')[0];const t=(r.querySelector('.wiI7pd')?.innerText||'').replace(/\s+/g,' ');const d=r.querySelector('.rsqaWe')?.innerText||'';return [st,d,t]}).filter(x=>x[0]<='2'&&x[2]);
out=[title+' / '+(rating||'').replace(/\n/g,' ')+' / '+(addr||'').trim()+' / bajas:'+R.length].concat(R.slice(0,7).map(x=>x[0]+'|'+x[1]+'|'+x[2].slice(0,140)))}
out
