# Gera as páginas estáticas da Ponte Car a partir da planilha:
#   /carro/<id>/  (página de cada carro, com prévia e dados para o Google)
#   /carros-usados-araraquara/, /carros-ate-50-mil/, /carros-automaticos/
#   sitemap.xml e status.json (lido pela checagem diária)
# Uso: python3 scripts/gerar_carros.py [id]  -> com id, gera só esse carro (teste).
import csv, html, io, json, os, re, shutil, sys, urllib.request
from datetime import date, datetime, timedelta, timezone

CSV = "https://docs.google.com/spreadsheets/d/1Vyo3iGaCzf5rlRQvvZaJQoKGjZJj_vhDrB7Zqvh1DME/gviz/tq?tqx=out:csv&sheet=Carros"
SITE = "https://pontecar.com.br"
WA = "5516996177428"
SO = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("SO_ID", "")).strip()
E = html.escape

try:
    texto = urllib.request.urlopen(CSV, timeout=60).read().decode("utf-8")
    linhas = list(csv.DictReader(io.StringIO(texto)))
except Exception as e:
    sys.exit(f"ERRO: não consegui ler a planilha ({e}). Nada foi apagado.")
if not linhas or "id" not in linhas[0]:
    sys.exit("ERRO: planilha vazia ou sem a coluna id. Nada foi apagado.")

FOTOS = "fotos"  # cópia leve das fotos do Drive, servida pelo próprio site
TAMS = (600, 1200)

def fid(u):
    m = re.search(r"drive\.google\.com/.*?(?:[?&]id=|/d/)([\w-]{20,})", u or "")
    return m.group(1) if m else ""

def local(i, w):
    return f"{FOTOS}/{i}-{600 if w <= 600 else 1200}.jpg"

def foto(u, w=1600):
    i = fid(u)
    if i and os.path.exists(local(i, w)):
        return f"{SITE}/{local(i, w)}"
    return f"https://lh3.googleusercontent.com/d/{i}=w{w}" if i else (u or "").strip()

def baixar(ids):
    """Baixa do Drive só as fotos que ainda não estão no site. Se falhar, a página usa o link do Drive."""
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(FOTOS, exist_ok=True)
    def um(job):
        i, w = job
        p = local(i, w)
        if os.path.exists(p):
            return
        try:
            req = urllib.request.Request(f"https://lh3.googleusercontent.com/d/{i}=w{w}", headers={"User-Agent": "Mozilla/5.0"})
            b = urllib.request.urlopen(req, timeout=60).read()
            if len(b) > 2000 and b[:3] in (b"\xff\xd8\xff", b"\x89PN", b"RIF"):
                open(p, "wb").write(b)
            else:
                print("foto inválida:", i, w)
        except Exception as e:
            print("não baixou a foto", i, w, e)
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(um, [(i, w) for i in ids for w in TAMS]))

def numero(v):
    v = (v or "").strip()
    if "BRL" in v:
        v = v.split(".")[0] if re.fullmatch(r"[\d.]+\s*BRL", v) and v.count(".") == 1 and len(v.split(".")[1].split()[0]) <= 2 else v
    d = re.sub(r"[^\d]", "", v)
    return int(d) if d else 0

reais = lambda n: "R$ " + f"{n:,}".replace(",", ".")
auto = lambda c: bool(re.search(r"auto|cvt|dct|tiptronic", (c or "").lower()))
wa = lambda m: f"https://wa.me/{WA}?text=" + urllib.request.quote("Olá, Abner! Vim pelo site da Ponte Car.\n\n" + m)

# o selo só aparece quando a descrição diz que o laudo cautelar foi aprovado (mesma regra no index.html)
LAUDO = '<span class="lau"><span aria-hidden="true">✅</span>Laudo cautelar</span>'
laudo = lambda c: LAUDO if re.search(r"laudo cautelar (100% )?aprovado", c.get("description", ""), re.I) else ""

# Oferta: colunas opcionais da planilha. preco_oferta = preço novo (o price continua sendo o de hoje, que aparece riscado);
# oferta_ate = último dia, dd/mm/aaaa (vazio = até apagar o preco_oferta). Mesma regra no index.html (função oferta).
OFERTA = "Oferta de fim de ano"
HOJE = (datetime.now(timezone.utc) - timedelta(hours=3)).strftime("%Y-%m-%d")

def data_iso(v):
    for f in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(v, f).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return ""

def ler_oferta(r):
    """Devolve (preço novo, data final, problema). Na dúvida, não mostra a oferta."""
    if not r.get("preco_oferta"):
        return 0, "", ""
    novo, ate = numero(re.sub(r"[.,]\d{2}(?=\s*(BRL)?$)", "", r["preco_oferta"])), data_iso(r.get("oferta_ate", ""))
    if r.get("oferta_ate") and not ate:
        return 0, "", "oferta_ate com data inválida (use dd/mm/aaaa); oferta não mostrada"
    if ate and ate < HOJE:
        return 0, "", ""
    if not 0.5 * r["valor"] < novo < r["valor"]:
        return 0, "", "preco_oferta precisa ser menor que o price (e não menos que a metade); oferta não mostrada"
    return novo, ate, ""

tag = lambda c, cls="ofx": f'<span class="{cls}">🎉 {OFERTA}</span>' if c["de"] else ""
preco_html = lambda c: f'<s class="pde"><span class="vh">De </span>{reais(c["de"])}</s><span class="pof"><span class="vh">por </span>{reais(c["valor"])}</span>' if c["de"] else reais(c["valor"])
# o ~ risca o texto no WhatsApp
preco_msg = lambda c: f'De ~{reais(c["de"])}~ por *{reais(c["valor"])}*\n🎉 {OFERTA}' if c["de"] else ""

# FIPE: colunas opcionais fipe (valor) e fipe_ref (mm/aaaa). O selo só aparece com o preço em vigor abaixo da FIPE, e some no dia 11
# do mês seguinte ao da referência, para não anunciar FIPE velha. Mostra o desconto do jeito que parece maior:
# mais de R$ 5 mil, em reais; até R$ 5 mil e mais de 5%, em porcentagem (arredondada para baixo); até 5%, sem número.
# Mesma regra no index.html (função fipe).
def ler_fipe(r):
    m = re.search(r"(\d{1,2})/(\d{4})$", r.get("fipe_ref", ""))
    v = numero(re.sub(r"[.,]\d{2}(?=\s*(BRL)?$)", "", r.get("fipe", "")))
    if not v or not m or not 1 <= int(m[1]) <= 12:
        return 0, ""
    mes, ano = int(m[1]), int(m[2])
    if date.fromisoformat(HOJE) > date(ano + mes // 12, mes % 12 + 1, 10):
        return 0, ""
    return v, f"{mes:02d}/{ano}"

def selo_fipe(c):
    if not c["fipe_v"] > c["valor"]:
        return ""
    dif = c["fipe_v"] - c["valor"]
    pct = dif * 100 // c["fipe_v"]
    txt = f"{reais(dif)} abaixo" if dif > 5000 else f"{pct}% abaixo" if dif * 20 > c["fipe_v"] else "Abaixo"
    return f'<span class="lau"><span aria-hidden="true">✅</span>{txt} da FIPE</span> '

carros, problemas = [], []
for n, r in enumerate(linhas, start=2):
    try:
        r = {k.strip(): (v or "").strip() for k, v in r.items() if k}
        i = r.get("id", "")
        if not i and not r.get("title"):
            continue
        if r.get("availability") == "out of stock":
            continue
        falta = [c for c in ("id", "title", "price", "image_link") if not r.get(c)]
        if not re.fullmatch(r"[\w-]+", i):
            falta.append("id com caractere inválido (use só letras, números e hífen)")
        if not numero(r.get("price")):
            falta.append("price sem número")
        if falta:
            problemas.append({"linha": n, "id": i, "carro": r.get("title", ""), "problema": ", ".join(dict.fromkeys(falta))})
            continue
        r["valor"] = numero(r["price"])
        novo, r["ate"], erro = ler_oferta(r)
        r["de"] = r["valor"] if novo else 0
        r["valor"] = novo or r["valor"]
        r["fipe_v"], r["fipe_m"] = ler_fipe(r)
        if erro:
            problemas.append({"linha": n, "id": i, "carro": r["title"], "problema": erro})
        r["raw"] = [u for u in [r["image_link"], *re.split(r"[|,\s]+", r.get("additional_image_link", ""))] if u.strip()]
        fab, mod = r.get("ano", "").strip(), r.get("ano_modelo", "").strip()
        if mod and "/" not in fab:
            r["ano"] = f"{fab}/{mod}" if fab else mod
        r["nome"] = f"{r['title']} {r.get('ano', '')}".strip()
        km = numero(r.get("km"))
        r["kmtxt"] = f"{km:,} km".replace(",", ".") if km else r.get("km", "")
        carros.append(r)
    except Exception as e:
        problemas.append({"linha": n, "id": r.get("id", ""), "carro": r.get("title", ""), "problema": f"linha não pôde ser lida ({e})"})

CSS = """<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png"><link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;800&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box;min-width:0}img{max-width:100%}body{margin:0;background:#F6F4EF;color:#0E2A47;font:500 16px/1.55 Inter,system-ui,sans-serif}
header{background:#081B30;color:#F6F4EF;display:flex;justify-content:space-between;align-items:center;gap:10px;padding:12px max(5vw,16px)}header a{color:inherit;text-decoration:none;font-weight:800}.lg{display:flex;align-items:center;gap:10px}.lg img{border-radius:50%}
.in{max-width:1100px;margin:0 auto;padding:24px max(5vw,16px)}h1{font-size:clamp(26px,4vw,40px);line-height:1.1;margin:0 0 10px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 20px;border-radius:999px;background:#F5A524;color:#081B30;font-weight:800;text-decoration:none;margin:4px 6px 4px 0}.btn.o{background:none;box-shadow:inset 0 0 0 2px #0E2A47}.pil{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 16px 0 12px;margin-bottom:14px;border-radius:999px;border:1.5px solid #e4e0d6;background:#fff;color:#0E2A47;font:700 15px Inter,system-ui,sans-serif;text-decoration:none;box-shadow:0 1px 3px #0001}.topo{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:14px}.topo .pil{margin-bottom:0;flex:none}.vend{display:flex;align-items:center;gap:8px;font-size:14px;line-height:1.3;text-align:left}.vend b,.vend .vig{white-space:nowrap}.vend .vig{text-decoration:none}@media(max-width:520px){.vend span{display:none}.vend{font-size:13px;gap:6px}.vend .vig{font-size:12px}.vend img{width:36px!important;height:36px!important}.topo .pil{font-size:14px;padding:0 12px 0 8px;gap:4px}}@media(max-width:370px){.vend i{display:none}}.vend img{width:44px;height:44px;border-radius:50%;object-fit:cover;border:2px solid #F5A524;display:block}.vend span{color:#5b6b7c}.vend .vig{color:#b26b00;font-weight:700;font-size:13px}@media(min-width:900px){.gal>.fw{aspect-ratio:auto;height:min(calc(100vh - 210px),520px)}}.btn.sm{min-height:40px;font-size:14px;padding:0 16px}
.gal{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory;border-radius:14px}.gal>.fw{flex:0 0 100%;aspect-ratio:4/3;scroll-snap-align:start;background:#0E2A47;position:relative;overflow:hidden}.fw::before{content:'';position:absolute;inset:-24px;background:var(--bg) center/cover;filter:blur(22px) brightness(.75)}.fw img{position:absolute;inset:0;display:block;width:100%;height:100%;object-fit:contain}
.sp{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:8px;margin:14px 0}.sp div{background:#fff;border:1px solid #e4e0d6;border-radius:12px;padding:10px}.sp small{display:block;color:#5b6b7c}
.pr{font-size:30px;font-weight:800}.lau{display:inline-flex;align-items:center;gap:5px;align-self:flex-start;background:#e3f4e8;color:#14613a;border-radius:8px;padding:3px 9px 3px 7px;font-size:13px;line-height:1.35;font-weight:700}.desc{white-space:pre-line}.nsim{margin:0 0 10px;color:#5b6b7c;font-size:13px}.g{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:28px}.gal img{width:100%}
.cars{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px}.car{background:#fff;border:1px solid #e4e0d6;border-radius:14px;overflow:hidden;color:inherit;text-decoration:none}.car .fw{aspect-ratio:4/3;padding:0;background:#0E2A47;position:relative;overflow:hidden}.car img{width:100%;display:block}.car div{padding:12px}.car b{display:block}
footer{background:#081B30;color:#cfd8e2;padding:24px max(5vw,16px);font-size:15px}footer a{color:#F5A524}
.sf{display:none}@media(min-width:900px){.sf{display:grid;place-items:center;position:absolute;top:50%;transform:translateY(-50%);z-index:2;width:56px;height:56px;padding:0;border-radius:50%;border:3px solid #fff;background:#081B3066;color:#fff;cursor:pointer;box-shadow:0 1px 8px #0006}.sf:hover,.sf:focus-visible{background:#F5A524;color:#081B30}.sf svg{width:26px;height:26px}.sfp{left:14px}.sfn{right:14px}}
.gw{position:relative}.gc{position:absolute;right:10px;bottom:10px;background:#000b;color:#fff;border-radius:999px;padding:3px 12px;font-size:14px;font-weight:700;pointer-events:none}.dica{text-align:center;color:#5b6b7c;font-size:14px;margin:6px 0 0}
.ofx{display:block;background:#B3201B;color:#fff;font-weight:800;font-size:14px;line-height:1.3;text-align:center;padding:6px 8px}.car .ofx{padding:6px 8px}.pde{display:block;color:#5b6b7c;font-size:.68em;font-weight:700;line-height:1.2}.pof{color:#B3201B}.ofd{display:inline-block;border-radius:8px;padding:5px 12px;margin:0 0 6px}.oft{margin:2px 0 8px;font-size:14px;color:#5b6b7c}.zap .pde{color:#cfd8e2;font-size:14px}.zap .pof{color:#F5A524}.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.zap{position:fixed;left:0;right:0;bottom:0;z-index:40;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px max(4vw,14px) calc(10px + env(safe-area-inset-bottom));background:#081B30;color:#F6F4EF;box-shadow:0 -4px 16px #0004}.zap b{font-size:20px;white-space:nowrap}.zap .btn{background:#25D366;color:#fff;margin:0}body:has(.zap) footer{padding-bottom:110px}
@media(max-width:760px){.g{grid-template-columns:minmax(0,1fr)}}@media(max-width:899px){.sim .car:nth-child(n+5){display:none}}@media(min-width:900px){.cars.sim{grid-template-columns:repeat(auto-fill,minmax(175px,1fr));grid-template-rows:auto;grid-auto-rows:0;row-gap:0;overflow:hidden}}
</style>"""
TOPO = '<header><a class="lg" href="/"><img src="/apple-touch-icon.png" alt="" width="40" height="40">Ponte Car Intermediações</a><a class="btn" href="{w}">Fale pelo WhatsApp</a></header>'
RODAPE = """<footer>Ponte Car Intermediações · Abner Franco · Araraquara/SP · WhatsApp (16) 99617-7428<br>
<a href="/">Início</a> · <a href="/carros-usados-araraquara/">Carros usados em Araraquara</a> · <a href="/carros-automaticos/">Carros automáticos</a><br><small><a href="/repasse/">Compra carros para revender? Entre na Lista de Repasse</a> · <a href="/privacidade/">Privacidade e cookies</a></small></footer>"""

def pagina(caminho, titulo, desc, corpo, og_img=f"{SITE}/og.jpg", extra=""):
    url = f"{SITE}/{caminho}"
    doc = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(titulo)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(titulo)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{E(og_img)}"><meta property="og:url" content="{url}">
{extra}{CSS}</head><body>{TOPO.format(w=E(wa("Quero falar sobre um carro.")))}{corpo}{RODAPE}<script src="/px.js"></script></body></html>
"""
    os.makedirs(caminho.rstrip("/") or ".", exist_ok=True)
    open(os.path.join(caminho, "index.html"), "w", encoding="utf-8").write(doc)

def card(c):
    return f'<a class="car" href="/carro/{c["id"]}/"><div class="fw" style="--bg:url(\'{E(foto(c["image_link"], 600))}\')"><img loading="lazy" referrerpolicy="no-referrer" src="{E(foto(c["image_link"], 600))}" alt="{E(c["nome"])}"></div>{tag(c)}<div><b>{E(c["nome"])}</b>{E(c["kmtxt"])} · {E(c.get("cambio", ""))}<br><b>{preco_html(c)}</b>{selo_fipe(c)}</div></a>'

# link reserva do botão "Simular financiamento" (a caixinha fica em /sim.js). Mesmo texto no index.html. Não pedir CPF por aqui.
def simular(c):
    return f"Quero simular o financiamento deste carro:\n🚗 *{c['nome']}*\n💰 {preco_msg(c) or reais(c['valor'])}\n🔗 {SITE}/carro/{c['id']}/\n\n💵 Entrada: R$ \n📅 Em quantas vezes: "

def validade(c):
    return f'<p class="oft">Oferta válida até {"/".join(reversed(c["ate"].split("-")))}, enquanto o carro estiver disponível.</p>' if c["de"] and c["ate"] else ""

def linha_fipe(c):
    return f'<p class="oft">Tabela FIPE: {reais(c["fipe_v"])} (referência {c["fipe_m"]})</p>' if c["fipe_v"] > c["valor"] else ""

def pagina_carro(c):
    i, nome = c["id"], c["nome"]
    ld = {"@context": "https://schema.org", "@type": "Car", "name": nome, "brand": {"@type": "Brand", "name": c.get("brand", "")},
          "vehicleModelDate": (re.findall(r"\d{4}", c.get("ano", "")) or [""])[-1], "vehicleTransmission": c.get("cambio", ""), "itemCondition": "https://schema.org/UsedCondition",
          "image": c["fotos"][:10], "url": f"{SITE}/carro/{i}/", "description": " ".join(c.get("description", "").split())[:1500],
          "offers": {"@type": "Offer", "price": c["valor"], "priceCurrency": "BRL", "availability": "https://schema.org/InStock", "url": f"{SITE}/carro/{i}/"}}
    if c["de"] and c["ate"]:
        ld["offers"]["priceValidUntil"] = c["ate"]
    if numero(c.get("km")):
        ld["mileageFromOdometer"] = {"@type": "QuantitativeValue", "value": numero(c.get("km")), "unitCode": "KMT"}
    extra = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    fotos = "".join(f'<div class="fw" style="--bg:url(\'{E(re.sub(r"=w1600$", "=w600", u))}\')"><img referrerpolicy="no-referrer" src="{E(re.sub(r"=w1600$", "=w1000", u))}" alt="{E(nome)} foto {k+1}"{" loading=lazy" if k else ""}></div>' for k, u in enumerate(c["fotos"]))
    ficha = "".join(f"<div><small>{a}</small>{E(b)}</div>" for a, b in (("Marca", c.get("brand", "")), ("Ano/Modelo", c.get("ano", "")), ("Km", c["kmtxt"]), ("Câmbio", c.get("cambio", "")), ("Local", "Araraquara/SP")) if b)
    outros = sorted((x for x in carros if x["id"] != i), key=lambda x: abs(x["valor"] - c["valor"]))[:8]
    amigo = f"🚗 *{nome}*\n💰 {preco_msg(c) or '*' + reais(c['valor']) + '*'}\n\nVeja fotos e detalhes:\n{SITE}/carro/{i}/"
    corpo = f"""<main class="in"><div class="topo"><a class="pil" href="/#carros"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg>Ver todos os carros</a><div class="vend"><a href="https://www.instagram.com/abner__franco/" target="_blank" rel="noopener" aria-label="Instagram do Abner Franco"><img src="/abner.jpg" width="44" height="44" alt="Abner Franco"></a><div><b>Abner Franco</b> <span>· seu intermediador</span><br><a class="vig" href="https://www.instagram.com/abner__franco/" target="_blank" rel="noopener"><i style="font-style:normal">Seguir no </i>Instagram</a></div></div></div><div class="g"><div><div class="gw"><div class="gal" id="gal">{fotos}</div>{f'<span class="gc" id="gc">1 de {len(c["fotos"])}</span><button type="button" class="sf sfp" id="sfp" aria-label="Foto anterior"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg></button><button type="button" class="sf sfn" id="sfn" aria-label="Próxima foto"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18l6-6-6-6"/></svg></button>' if len(c["fotos"]) > 1 else ""}</div>{'<p class="dica">Arraste para o lado para ver mais fotos</p>' if len(c["fotos"]) > 1 else ""}</div><div>
<h1>{E(nome)} à venda em Araraquara</h1>{tag(c, "ofx ofd")}<div class="pr">{preco_html(c)}</div>{validade(c)}{selo_fipe(c)}{laudo(c)}{linha_fipe(c)}<div class="sp">{ficha}</div>

<a class="btn" href="{E(wa(f"Tenho interesse neste carro:\n🚗 *{nome}*\n💰 {preco_msg(c) or reais(c['valor'])}\n🔗 {SITE}/carro/{i}/"))}">Tenho interesse, chamar no WhatsApp</a>
<a class="btn o" id="simf" href="{E(wa(simular(c)))}" data-nome="{E(nome)}" data-preco="{reais(c['valor'])}" data-url="{SITE}/carro/{i}/">🏦 Simular financiamento</a><p class="nsim">Sujeito à análise de crédito do banco.</p>
<a class="btn o sm" id="shr" href="https://wa.me/?text={E(urllib.request.quote(amigo))}">Compartilhar</a></div></div>
<h2>Sobre o carro</h2><p class="desc">{E(c.get("description", ""))}</p>
{"<h2>Carros parecidos:</h2><div class='cars sim'>" + "".join(map(card, outros)) + "</div>" if outros else ""}</main>
<div class="zap"><b>{preco_html(c)}</b><a class="btn" href="{E(wa(f"Tenho interesse neste carro:\n🚗 *{nome}*\n💰 {preco_msg(c) or reais(c['valor'])}\n🔗 {SITE}/carro/{i}/"))}">Chamar no WhatsApp</a></div>
<script src="/sh.js"></script><script src="/sim.js"></script><script>if(matchMedia("(min-width:900px)").matches&&!location.hash)scrollTo(0,document.querySelector(".topo").getBoundingClientRect().top+scrollY-12);const s=document.getElementById("shr");s.onclick=e=>{{e.preventDefault();shAbrir(decodeURIComponent(s.href.split("text=")[1]),location.href.split("#")[0])}};const g=document.getElementById("gal"),n=document.getElementById("gc");if(n)g.onscroll=()=>n.textContent=Math.round(g.scrollLeft/(g.clientWidth||1))+1+" de "+g.children.length;const mv=d=>{{const t=g.children.length,w=g.clientWidth||1,a=Math.round(g.scrollLeft/w),k=((a+d)%t+t)%t;if(Math.abs(k-a)>1){{g.style.transition="opacity .15s";g.style.opacity=0;setTimeout(()=>{{g.scrollTo({{left:k*w,behavior:"instant"}});g.style.opacity=1}},150)}}else g.scrollTo({{left:k*w,behavior:"smooth"}})}},sp=document.getElementById("sfp");if(sp){{sp.onclick=()=>mv(-1);document.getElementById("sfn").onclick=()=>mv(1)}}</script>"""
    desc = f"{nome} por {reais(c['valor'])}, {c['kmtxt']}, câmbio {c.get('cambio', '').lower()}. Fale com Abner Franco pelo WhatsApp. Araraquara/SP."
    pagina(f"carro/{i}/", f"{nome} à venda em Araraquara | Ponte Car", desc, corpo, og_img=foto(c["image_link"], 1200), extra=extra)

def preparar(lista):
    baixar(sorted({fid(u) for c in lista for u in c["raw"] if fid(u)}))
    for c in lista:
        c["fotos"] = [foto(u, 1200) for u in c["raw"]]

if SO:
    alvo = [c for c in carros if c["id"] == SO]
    if not alvo:
        sys.exit(f"ERRO: carro {SO} não encontrado à venda na planilha.")
    preparar(alvo)
    pagina_carro(alvo[0])
    print("teste gerado:", SO)
    sys.exit(0)

if not carros:
    sys.exit("ERRO: nenhum carro válido na planilha. Nada foi apagado.")

preparar(carros)
for c in carros:
    pagina_carro(c)
# apaga as fotos de carros que saíram da planilha, para o site não crescer
usadas = {local(fid(u), w) for c in carros for u in c["raw"] if fid(u) for w in TAMS}
for nome_arq in os.listdir(FOTOS):
    if f"{FOTOS}/{nome_arq}" not in usadas:
        os.remove(f"{FOTOS}/{nome_arq}")
# cópia dos carros para a vitrine não depender da planilha a cada visita
def base(u):
    i = fid(u)
    return f"/{FOTOS}/{i}" if i and all(os.path.exists(local(i, w)) for w in TAMS) else foto(u, 1600)
json.dump([{"id": c["id"], "title": c["title"], "brand": c.get("brand", ""), "description": c.get("description", ""), "ano": c.get("ano", ""),
            "km": c.get("km", ""), "cambio": c.get("cambio", ""), "price": c["price"], **({"preco_oferta": f"{c['valor']} BRL", "oferta_ate": c["ate"]} if c["de"] else {}), **({"fipe": c["fipe_v"], "fipe_ref": c["fipe_m"]} if c["fipe_v"] else {}), "fotos": [base(u) for u in c["raw"]]} for c in reversed(carros)],
          open("carros.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
ok = {c["id"] for c in carros}
os.makedirs("carro", exist_ok=True)
for d in os.listdir("carro"):
    if d not in ok and os.path.isdir(f"carro/{d}"):
        shutil.rmtree(f"carro/{d}")

LANDS = [("carros-usados-araraquara/", "Carros usados à venda em Araraquara", lambda c: True,
          "Carros seminovos e usados à venda em Araraquara e região, selecionados por Abner Franco. Veja fotos, preços e fale direto pelo WhatsApp."),
         ("carros-automaticos/", "Carros automáticos à venda em Araraquara", lambda c: auto(c.get("cambio")),
          "Carros automáticos usados à venda em Araraquara: conforto no trânsito. Veja fotos, preços e fale direto pelo WhatsApp.")]
for cam, tit, f, desc in LANDS:
    lista = sorted(filter(f, carros), key=lambda c: c["valor"])
    corpo = f'<main class="in"><h1>{tit}</h1><p>{desc}</p><p>{len(lista)} carro(s) disponível(is) agora.</p><div class="cars">{"".join(map(card, lista))}</div><p><a class="btn" href="{E(wa("Não achei no site o carro que procuro.\n🚗 Procuro: "))}">Não achou? Me diga qual carro procura</a></p></main>'
    pagina(cam, f"{tit} | Ponte Car", desc, corpo)

hoje = datetime.now(timezone.utc).strftime("%Y-%m-%d")
urls = ["", "venda-turbo/", *[l[0] for l in LANDS], *[f"carro/{c['id']}/" for c in carros]]
open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                               + "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{hoje}</lastmod></url>\n" for u in urls + ["privacidade/"]) + "</urlset>\n")
json.dump({"carros": sorted(ok), "sem_foto": [c["id"] for c in carros if not c["fotos"]], "problemas": problemas},
          open("status.json", "w"), ensure_ascii=False, indent=1)
print("carros:", len(ok), "| problemas:", problemas)
