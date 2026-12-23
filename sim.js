// Simular financiamento: caixinha com entrada (dinheiro, carro ou os dois), dados do carro da troca (modelo, ano, km, câmbio) e parcela máxima. Só monta a mensagem do WhatsApp, nada fica guardado.
// Usada na vitrine (index.html) e nas páginas /carro/ (scripts/gerar_carros.py). Não pedir CPF aqui.
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('#simf');if(!a||!window.HTMLDialogElement)return;e.preventDefault();simAbrir({nome:a.dataset.nome,preco:a.dataset.preco,url:a.dataset.url})});
function simAbrir(c){
 let d=document.getElementById('simd');
 if(!d){
  const st=document.createElement('style');
  st.textContent='#simd{color-scheme:light;border:0;border-radius:18px;padding:0;width:min(440px,94vw);max-height:92dvh;background:#fff;color:#0E2A47;font:500 16px/1.45 Inter,system-ui,sans-serif;box-shadow:0 10px 40px #0006}#simd::backdrop{background:#081B30b3}#simd form{padding:20px;display:grid;gap:14px}#simd h2{font-size:22px;line-height:1.15;margin:0;padding-right:44px}#simd p{margin:0;font-size:14px;color:#5b6b7c;max-width:none}#simd fieldset{border:0;padding:0;margin:0;display:grid;grid-template-columns:1fr 1fr;gap:8px}#simd legend{font-weight:800;padding:0;margin-bottom:8px}#simd .op{position:relative;display:flex;align-items:center;justify-content:center;text-align:center;min-height:48px;border:2px solid #d8d3c7;border-radius:12px;font-weight:700;font-size:15px;cursor:pointer;padding:4px 6px}#simd .op input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer}#simd .op:has(:checked){border-color:#F5A524;background:#FFF3DC}#simd .op:has(:focus-visible){outline:3px solid #0E2A47;outline-offset:2px}#simd .cp{display:grid;gap:5px;font-weight:800;font-size:15px}#simd [hidden]{display:none!important}#simd .du{display:grid;grid-template-columns:1fr 1fr;gap:8px}#simd .cp i{font-style:normal;font-weight:500;color:#5b6b7c}#simd .cp input{width:100%;min-height:48px;border:1px solid #cfc9bb;border-radius:12px;padding:0 12px;font:500 16px Inter,system-ui,sans-serif;background:#fff;color:#0E2A47}#simd .cp input::placeholder{color:#6f7d8b;opacity:1}#simd .cp input:focus-visible{outline:3px solid #F5A524;outline-offset:1px}#simd .ev{min-height:52px;border:0;border-radius:999px;background:#25D366;color:#081B30;font:800 17px Inter,system-ui,sans-serif;cursor:pointer}#simd .fx{position:absolute;top:10px;right:10px;width:44px;height:44px;border:0;border-radius:50%;background:#EEF1F4;color:#0E2A47;font-size:18px;cursor:pointer}#simd button:focus-visible{outline:3px solid #0E2A47;outline-offset:2px}';
  document.head.appendChild(st);
  d=document.createElement('dialog');d.id='simd';d.setAttribute('aria-labelledby','simt');d.dataset.clarityMask='true';
  const op=(v,t)=>'<label class="op"><input type="radio" name="en" value="'+v+'" required>'+t+'</label>';
  const cp=(n,q,t,ex,num,opc)=>'<label class="cp"'+(q?' data-q="'+q+'" hidden':'')+'><span>'+t+'</span><input name="'+n+'" placeholder="'+ex+'" autocomplete="off" maxlength="'+(num?11:60)+'"'+(num?' inputmode="numeric" data-n':'')+(opc?' data-o':q?'':' required')+'></label>';
  d.innerHTML='<form><button type="button" class="fx" aria-label="Fechar">✕</button><h2 id="simt">Simular financiamento</h2><p id="simc"></p><fieldset><legend>O que você tem para dar de entrada?</legend>'+op('d','💵 Dinheiro')+op('c','🚗 Carro')+op('dc','Dinheiro + carro')+op('n','Sem entrada')+'</fieldset>'
   +cp('din','d','Quanto em dinheiro? (R$)','Ex.: 20.000',1)
   +cp('mod','c','Qual é o seu carro? <i>(modelo e versão)</i>','Ex.: Onix LT 1.0',0)
   +'<div class="du" data-q="c" hidden>'+cp('ano','','Ano','Ex.: 2019',0).replace('maxlength="60"','maxlength="4" inputmode="numeric"')+cp('km','','Km rodados','Ex.: 65.000',1)+'</div>'
   +'<fieldset data-q="c" hidden><legend>Câmbio do seu carro</legend>'+['Manual','Automático'].map(x=>'<label class="op"><input type="radio" name="cam" value="'+x+'" required>'+x+'</label>').join('')+'</fieldset>'
   +cp('val','c','Quanto você quer receber por ele? <i>(só uma estimativa, opcional)</i>','Ex.: uns 55.000',1,1)
   +cp('par','','Quer parcela de até quanto? (R$)','Ex.: até 1.500 por mês',1)
   +'<button class="ev">Enviar no WhatsApp</button><p>Sujeito à análise de crédito do banco. O valor do seu carro depende de avaliação.</p></form>';
  document.body.appendChild(d);
  const f=d.firstChild;
  const campos=()=>{const v=f.en.value;for(const l of d.querySelectorAll('[data-q]')){const on=v!=='n'&&v.includes(l.dataset.q);l.hidden=!on;for(const i of l.querySelectorAll('input')){i.required=on&&!('o' in i.dataset);i.disabled=!on}}};
  f.addEventListener('change',e=>{if(e.target.name==='en')campos()});
  f.addEventListener('input',e=>{const i=e.target;i.setCustomValidity('');if(i.name==='ano')i.value=i.value.replace(/\D/g,'');if('n' in i.dataset){const n=i.value.replace(/\D/g,'').slice(0,8);i.value=+n?Number(n).toLocaleString('pt-BR'):''}});
  d.querySelector('.fx').onclick=()=>d.close();
  d.addEventListener('click',e=>{if(e.target===d)d.close()});
  f.onsubmit=e=>{e.preventDefault();const v=f.en.value,t=n=>f[n].value.trim(),k=d.car;
   if(v.includes('c')&&!t('mod')){f.mod.setCustomValidity('Escreva o modelo do seu carro.');f.mod.reportValidity();return}
   const max=new Date().getFullYear()+1;
   if(v.includes('c')&&!(+t('ano')>=1950&&+t('ano')<=max)){f.ano.setCustomValidity('Escreva o ano com 4 números, até '+max+'.');f.ano.reportValidity();return}
   let m='Olá, Abner! Vim pelo site da Ponte Car.\n\nQuero *simular o financiamento* deste carro:\n🚗 *'+k.nome+'*\n💰 '+k.preco+'\n🔗 '+k.url+'\n';
   if(v==='n')m+='\n💵 Entrada: *sem entrada*';
   if(v.includes('d'))m+='\n💵 Entrada em dinheiro: *R$ '+t('din')+'*';
   if(v.includes('c'))m+='\n🔁 Meu carro na entrada: *'+t('mod')+'*\n📅 Ano: *'+t('ano')+'*\n🛣️ Km: *'+t('km')+'*\n⚙️ Câmbio: *'+f.cam.value.toLowerCase()+'*'+(t('val')?'\n🏷️ Quero receber por ele (estimativa): *R$ '+t('val')+'*':'');
   m+='\n\n💳 Parcela de até: *R$ '+t('par')+'* por mês';
   if(window.pcEvento)pcEvento('Lead',{content_name:'Simular financiamento'},true);
   d.close();zapAbrir('https://wa.me/5516996177428?text='+encodeURIComponent(m))};
  d.campos=campos;
 }
 if(!d.car||d.car.url!==c.url)d.firstChild.reset();
 d.car=c;d.campos();d.querySelector('#simc').textContent=c.nome+' · '+c.preco;
 d.showModal();
}
