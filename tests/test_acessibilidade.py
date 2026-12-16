import json
import sys
import threading
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from acessibilidade_zero import core
from acessibilidade_zero.server import criar_servidor
from acessibilidade_zero.web import pagina_html


class TestContraste(unittest.TestCase):
    def test_preto_branco_e_21(self):
        self.assertEqual(core.contraste("#000000", "#FFFFFF"), 21.0)

    def test_mesma_cor_e_1(self):
        self.assertEqual(core.contraste("#2563EB", "#2563EB"), 1.0)

    def test_simetrico(self):
        self.assertEqual(core.contraste("#123456", "#FEDCBA"),
                         core.contraste("#FEDCBA", "#123456"))

    def test_cor_invalida(self):
        with self.assertRaises(core.ErroAcessibilidade):
            core.contraste("azul", "#FFFFFF")
        with self.assertRaises(core.ErroAcessibilidade):
            core.contraste(None, "#FFFFFF")

    def test_niveis(self):
        self.assertEqual(core.nivel_contraste(7.0), "AAA")
        self.assertEqual(core.nivel_contraste(4.5), "AA")
        self.assertEqual(core.nivel_contraste(4.49), "reprovado")
        self.assertEqual(core.nivel_contraste(3.0, grande=True), "AA")
        self.assertEqual(core.nivel_contraste(4.5, grande=True), "AAA")

    def test_correcao_atinge_meta(self):
        c = core.sugerir_correcao("#9CA3AF", "#FFFFFF")
        self.assertIsNotNone(c)
        self.assertGreaterEqual(core.contraste(c["cor"], "#FFFFFF"), 4.5)
        self.assertEqual(c["direcao"], "escurecer")

    def test_correcao_clareia_em_fundo_escuro(self):
        c = core.sugerir_correcao("#374151", "#111827")
        self.assertIsNotNone(c)
        self.assertEqual(c["direcao"], "clarear")
        self.assertGreaterEqual(core.contraste(c["cor"], "#111827"), 4.5)

    def test_sem_correcao_quando_ja_passa(self):
        self.assertIsNone(core.sugerir_correcao("#000000", "#FFFFFF"))


class TestAuditoria(unittest.TestCase):
    def test_alvos(self):
        self.assertTrue(core.avaliar_alvo(
            {"nome": "b", "largura_px": 48, "altura_px": 48})["aprovado"])
        pequeno = core.avaliar_alvo(
            {"nome": "i", "largura_px": 32, "altura_px": 32})
        self.assertFalse(pequeno["aprovado"])
        self.assertEqual(pequeno["veredito"], "pequeno demais")

    def test_demo_deterministica_e_com_problemas(self):
        d1, d2 = core.demo(), core.demo()
        self.assertEqual(d1, d2)
        aud = d1["auditoria"]
        self.assertLess(aud["nota"], 100)
        self.assertGreater(len(aud["problemas"]), 0)

    def test_auditoria_perfeita_nota_100(self):
        aud = core.auditar({
            "pares": [{"nome": "t", "texto": "#000000", "fundo": "#FFFFFF"}],
            "alvos": [{"nome": "b", "largura_px": 48, "altura_px": 48}],
            "fonte_base_px": 16})
        self.assertEqual(aud["nota"], 100)
        self.assertEqual(aud["problemas"], [])

    def test_entrada_invalida(self):
        with self.assertRaises(core.ErroAcessibilidade):
            core.auditar("não é objeto")
        with self.assertRaises(core.ErroAcessibilidade):
            core.auditar({"alvos": [{"nome": "x"}]})

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("<svg ", svg)
        self.assertIn("meta AA", svg)

    def test_pagina_tem_laboratorios(self):
        html = pagina_html()
        self.assertIn("Acessibilidade", html)
        self.assertIn('type="color"', html)
        self.assertIn('id="alvo"', html)
        self.assertIn("127.0.0.1:1180", html)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(dados["agente"], "ara118")
        self.assertEqual(dados["porta"], 1180)

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertTrue(json.loads(corpo)["ok"])
        _, html = self._get("/")
        self.assertIn("Laboratório de contraste", html)

    def test_post_auditar_e_contraste(self):
        for caminho, payload in [
                ("/api/auditar", core.demo_dados()),
                ("/api/contraste", {"texto": "#000000", "fundo": "#FFFFFF"})]:
            req = urllib.request.Request(
                f"http://127.0.0.1:{self.porta}{caminho}",
                data=json.dumps(payload).encode(),
                headers={"content-type": "application/json"}, method="POST")
            with urllib.request.urlopen(req) as r:
                self.assertTrue(json.loads(r.read())["ok"])


if __name__ == "__main__":
    unittest.main()
