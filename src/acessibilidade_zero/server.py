"""Servidor HTTP local do ARA 118 — só 127.0.0.1:1180, stdlib."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import pagina_html

LIMITE = 1024 * 1024


def criar_servidor(porta=core.PORTA):
    class Manipulador(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _json(self, status, dados):
            corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("content-type", "application/json; charset=utf-8")
            self.send_header("content-length", str(len(corpo)))
            self.send_header("cache-control", "no-store")
            self.end_headers()
            self.wfile.write(corpo)

        def do_GET(self):
            caminho = self.path.split("?")[0]
            if caminho == "/":
                corpo = pagina_html().encode("utf-8")
                self.send_response(200)
                self.send_header("content-type", "text/html; charset=utf-8")
                self.send_header("content-length", str(len(corpo)))
                self.send_header("cache-control", "no-store")
                self.end_headers()
                self.wfile.write(corpo)
            elif caminho == "/api/health":
                self._json(200, {"ok": True, "agente": core.AGENTE,
                                 "nome": "Acessibilidade do Zero",
                                 "versao": core.VERSAO, "porta": core.PORTA})
            elif caminho == "/api/demo":
                self._json(200, {"ok": True, "demo": core.demo()})
            else:
                self._json(404, {"ok": False, "erro": f"rota não encontrada: {caminho}"})

        def do_POST(self):
            caminho = self.path.split("?")[0]
            if caminho not in ("/api/auditar", "/api/contraste"):
                return self._json(404, {"ok": False, "erro": f"rota não encontrada: {caminho}"})
            try:
                tamanho = int(self.headers.get("content-length", 0))
                if tamanho > LIMITE:
                    raise core.ErroAcessibilidade("corpo grande demais")
                dados = json.loads(self.rfile.read(tamanho) or b"{}")
                if caminho == "/api/auditar":
                    self._json(200, {"ok": True, "auditoria": core.auditar(dados)})
                else:
                    razao = core.contraste(dados.get("texto"), dados.get("fundo"))
                    grande = bool(dados.get("grande", False))
                    self._json(200, {"ok": True, "contraste": razao,
                                     "nivel": core.nivel_contraste(razao, grande),
                                     "correcao": core.sugerir_correcao(
                                         dados.get("texto"), dados.get("fundo"))})
            except (core.ErroAcessibilidade, json.JSONDecodeError) as e:
                self._json(400, {"ok": False, "erro": str(e)})

    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta=core.PORTA):
    servidor = criar_servidor(porta)
    print(f"ARA 118 · Acessibilidade do Zero em http://127.0.0.1:{porta}/")
    print("Só nesta máquina. Ctrl+C para fechar.")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
