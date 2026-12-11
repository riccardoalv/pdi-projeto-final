"""Pagina local de teste: python3 web/servidor.py e abra http://127.0.0.1:8000
Nada sai do computador: o servidor so aceita conexoes locais e apaga a imagem apos analisar."""
import base64, json, os, subprocess, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
PORTA = int(os.environ.get("PORTA", 8000)); LIMITE = 40 * 2**20
EXEMPLOS = {"1": "midjourney-v5.png", "2": "real_kodak.png", "3": "stable-diffusion-xl.png", "4": "real_raise.png"}
TIPOS = [(b"\x89PNG", "png"), (b"\xff\xd8", "jpg"), (b"RIFF", "webp"), (b"II*\0", "tif"), (b"MM\0*", "tif"), (b"BM", "bmp")]

def analisar(dados):
    tipo = next((t for m, t in TIPOS if dados.startswith(m)), None)
    if not tipo: return {"erro": "Formato não reconhecido. Use PNG, JPEG, TIFF, BMP ou WebP."}
    with tempfile.TemporaryDirectory() as d:
        arq = Path(d) / f"entrada.{tipo}"; arq.write_bytes(dados)
        env = {**os.environ, "ARQ": str(arq), "SAIDA": d, "SRC": str(RAIZ / "src")}
        try:
            r = subprocess.run(["octave", "--no-gui", "-q", "--eval", "warning('off','all'); addpath(getenv('SRC')); analisar_web(getenv('ARQ'), getenv('SAIDA'));"],
                               capture_output=True, text=True, timeout=60, env=env, cwd=d)
        except subprocess.TimeoutExpired: return {"erro": "A análise demorou demais."}
        linha = next((l for l in r.stdout.splitlines() if l.startswith("{")), None)
        if not linha:
            msg = next((l[7:] for l in r.stderr.splitlines() if l.startswith("error: ")), "não foi possível ler a imagem")
            return {"erro": msg}
        j = json.loads(linha); j["tipo"] = tipo
        j["img"] = {n: "data:image/png;base64," + base64.b64encode((Path(d) / f"{n}.png").read_bytes()).decode() for n in ("recorte", "residuo", "espectro", "tophat", "picos")}
        return j

class H(BaseHTTPRequestHandler):
    def responde(self, corpo, tipo, cod=200):
        self.send_response(cod); self.send_header("Content-Type", tipo); self.send_header("Content-Length", str(len(corpo))); self.end_headers(); self.wfile.write(corpo)
    def local(self): return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")
    def do_GET(self):
        if not self.local(): return self.responde(b"", "text/plain", 403)
        if self.path == "/": return self.responde((RAIZ / "web/index.html").read_bytes(), "text/html; charset=utf-8")
        if self.path.startswith("/exemplo/") and self.path[9:] in EXEMPLOS: return self.responde((RAIZ / "exemplos" / EXEMPLOS[self.path[9:]]).read_bytes(), "image/png")
        self.responde(b"", "text/plain", 404)
    def do_POST(self):
        o = self.headers.get("Origin")
        if not self.local() or (o and o.split("//")[-1].split(":")[0] not in ("127.0.0.1", "localhost")): return self.responde(b"", "text/plain", 403)
        n = int(self.headers.get("Content-Length") or 0)
        if self.path != "/analisar" or not 0 < n <= LIMITE: j = {"erro": "Arquivo vazio ou maior que 40 MB."}
        else: j = analisar(self.rfile.read(n))
        self.responde(json.dumps(j).encode(), "application/json")
    def log_message(self, *a): pass

if __name__ == "__main__":
    print(f"Abra http://127.0.0.1:{PORTA}  (Ctrl+C para parar)", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORTA), H).serve_forever()
