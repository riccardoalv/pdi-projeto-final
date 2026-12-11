"""Baixa pares RAISE-1k / Synthbuster e salva o recorte central 512x512 (sem reamostrar) em PNG.
Uso: python3 baixar_dados.py <destino> [n_ids]"""
import bisect, concurrent.futures as cf, csv, io, os, random, sys, time, urllib.request, zipfile, zlib, struct
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ZURL = "https://zenodo.org/api/records/10066460/files/synthbuster.zip/content"
RAISE = "http://loki.disi.unitn.it/RAISE/getFile.php?p=1k"
GER = ["stable-diffusion-1-4", "stable-diffusion-xl", "midjourney-v5", "dalle3"]
LADO = 512
OUT = sys.argv[1]; NIDS = int(sys.argv[2]) if len(sys.argv) > 2 else 150

def baixar(url, a=None, b=None, tent=4):
    for t in range(tent):
        try:
            h = {"Range": f"bytes={a}-{b}"} if a is not None else {}
            d = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=90).read()
            if a is not None and len(d) != b - a + 1: raise IOError("curto")
            return d
        except Exception:
            if t == tent - 1: raise
            time.sleep(2 * t + 1)

class RF(io.RawIOBase):
    def __init__(s):
        s.pos = 0
        r = urllib.request.urlopen(urllib.request.Request(ZURL, headers={"Range": "bytes=0-0"}))
        s.size = int(r.headers["Content-Range"].split("/")[1])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.pos
    def seek(s, o, w=0): s.pos = [0, s.pos, s.size][w] + o; return s.pos
    def readinto(s, b):
        n = min(len(b), s.size - s.pos)
        if n <= 0: return 0
        d = baixar(ZURL, s.pos, s.pos + n - 1); b[:n] = d; s.pos += n; return n

def salvar(dados, dst):
    im = Image.open(io.BytesIO(dados)); modo = im.mode; im = im.convert("RGB")
    w, h = im.size
    if min(w, h) < LADO: return f"pequena {im.size}"
    # deslocamento multiplo de 8: preserva o alinhamento com a grade do decodificador
    x, y = (w - LADO) // 2 // 8 * 8, (h - LADO) // 2 // 8 * 8
    im.crop((x, y, x + LADO, y + LADO)).save(dst + ".part", "PNG"); os.replace(dst + ".part", dst)
    return f"ok {w}x{h} {modo}"

def tarefa(t):
    nome, dst, f = t
    if os.path.exists(dst): return "ok cache"
    try: return salvar(f(), dst)
    except Exception as e: return f"ERRO {nome} {e!r}"[:150]

z = zipfile.ZipFile(io.BufferedReader(RF(), 1 << 20))
info = {i.filename: i for i in z.infolist()}
def do_zip(i):
    h = baixar(ZURL, i.header_offset, i.header_offset + 29)
    a, b = struct.unpack("<HH", h[26:30]); ini = i.header_offset + 30 + a + b
    d = baixar(ZURL, ini, ini + i.compress_size - 1)
    return d if i.compress_type == 0 else zlib.decompress(d, -15)

c = zipfile.ZipFile(io.BytesIO(baixar(RAISE))).read("RAISE_1k.csv").decode("utf8", "replace")
links = {r["File"]: r["TIFF"] for r in csv.DictReader(io.StringIO(c))}
ids = sorted(i for i in links if all(f"synthbuster/{g}/{i}.png" in info for g in GER))
random.Random(42).shuffle(ids); ids = ids[:NIDS]
print("ids", len(ids), flush=True)
real, syn = [], []
for g in GER + ["real_raise"]: os.makedirs(f"{OUT}/{g}", exist_ok=True)
for i in ids:
    real.append((i, f"{OUT}/real_raise/{i}.png", lambda u=links[i]: baixar(u)))
    for g in GER:
        syn.append((i, f"{OUT}/{g}/{i}.png", lambda e=info[f"synthbuster/{g}/{i}.png"]: do_zip(e)))
with cf.ThreadPoolExecutor(10) as A, cf.ThreadPoolExecutor(8) as B:
    fs = [A.submit(tarefa, t) for t in real] + [B.submit(tarefa, t) for t in syn]
    for k, f in enumerate(cf.as_completed(fs)):
        r = f.result()
        if k % 20 == 0 or not r.startswith("ok"): print(k, r, flush=True)
print("FIM")
