"""Avalia inspeções fictícias no navegador a partir de regras do servidor."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
RULES = (("inventory", "Inventário conferido"), ("evidence", "Evidência anexada ao registro fictício"),
         ("review", "Revisão prevista"))
VALUES = {"ok", "pendente", "não se aplica"}


def assess(entries):
    if not isinstance(entries, dict) or set(entries) != {key for key, _ in RULES}:
        raise ValueError("Preencha todos os itens da inspeção.")
    if any(not isinstance(value, str) or value not in VALUES for value in entries.values()):
        raise ValueError("Use os estados previstos na ficha.")
    pending = [label for key, label in RULES if entries[key] == "pendente"]
    return {"estado": "revisar" if pending else "validado", "pendencias": pending}


class Handler(BaseHTTPRequestHandler):
    def send(self, status, kind, body):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        assets = {"/": ("index.html", "text/html; charset=utf-8"),
                  "/app.js": ("app.js", "text/javascript; charset=utf-8")}
        if self.path not in assets:
            self.send_error(404)
            return
        file, kind = assets[self.path]
        self.send(200, kind, (ROOT / file).read_bytes())

    def do_POST(self):
        if self.path != "/avaliar":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            if self.headers.get_content_type() != "application/json" or not 0 < length <= 4096:
                raise ValueError("Envie uma ficha JSON de até 4 KiB.")
            result, status = assess(json.loads(self.rfile.read(length))), 200
        except (ValueError, UnicodeError):
            result, status = {"erro": "Ficha inválida. Confira os campos."}, 400
        self.send(status, "application/json; charset=utf-8", json.dumps(result).encode())


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
