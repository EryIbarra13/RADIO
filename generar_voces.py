# Pregraba con tu Space de Hugging Face todas las frases FIJAS de Jhony (saludos, cierres, bromas,
# comentarios, identificaciones de estación) y las guarda en voz/ + voz/manifest.json.
# Así la radio solo gasta cuota de ZeroGPU en lo que cambia: noticias y clima.
#
# Uso:  pip install gradio_client
#       (Mac/Linux)  export HF_TOKEN=hf_...      (Windows PowerShell)  $env:HF_TOKEN="hf_..."
#       python3 generar_voces.py          # genera lo que falte (se puede repetir: retoma donde se quedó)
#       python3 generar_voces.py --lista  # solo muestra cuántas frases hay, sin llamar al Space
# El token se lee de la variable de entorno; nunca lo escribas en un archivo del repositorio.
import hashlib, json, os, re, shutil, sys, time, wave

try:
    html = open("index.html", encoding="utf-8").read()
except FileNotFoundError:
    sys.exit("✗ No encuentro index.html. Este script debe estar en la raíz del repositorio, junto a index.html.")
lista = lambda n: json.loads(re.search(r"const " + n + r"=(\[.*?\]);\n", html, re.S).group(1))
def cfg_s(k):
    # busca CLAVE:"valor" o CLAVE:número ignorando lo que esté dentro de comentarios //
    for m in re.finditer(k + r':("([^"]*)"|(-?[\d.]+))', html):
        ini = html.rfind("\n", 0, m.start()) + 1
        if "//" in html[ini:m.start()]:
            continue
        return m.group(2) if m.group(2) is not None else m.group(3)
    sys.exit(f"✗ No encuentro {k} en el bloque CONFIG de index.html.")

try:
    G = lista("G")
    lista("ID_TPL")
except AttributeError:
    sys.exit("✗ Tu index.html es una versión anterior (no tiene ID_TPL/COMENTARIOS fijos). Sube la versión actualizada de index.html y vuelve a ejecutar.")
OUTRO = json.loads(re.search(r'const OUTRO_TPL=("[^"]*");', html).group(1))
textos = lista("SALUDOS") + lista("CIERRES") + lista("BROMAS") + lista("COMENTARIOS")
for nombre, freq, *_ in G:
    for tpl in lista("ID_TPL") + [OUTRO]:
        textos.append(tpl.replace("{n}", nombre).replace("{f}", f"{freq:.1f}"))
textos = list(dict.fromkeys(textos))
print(len(textos), "frases fijas")
if "--lista" in sys.argv:
    print("HF_SPACE =", repr(cfg_s("HF_SPACE")), "| voz =", cfg_s("HF_VOZ"), "| tono =", cfg_s("HF_TONO"), "| index =", cfg_s("HF_INDEX"), "| metodo =", cfg_s("HF_METODO"))
    sys.exit()

from gradio_client import Client
space, voz = cfg_s("HF_SPACE"), cfg_s("HF_VOZ")
if not space:
    sys.exit("✗ HF_SPACE está vacío en index.html (debe ser usuario/nombre-del-space).")
tono, idx, met = float(cfg_s("HF_TONO")), float(cfg_s("HF_INDEX")), cfg_s("HF_METODO")
tok = os.environ.get("HF_TOKEN") or None
print("Space:", space, "| voz:", voz, "| token:", "definido" if tok else "NO definido (falta el secreto HF_TOKEN)")
try:
    try:
        cli = Client(space, token=tok)
    except TypeError:
        cli = Client(space, hf_token=tok)
except Exception as e:
    sys.exit(f"✗ No se pudo conectar al Space: {str(e)[:300]}\n  Si es privado, crea el secreto HF_TOKEN (Settings → Secrets and variables → Actions) con un token válido.")

os.makedirs("voz", exist_ok=True)
mf = "voz/manifest.json"
man = json.load(open(mf, encoding="utf-8")) if os.path.exists(mf) else {}
for i, t in enumerate(textos, 1):
    if t in man and os.path.exists(man[t]["f"]):
        continue
    print(f"[{i}/{len(textos)}] {t[:60]}")
    try:
        res = cli.predict(texto=t, voz_base=voz, tono=tono, index_rate=idx, metodo=met, api_name="/generar")
    except Exception as e:
        msg = str(e)
        print("  ✗", msg[:200])
        if "zerogpu" in msg.lower() or "quota" in msg.lower():
            print("Cuota agotada. Vuelve a ejecutar el script más tarde: retoma donde se quedó.")
            break
        continue
    src = res[0] if isinstance(res, (list, tuple)) else res
    if isinstance(src, dict):
        src = src.get("path") or src.get("value")
    ext = os.path.splitext(src)[1] or ".wav"
    ruta = "voz/" + hashlib.sha1(t.encode()).hexdigest()[:12] + ext
    shutil.copy(src, ruta)
    d = None
    if ext == ".wav":
        try:
            with wave.open(ruta) as w:
                d = round(w.getnframes() / w.getframerate(), 2)
        except Exception:
            pass
    man[t] = {"f": ruta, "d": d}
    json.dump(man, open(mf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    time.sleep(1)
print(sum(1 for t in textos if t in man), "de", len(textos), "listas en voz/")
