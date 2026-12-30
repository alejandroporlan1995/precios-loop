// Pegar en javascript_tool con la búsqueda de KAYAK ya abierta (después de navigate + wait 10 s).
// Carga TODAS las ofertas (no solo las ~185 más baratas): repetir esta misma llamada hasta que devuelva "listo".
// Cada llamada dura como máximo ~35 s (el navegador corta a los 45 s). No usar eval: KAYAK lo bloquea.
await new Promise(r=>{const t0=Date.now();const iv=setInterval(()=>{if(/Results ready|cars found/.test(document.body.innerText)||Date.now()-t0>15000){clearInterval(iv);r()}},800)});
const t0=Date.now();let c=0,miss=0;while(Date.now()-t0<30000&&miss<3){scrollTo(0,document.body.scrollHeight);await new Promise(r=>setTimeout(r,700));const b=[...document.querySelectorAll('div[role=button],button,a')].find(e=>/^show more results$/i.test(e.innerText.trim()));if(!b){miss++;continue}miss=0;b.click();c++;await new Promise(r=>setTimeout(r,1100))}
(miss>=3?'listo':'seguir')+' · '+document.querySelectorAll('.jo6g-result').length+' ofertas cargadas'
