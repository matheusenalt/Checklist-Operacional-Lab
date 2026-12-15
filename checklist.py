"""Avalia inspeções fictícias no navegador a partir de regras do servidor."""
import argparse
from contextlib import closing
import json
import sqlite3
from urllib.parse import urlsplit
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


class Historico:
    def __init__(self, caminho):
        self.caminho = caminho
        with closing(sqlite3.connect(caminho)) as banco:
            banco.execute("""CREATE TABLE IF NOT EXISTS fichas (
                id INTEGER PRIMARY KEY,
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                ficha TEXT NOT NULL,
                resultado TEXT NOT NULL
            )""")

    def gravar(self, ficha, resultado):
        with closing(sqlite3.connect(self.caminho)) as banco, banco:
            banco.execute("INSERT INTO fichas(ficha, resultado) VALUES (?, ?)",
                          (json.dumps(ficha), json.dumps(resultado)))

    def listar(self):
        with closing(sqlite3.connect(self.caminho)) as banco:
            linhas = banco.execute("SELECT id, criado_em, resultado FROM fichas ORDER BY id DESC LIMIT 30")
            return [{"id": id_, "registrado_em": data, **json.loads(resultado)}
                    for id_, data, resultado in linhas]


class Handler(BaseHTTPRequestHandler):
    def send(self, status, kind, body):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def json(self, status, dados):
        self.send(status, "application/json; charset=utf-8", json.dumps(dados).encode())

    def do_GET(self):
        if self.path == "/historico":
            historico = getattr(self.server, "historico", None)
            try:
                self.json(200, historico.listar() if historico else [])
            except sqlite3.Error:
                self.json(503, {"erro": "Histórico temporariamente indisponível."})
            return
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
        origin = self.headers.get("Origin")
        host = self.headers.get("Host", "")
        endpoint = urlsplit("http://" + host)
        # O navegador só pode gravar fichas na instância local de onde abriu o formulário.
        if endpoint.hostname not in {"localhost", "127.0.0.1", "::1"} or (origin and origin != "http://" + host):
            self.json(403, {"erro": "Use a origem local do laboratório."})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            if self.headers.get_content_type() != "application/json" or not 0 < length <= 4096:
                raise ValueError("Envie uma ficha JSON de até 4 KiB.")
            ficha = json.loads(self.rfile.read(length))
            result, status = assess(ficha), 200
            historico = getattr(self.server, "historico", None)
            if historico:
                historico.gravar(ficha, result)
        except sqlite3.Error:
            result, status = {"erro": "Histórico temporariamente indisponível."}, 503
        except (ValueError, UnicodeError):
            result, status = {"erro": "Ficha inválida. Confira os campos."}, 400
        self.json(status, result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--porta", type=int, default=8080)
    parser.add_argument("--banco", type=Path, default=Path("checklist.sqlite3"))
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.porta), Handler) as server:
        server.historico = Historico(args.banco)
        server.serve_forever()
