// Pegar en la consola (javascript_tool) con la búsqueda de KAYAK ya cargada.
// Carga todos los resultados y devuelve, por agencia, el precio TOTAL más bajo de cada categoría.
for(let k=0;k<40;k++){const b=[...document.querySelectorAll('div[role=button],button')].find(e=>e.innerText.trim()==='Show more results');if(!b)break;b.click();await new Promise(r=>setTimeout(r,2500))}
const G={Mini:'eco',Economy:'eco',Compact:'cmp',Intermediate:'int',Standard:'int','Full-size':'gra','Compact SUV':'suv','Intermediate SUV':'suv','Standard SUV':'suv','Full-size SUV':'suvg',SUV:'suv',Minivan:'van',Premium:'pre',Luxury:'pre',Convertible:'pre'};
const rows=[...document.querySelectorAll('.jo6g-result')].map(c=>{const alts=[...c.querySelectorAll('img')].map(i=>i.getAttribute('alt')||'');const v=alts.find(a=>a.startsWith('Vehicle type:'))||'';const ag=(alts.find(a=>a.startsWith('Car agency:'))||'').replace('Car agency: ','').trim();const m=v.match(/Vehicle type: (.*?) - (.*)/);const t=c.innerText;const p=(t.match(/\$([\d,]+)\s*\n\s*Total/)||[])[1];return {ag,cat:m?m[1]:'',price:p?+p.replace(/,/g,''):null}}).filter(r=>r.ag&&r.price);
const agg={};for(const r of rows){const g=G[r.cat];if(!g)continue;agg[r.ag]=agg[r.ag]||{};if(!agg[r.ag][g]||r.price<agg[r.ag][g])agg[r.ag][g]=r.price}
const K=['eco','cmp','int','gra','suv','suvg','van','pre'];
rows.length+' ofertas ### '+Object.entries(agg).map(([a,v])=>a+':'+K.map(k=>v[k]??'').join(',')).join(' ; ')
