// Medição do site (Microsoft Clarity e Pixel da Meta) e aviso de cookies. Vale para todas as páginas.
// Nada é carregado nem enviado antes de a pessoa tocar em "Aceitar". PIXEL ou CLARITY vazio = aquela ferramenta fica desligada.
// Nunca enviar o que a pessoa digita nos formulários (nome, telefone, valores).
(function(){
const PIXEL='1625518426261714',CLARITY='zx9r38iol9';
const USO=(CLARITY?'clarity ':'')+(PIXEL?'anuncios':''); // se entrar ferramenta nova, quem já aceitou é perguntado de novo
const CHAVE='pc-cookies',MESES=6,ZAP='5516996177428';
const ler=()=>{try{const o=JSON.parse(localStorage.getItem(CHAVE)||'null');return o&&Date.now()<o.ate&&(o.v==='n'||o.uso===USO)?o.v:''}catch(e){return''}};
const gravar=v=>{try{localStorage.setItem(CHAVE,JSON.stringify({v,uso:USO,ate:Date.now()+MESES*30*864e5}))}catch(e){}};
let ligado=false,atual=null,visto='',fotosDe='';

function ligar(){
 if(ligado||!USO)return;ligado=true;
 if(CLARITY)ligarClarity();if(PIXEL)ligarPixel();
 verCarro();
}
function ligarClarity(){
 (function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src='https://www.clarity.ms/tag/'+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)})(window,document,'clarity','script',CLARITY);
 clarity('consentv2',{ad_Storage:'denied',analytics_Storage:'granted'});
}
function ligarPixel(){
 !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
 fbq.disablePushState=true;            // as páginas são contadas aqui, sem repetição
 fbq('set','autoConfig',false,PIXEL);  // sem captura automática de botões e formulários
 fbq('init',PIXEL);
 fbq('track','PageView');
}
// No Clarity vai o nome da ação (para filtrar as gravações) e, na página do carro, o nome do carro.
const NOMES={ViewContent:'ViuCarro',Contact:'ClicouWhatsApp',Search:'Buscou',CompleteRegistration:'EnviouRepasse'};
const noClarity=(nome,p)=>{if(!CLARITY||nome==='ClicouBotao')return;clarity('event',nome==='Lead'?(p.content_name==='Venda Turbo'?'EnviouVendaTurbo':p.content_name==='Simular financiamento'?'EnviouSimulacao':'EnviouNaoAchou'):NOMES[nome]||nome);if(nome==='ViewContent')clarity('set','carro',p.content_name)};
const envia=(tipo,nome,p)=>{if(!ligado)return;if(PIXEL)fbq(tipo,nome,p||{});noClarity(nome,p||{})};
const ev=(nome,p)=>envia('track',nome,p),evp=(nome,p)=>envia('trackCustom',nome,p);
const doCarro=()=>atual?{content_ids:[atual.id],content_type:'product',content_name:atual.nome,content_category:atual.marca,preco:atual.preco}:{};
function verCarro(){if(!ligado||!atual||visto===atual.id)return;visto=atual.id;ev('ViewContent',doCarro())}

// O index.html avisa por aqui qual carro está aberto; nas páginas /carro/ os dados vêm do JSON-LD.
window.pcCarro=c=>{atual=c;if(!c){visto='';return}verCarro()};
window.pcEvento=(nome,p,padrao)=>padrao?ev(nome,p):evp(nome,p);
const pag=location.pathname.match(/^\/carro\/([\w-]+)/);
if(pag)for(const s of document.querySelectorAll('script[type="application/ld+json"]'))try{const d=JSON.parse(s.textContent);if(d['@type']==='Car')pcCarro({id:pag[1],nome:d.name,marca:d.brand.name,preco:d.offers.price})}catch(e){}

// Cliques
const texto=b=>(b.getAttribute('aria-label')||b.textContent||'').replace(/\s+/g,' ').trim().slice(0,60);
const lugar=a=>a.closest('.zap')?'barra fixa':a.closest('header')?'topo':a.classList.contains('fab')?'botão flutuante':a.id==='nadaw'?'busca sem resultado':atual?'página do carro':'página';
document.addEventListener('click',e=>{
 if(!ligado||!e.target.closest)return;
 const b=e.target.closest('a,button');
 if(!b){if(atual&&e.target.closest('.gal'))evp('AmpliouFoto',doCarro());return}
 if(b.closest('#ck')||b.closest('#simd')||b.type==='submit')return;
 if(b.id==='simf')return evp('AbriuSimulacao',doCarro());
 const h=b.getAttribute('href')||'';
 if(h.includes('wa.me/'+ZAP))return ev('Contact',Object.assign({botao:lugar(b)},doCarro()));
 if(b.id==='shr')return evp('Compartilhou',doCarro());
 if(b.closest('#shx')){if(!b.classList.contains('shf'))evp('CompartilhouPor',Object.assign({canal:texto(b)},doCarro()));return}
 if(h.includes('chat.whatsapp.com'))return evp('EntrouComunidadeRepasse');
 if(h.includes('instagram.com'))return evp('ClicouInstagram',doCarro());
 if(h==='/venda-turbo/')return evp('QueroVender');
 if(h==='#carros'&&b.closest('.cta'))return evp('QueroComprar');
 if(/^\/repasse/.test(h))return evp('InteresseRepasse');
 if(b.id==='gpv'||b.id==='gnx')return;             // passar foto já conta em ViuFotos
 if(/^(#carro-|\/carro\/)/.test(h))return;         // abrir carro já conta em ViewContent
 evp('ClicouBotao',{botao:texto(b)});
},true);

// Fotos: conta uma vez por carro, quando passa da primeira
document.addEventListener('scroll',e=>{const g=e.target;if(!ligado||!atual||g.id!=='gal'||fotosDe===atual.id)return;
 if(Math.round(g.scrollLeft/(g.clientWidth||1))>=1){fotosDe=atual.id;evp('ViuFotos',doCarro())}},true);

// Aviso de cookies
const css=`#ck{position:fixed;left:12px;right:12px;bottom:12px;z-index:60;max-width:520px;margin:auto;background:#fff;color:#0E2A47;border:1px solid #e4e0d6;border-radius:16px;padding:14px 16px;box-shadow:0 8px 30px #0005;font:500 14px/1.45 Inter,system-ui,sans-serif}#ck p{margin:0 0 10px;max-width:none}#ck a{color:#0E2A47;text-decoration:underline}#ck div{display:grid;grid-template-columns:1fr 1fr;gap:8px}#ck button{min-height:44px;border-radius:999px;border:2px solid #0E2A47;background:#fff;color:#0E2A47;font:800 15px Inter,system-ui,sans-serif;cursor:pointer}#ck button:focus-visible{outline:3px solid #F5A524;outline-offset:2px}`;
function aviso(){
 if(!USO||document.getElementById('ck'))return;
 const st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
 const d=document.createElement('div');d.id='ck';d.setAttribute('role','region');d.setAttribute('aria-label','Aviso de cookies');
 d.innerHTML='<p>Posso usar cookies para ver como o site é usado e melhorar as páginas'+(PIXEL?', e para te mostrar anúncios de carros no Facebook e no Instagram':'')+'? <a href="/privacidade/">Saiba mais</a></p><div><button type="button" data-r="n">Recusar</button><button type="button" data-r="s">Aceitar</button></div>';
 document.body.appendChild(d);
 // fica acima da barra e do botão de WhatsApp, sem cobrir nenhum dos dois
 const pos=()=>{const z=document.querySelector('.zap'),f=document.querySelector('.fab');let b=12;for(const x of [z,innerWidth<640?f:null])if(x&&x.offsetHeight)b=Math.max(b,innerHeight-x.getBoundingClientRect().top+10);d.style.bottom=b+'px'};
 pos();addEventListener('resize',pos);addEventListener('hashchange',()=>setTimeout(pos,50));
 d.onclick=e=>{const r=e.target.dataset&&e.target.dataset.r;if(!r)return;gravar(r);d.remove();if(r==='s')ligar();estado()};
}
function desligar(){
 gravar('n');if(window.fbq)fbq('consent','revoke');if(window.clarity)clarity('consent',false);
 for(const n of ['_fbp','_fbc','_clck','_clsk'])for(const dom of ['','; domain='+location.hostname,'; domain=.'+location.hostname.replace(/^www\./,'')])document.cookie=n+'=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/'+dom;
 location.reload();
}
// Botão da página /privacidade/ para mudar a escolha
function estado(){const s=document.getElementById('ckst'),b=document.getElementById('ckbt');if(!s||!b)return;
 for(const x of document.querySelectorAll('[data-pixel]'))x.hidden=!PIXEL;
 if(!USO){s.textContent='Hoje o site não usa esses cookies.';b.hidden=true;return}
 const v=ler();s.textContent=v==='s'?'Você aceitou os cookies.':v==='n'?'Você recusou os cookies.':'Você ainda não escolheu.';
 b.hidden=!v;b.textContent=v==='s'?'Desligar cookies':'Aceitar cookies';
 b.onclick=()=>{if(ler()==='s')desligar();else{gravar('s');ligar();estado()}}}

const v=ler();if(v==='s')ligar();else if(!v){
 // na capa, espera a pessoa rolar ou abrir um carro, para não cobrir "Quero comprar" e "Quero vender"
 const capa=()=>location.pathname==='/'&&!atual&&scrollY<300;
 if(!capa())aviso();else{const t=()=>{if(capa())return;removeEventListener('scroll',t);removeEventListener('hashchange',t2);aviso()},t2=()=>setTimeout(t,50);addEventListener('scroll',t,{passive:true});addEventListener('hashchange',t2)}
}
estado();
})();
