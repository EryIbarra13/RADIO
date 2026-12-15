# Descarga el RSS de Google Noticias y guarda los titulares en noticias.json (sin dependencias externas).
import json, os, re, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

q = os.environ.get("NEWS_QUERY", "Ciudad Juárez")
lang = os.environ.get("NEWS_LANG", "es-419")
pais = os.environ.get("NEWS_COUNTRY", "MX")
url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
    {"q": q + " when:2d", "hl": lang, "gl": pais, "ceid": f"{pais}:{lang}"})
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
xml = urllib.request.urlopen(req, timeout=30).read()

noticias = []
for it in ET.fromstring(xml).iter("item"):
    t = (it.findtext("title") or "").strip()
    t = re.sub(r"\s-\s([^-]+)$", r", según \1", t)   # "Titular - Fuente" -> "Titular, según Fuente"
    if t and t not in noticias:
        noticias.append(t)
    if len(noticias) >= 20:
        break

if noticias:  # si falla la descarga no se borra lo anterior
    with open("noticias.json", "w", encoding="utf-8") as f:
        json.dump({"actualizado": datetime.now(timezone.utc).isoformat(), "noticias": noticias}, f, ensure_ascii=False, indent=1)
print(len(noticias), "titulares")
if not noticias:
    raise SystemExit("Google Noticias no devolvió titulares: revisa NEWS_QUERY o prueba más tarde")
