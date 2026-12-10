# Gera /carro/<id>/index.html com prévia (Open Graph) de cada carro à venda na planilha.
import csv, io, html, json, os, re, shutil, urllib.request
CSV = "https://docs.google.com/spreadsheets/d/1Vyo3iGaCzf5rlRQvvZaJQoKGjZJj_vhDrB7Zqvh1DME/gviz/tq?tqx=out:csv&sheet=Carros"
SITE = "https://pontecar.com.br"
rows = list(csv.DictReader(io.StringIO(urllib.request.urlopen(CSV, timeout=60).read().decode("utf-8"))))
def img(u):
    m = re.search(r"drive\.google\.com/.*?(?:[?&]id=|/d/)([\w-]{20,})", u or "")
    return f"https://lh3.googleusercontent.com/d/{m.group(1)}=w1200" if m else (u or f"{SITE}/og.jpg")
def preco(p):
    n = re.sub(r"[^\d]", "", (p or "").split(".")[0])
    return "R$ " + f"{int(n):,}".replace(",", ".") if n else ""
os.makedirs("carro", exist_ok=True)
ok = set()
for r in rows:
    i = (r.get("id") or "").strip()
    if not re.fullmatch(r"[\w-]+", i) or (r.get("availability") or "").strip() == "out of stock":
        continue
    ok.add(i)
    t = html.escape(f"{r.get('title','')} {r.get('ano','')} | {preco(r.get('price'))}".strip(" |"))
    d = html.escape(" ".join((r.get("description") or "").split())[:180])
    dest = f"{SITE}/#carro-{i}"
    num = lambda v: re.sub(r"[^\d]", "", (v or "").split(".")[0] if "BRL" in (v or "") else (v or ""))
    ld = {"@context": "https://schema.org", "@type": "Car", "name": f"{r.get('title','')} {r.get('ano','')}".strip(),
          "brand": {"@type": "Brand", "name": r.get("brand", "")}, "vehicleModelDate": (r.get("ano") or "")[:4],
          "vehicleTransmission": r.get("cambio", ""), "itemCondition": "https://schema.org/UsedCondition",
          "image": img(r.get("image_link")), "url": f"{SITE}/carro/{i}/", "description": " ".join((r.get("description") or "").split())[:500],
          "offers": {"@type": "Offer", "price": num(r.get("price")), "priceCurrency": "BRL", "availability": "https://schema.org/InStock", "url": f"{SITE}/carro/{i}/"}}
    if num(r.get("km")): ld["mileageFromOdometer"] = {"@type": "QuantitativeValue", "value": num(r.get("km")), "unitCode": "KMT"}
    ldj = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    page = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>{t} · Ponte Car</title>
<meta property="og:type" content="website"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}">
<meta property="og:image" content="{html.escape(img(r.get('image_link')))}"><meta property="og:url" content="{SITE}/carro/{i}/">
<script type="application/ld+json">{ldj}</script>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="0;url={dest}">
<script>location.replace("{dest}")</script></head><body><a href="{dest}">Ver o carro na Ponte Car</a></body></html>
"""
    os.makedirs(f"carro/{i}", exist_ok=True)
    open(f"carro/{i}/index.html", "w", encoding="utf-8").write(page)
for d in os.listdir("carro"):
    if d not in ok and os.path.isdir(f"carro/{d}"):
        shutil.rmtree(f"carro/{d}")
print("carros:", sorted(ok))
