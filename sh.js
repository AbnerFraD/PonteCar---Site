// Compartilhar: no celular usa a tela do aparelho; no computador abre uma janelinha do site.
function shAbrir(t,u){
 if(matchMedia('(pointer:coarse)').matches&&navigator.share){navigator.share({text:t}).catch(()=>{});return}
 let m=document.getElementById('shx');
 if(!m){
  const st=document.createElement('style');
  st.textContent='#shx{position:fixed;inset:0;background:rgba(8,27,48,.6);display:grid;place-items:center;z-index:999}#shx[hidden]{display:none}.shb{background:#fff;color:#0E2A47;border-radius:14px;padding:24px 22px 18px;width:min(320px,90vw);display:grid;gap:10px;position:relative;box-shadow:0 10px 40px rgba(0,0,0,.3)}.shb b{font-size:18px;margin-bottom:6px}.shb a,.shb #shc{display:block;text-align:center;padding:12px;border-radius:10px;text-decoration:none;border:0;cursor:pointer;font:inherit;font-weight:700}#shw{background:#25D366;color:#fff}#shfb{background:#1877F2;color:#fff}#shc{background:#EEF1F4;color:#0E2A47}.shf{position:absolute;top:8px;right:10px;border:0;background:none;font-size:20px;cursor:pointer;color:#8A96A3}#sho{text-align:center;color:#1a8a4a;font-weight:700;min-height:1.3em}';
  document.head.appendChild(st);
  m=document.createElement('div');m.id='shx';
  m.innerHTML='<div class="shb" role="dialog" aria-label="Compartilhar"><button class="shf" aria-label="Fechar">✕</button><b>Compartilhar este carro</b><a id="shw" target="_blank" rel="noopener">WhatsApp</a><a id="shfb" target="_blank" rel="noopener">Facebook</a><button id="shc">Copiar link</button><span id="sho" aria-live="polite"></span></div>';
  document.body.appendChild(m);
  m.onclick=e=>{if(e.target===m||e.target.classList.contains('shf'))m.hidden=true};
  addEventListener('keydown',e=>{if(e.key==='Escape')m.hidden=true});
 }
 m.querySelector('#shw').href='https://web.whatsapp.com/send?text='+encodeURIComponent(t);
 m.querySelector('#shfb').href='https://www.facebook.com/sharer/sharer.php?u='+encodeURIComponent(u);
 const o=m.querySelector('#sho');o.textContent='';
 m.querySelector('#shc').onclick=()=>{const ok=()=>o.textContent='Link copiado!';navigator.clipboard?navigator.clipboard.writeText(u).then(ok,()=>prompt('Copie o link:',u)):prompt('Copie o link:',u)};
 m.hidden=false;
}

// No computador, todo link do WhatsApp abre em nova aba e o site continua aberto.
const zapPC=()=>!matchMedia('(pointer:coarse)').matches;
function zapAbrir(u){if(zapPC())window.open(u,'_blank','noopener');else location.href=u}
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href*="wa.me/"],a[href*="whatsapp.com/"]');if(a&&zapPC()){a.target='_blank';a.rel='noopener'}},true);
