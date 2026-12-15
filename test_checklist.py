import json
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from checklist import Handler, ThreadingHTTPServer, assess


class TestChecklist(unittest.TestCase):
    def test_decisao(self):
        self.assertEqual(assess({"inventory": "ok", "evidence": "pendente", "review": "ok"})["estado"], "revisar")
        with self.assertRaises(ValueError):
            assess({"inventory": "ok", "evidence": ["ok"], "review": "ok"})

    def test_api(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = Thread(target=server.serve_forever)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}"
                with urlopen(base, timeout=2) as home:
                    self.assertIn("Checklist operacional", home.read().decode())
                def request(values):
                    return urlopen(Request(base + "/avaliar", json.dumps(values).encode(),
                                           {"Content-Type": "application/json"}), timeout=2)
                with request({"inventory": "ok", "evidence": "ok", "review": "não se aplica"}) as response:
                    self.assertEqual(json.load(response), {"estado": "validado", "pendencias": []})
                with self.assertRaises(HTTPError) as error:
                    request({"inventory": "desconhecido"})
                self.assertEqual(error.exception.code, 400)
            finally:
                server.shutdown()
                thread.join()

    def test_historico_persiste_apos_reabrir(self):
        from pathlib import Path
        import tempfile

        from checklist import Historico

        with tempfile.TemporaryDirectory() as temp:
            caminho = Path(temp) / "historico.sqlite3"
            ficha = {"inventory": "ok", "evidence": "pendente", "review": "ok"}
            Historico(caminho).gravar(ficha, assess(ficha))
            self.assertEqual(Historico(caminho).listar()[0]["estado"], "revisar")
