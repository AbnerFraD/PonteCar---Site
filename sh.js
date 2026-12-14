// Compartilhar: no celular usa a tela do aparelho; no computador abre uma janelinha do site.
function shAbrir(t,u){
 if(matchMedia('(pointer:coarse)').matches&&navigator.share){navigator.share({text:t}).catch(()=>{});return}
 let m=document.getElementById('shx');
 if(!m){
  const st=document.createElement('style');
  st.textContent='#shx{position:fixed;inset:0;background:rgba(8,27,48,.6);display:grid;place-items:center;z-index:999}#shx[hidden]{display:none}.shb{background:#fff;color:#0E2A47;border-radius:14px;padding:24px 22px 18px;width:min(320px,90vw);display:grid;gap:10px;position:relative;box-shadow:0 10px 40px rgba(0,0,0,.3)}.shb b{font-size:18px;margin-bottom:6px}.shb a,.shb #shc{display:flex;align-items:center;justify-content:center;gap:10px;text-align:center;padding:12px;border-radius:10px;text-decoration:none;border:0;cursor:pointer;font:inherit;font-weight:700}#shw{background:#25D366;color:#fff}#shfb{background:#1877F2;color:#fff}#shc{background:#EEF1F4;color:#0E2A47}.shf{position:absolute;top:8px;right:10px;border:0;background:none;font-size:20px;cursor:pointer;color:#8A96A3}#sho{text-align:center;color:#1a8a4a;font-weight:700;min-height:1.3em}';
  document.head.appendChild(st);
  m=document.createElement('div');m.id='shx';
  m.innerHTML='<div class="shb" role="dialog" aria-label="Compartilhar"><button class="shf" aria-label="Fechar">✕</button><b>Compartilhar este carro</b><a id="shw" target="_blank" rel="noopener"><svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1-.7-.3-1.4-.7-2-1.3-.5-.5-1-1.1-1.3-1.7-.1-.2 0-.4.1-.5l.4-.5.3-.4v-.5l-.8-1.9c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3-.6.6-.9 1.3-.9 2.1 0 .9.4 1.8 1 2.6 1.1 1.6 2.6 2.9 4.4 3.6 1.4.6 2.2.6 3 .4.6-.1 1.5-.6 1.7-1.2.2-.5.2-1 .1-1.2l-.4-.2z"/></svg>WhatsApp</a><a id="shfb" target="_blank" rel="noopener"><svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M14 8h3V4h-3a4 4 0 0 0-4 4v2H7v4h3v8h4v-8h3l1-4h-4V8.5c0-.3.2-.5.5-.5z"/></svg>Facebook</a><button id="shc"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/></svg>Copiar link</button><span id="sho" aria-live="polite"></span></div>';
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
