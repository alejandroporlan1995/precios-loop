// Pegar en javascript_tool con la búsqueda de KAYAK ya abierta (URL: https://www.kayak.com/cars/MIA/RETIRO-10h/DEVOLUCION-10h?sort=price_a).
// Espera "Results ready", carga más resultados y devuelve, por agencia, el precio TOTAL más bajo de cada categoría
// en el orden eco,cmp,int,gra,suv,suvg,van,pre. Si la página muestra un captcha, la salida empieza con "CAPTCHA".
await new Promise(r=>{const t0=Date.now();const iv=setInterval(()=>{if(/Results ready/.test(document.body.innerText)||Date.now()-t0>25000){clearInterval(iv);r()}},1000)});await new Promise(r=>setTimeout(r,2000));
for(let k=0;k<12;k++){const b=[...document.querySelectorAll('div[role=button],button')].find(e=>e.innerText.trim()==='Show more results');if(!b)break;b.click();await new Promise(r=>setTimeout(r,1500))}
const G={Mini:'eco',Economy:'eco',Compact:'cmp',Intermediate:'int',Standard:'int','Full-size':'gra','Compact SUV':'suv','Intermediate SUV':'suv','Standard SUV':'suv','Full-size SUV':'suvg',SUV:'suv',Minivan:'van',Premium:'pre',Luxury:'pre',Convertible:'pre'};
const rows=[...document.querySelectorAll('.jo6g-result')].map(c=>{const alts=[...c.querySelectorAll('img')].map(i=>i.getAttribute('alt')||'');const v=alts.find(a=>a.startsWith('Vehicle type:'))||'';const ag=(alts.find(a=>a.startsWith('Car agency:'))||'').replace('Car agency: ','').trim();const m=v.match(/Vehicle type: (.*?) - (.*)/);const t=c.innerText;const p=(t.match(/\$([\d,]+)\s*\n\s*Total/)||[])[1];return {ag,cat:m?m[1]:'',price:p?+p.replace(/,/g,''):null}}).filter(r=>r.ag&&r.price);
const agg={};for(const r of rows){const g=G[r.cat];if(!g)continue;agg[r.ag]=agg[r.ag]||{};if(!agg[r.ag][g]||r.price<agg[r.ag][g])agg[r.ag][g]=r.price}
const K=['eco','cmp','int','gra','suv','suvg','van','pre'];
(/captcha|are you a robot|verify you are human|unusual traffic/i.test(document.body.innerText)&&!rows.length?'CAPTCHA ':'')+rows.length+' ofertas ### '+Object.entries(agg).map(([a,v])=>a+':'+K.map(k=>v[k]??'').join(',')).join(' ; ')
