import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from habitos.cli import main
from habitos.core import (REFERENCIA_DEMO, ErroHabitos, adicionar_habito, analisar,
                          carregar, dados_demo, grade_ano, grade_mes, marcar,
                          melhor_sequencia, salvar, sequencia_atual, slugify, validar)
from habitos.grafico import gerar_svg
from habitos.report import relatorio
from habitos.server import Estado, criar_servidor

REF = date(2026, 12, 14)


def simples(datas, inicio="2026-12-01"):
    return validar({"habitos": [{"id": "ler", "nome": "Ler", "cor": "#2e7d4f",
                                 "inicio": inicio}],
                    "registros": {"ler": datas}})


class TestSequencias(unittest.TestCase):
    def test_atual_com_hoje_feito(self):
        feitos = {date(2026, 12, d) for d in (11, 12, 13, 14)}
        self.assertEqual(sequencia_atual(feitos, REF), 4)

    def test_atual_hoje_pendente_conta_ate_ontem(self):
        feitos = {date(2026, 12, d) for d in (11, 12, 13)}
        self.assertEqual(sequencia_atual(feitos, REF), 3)

    def test_atual_quebrada(self):
        feitos = {date(2026, 12, 10), date(2026, 12, 11)}
        self.assertEqual(sequencia_atual(feitos, REF), 0)

    def test_melhor_sequencia(self):
        feitos = {date(2026, 1, d) for d in (1, 2, 3, 5, 6, 7, 8, 10)}
        self.assertEqual(melhor_sequencia(feitos), 4)
        self.assertEqual(melhor_sequencia(set()), 0)


class TestAnalise(unittest.TestCase):
    def test_adesao_janelas(self):
        dados = simples([f"2026-12-{d:02d}" for d in range(1, 15)])
        h = analisar(dados, REF)["habitos"][0]
        self.assertEqual(h["adesao_7d"], {"feitos": 7, "dias": 7, "percentual": 100.0})
        # Janela de 30d é cortada pelo início do hábito (14 dias).
        self.assertEqual(h["adesao_30d"]["dias"], 14)
        self.assertEqual(h["adesao_total"]["percentual"], 100.0)
        self.assertTrue(h["feito_hoje"])
        self.assertEqual(h["falhas_30d"], [])

    def test_falhas_e_ultimo_dia(self):
        dados = simples(["2026-12-01", "2026-12-03"])
        h = analisar(dados, REF)["habitos"][0]
        self.assertEqual(h["ultimo_dia"], "2026-12-03")
        self.assertEqual(h["dias_desde_ultimo"], 11)
        self.assertEqual(h["falhas_30d"][0], "2026-12-14")
        self.assertNotIn("2026-12-03", h["falhas_30d"])

    def test_registros_futuros_ignorados_na_analise(self):
        dados = simples(["2026-12-14", "2026-12-25"])
        h = analisar(dados, REF)["habitos"][0]
        self.assertEqual(h["total_feitos"], 1)

    def test_demo_ancoras(self):
        a = analisar(dados_demo(), REFERENCIA_DEMO)
        por_id = {h["id"]: h for h in a["habitos"]}
        self.assertEqual(por_id["ler"]["sequencia_atual"], 22)
        self.assertEqual(por_id["caminhar"]["sequencia_atual"], 15)
        self.assertEqual(por_id["meditar"]["sequencia_atual"], 15)
        self.assertEqual(por_id["escrever"]["sequencia_atual"], 9)
        self.assertEqual(por_id["sem-acucar"]["sequencia_atual"], 4)
        self.assertFalse(por_id["sem-acucar"]["feito_hoje"])
        self.assertEqual(por_id["ler"]["adesao_30d"]["percentual"], 93.3)
        self.assertEqual(a["resumo"]["feitos_hoje"], 4)
        self.assertEqual(a["resumo"]["adesao_media_30d"], 92.0)
        self.assertEqual(a["resumo"]["total_registros"], 1326)

    def test_demo_deterministica(self):
        self.assertEqual(dados_demo(), dados_demo())

    def test_relatorio(self):
        texto = relatorio(analisar(dados_demo(), REFERENCIA_DEMO))
        self.assertIn("22 d", texto)
        self.assertIn("Ainda falta hoje: Sem açúcar.", texto)
        self.assertIn("92,0%", texto)


class TestGrade(unittest.TestCase):
    def test_grade_ano_demo(self):
        g = grade_ano(dados_demo(), "ler", 2026, REFERENCIA_DEMO)
        self.assertEqual(len(g["celulas"]), 365)
        self.assertEqual(g["feitos_no_ano"], 301)
        self.assertEqual(g["dias_decorridos"], 348)
        self.assertEqual(g["adesao_ano"], 86.5)
        hoje = [c for c in g["celulas"] if c["hoje"]]
        self.assertEqual(hoje[0]["data"], "2026-12-14")
        self.assertTrue(hoje[0]["feito"])
        self.assertTrue(all(c["futuro"] for c in g["celulas"] if c["data"] > "2026-12-14"))

    def test_grade_ano_bissexto(self):
        g = grade_ano(simples([], "2024-01-01"), "ler", 2024, date(2024, 12, 31))
        self.assertEqual(len(g["celulas"]), 366)

    def test_grade_habito_desconhecido(self):
        with self.assertRaises(ErroHabitos):
            grade_ano(dados_demo(), "nada", 2026, REF)

    def test_grade_mes(self):
        m = grade_mes(dados_demo(), 2026, 12, REFERENCIA_DEMO)
        self.assertEqual(len(m["dias"]), 31)
        self.assertEqual(m["primeiro_dia_semana"], 1)  # 01/12/2026 é terça
        dia14 = m["dias"][13]
        self.assertTrue(dia14["hoje"])
        self.assertEqual(sorted(dia14["feitos"]),
                         ["caminhar", "escrever", "ler", "meditar"])


class TestValidacaoEMarcacao(unittest.TestCase):
    def test_slug(self):
        self.assertEqual(slugify("Sem açúcar!"), "sem-acucar")
        with self.assertRaises(ErroHabitos):
            slugify("!!!")

    def test_validacao_erros(self):
        with self.assertRaises(ErroHabitos):
            validar({"habitos": [], "registros": {}})
        with self.assertRaises(ErroHabitos):  # id duplicado
            validar({"habitos": [{"id": "a", "nome": "A"}, {"id": "a", "nome": "B"}]})
        with self.assertRaises(ErroHabitos):  # cor inválida
            validar({"habitos": [{"id": "a", "nome": "A", "cor": "verde"}]})
        with self.assertRaises(ErroHabitos):  # registro órfão
            validar({"habitos": [{"id": "a", "nome": "A"}], "registros": {"b": []}})
        with self.assertRaises(ErroHabitos):  # data inválida
            validar({"habitos": [{"id": "a", "nome": "A"}],
                     "registros": {"a": ["14/12/2026"]}})

    def test_marcar_e_desmarcar(self):
        dados = simples([])
        dados, mudou = marcar(dados, "ler", "2026-12-14", True, referencia=REF)
        self.assertTrue(mudou)
        dados, mudou = marcar(dados, "ler", "2026-12-14", True, referencia=REF)
        self.assertFalse(mudou)  # idempotente
        dados, mudou = marcar(dados, "ler", "2026-12-14", False, referencia=REF)
        self.assertTrue(mudou)
        self.assertEqual(dados["registros"]["ler"], [])

    def test_marcar_futuro_e_desconhecido(self):
        with self.assertRaises(ErroHabitos):
            marcar(simples([]), "ler", "2026-12-15", True, referencia=REF)
        with self.assertRaises(ErroHabitos):
            marcar(simples([]), "nada", "2026-12-14", True, referencia=REF)

    def test_adicionar(self):
        dados, hid = adicionar_habito(simples([]), "Tocar violão", "#123abc")
        self.assertEqual(hid, "tocar-violao")
        with self.assertRaises(ErroHabitos):
            adicionar_habito(dados, "Tocar violão")

    def test_salvar_carregar_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "habitos.json"
            salvar(dados_demo(), caminho)
            self.assertEqual(carregar(caminho), dados_demo())
            caminho.write_text("{quebrado", encoding="utf-8")
            with self.assertRaises(ErroHabitos):
                carregar(caminho)
            with self.assertRaises(ErroHabitos):
                carregar(Path(tmp) / "nao-existe.json")


class TestGraficoECli(unittest.TestCase):
    def test_svg_deterministico_e_conteudo(self):
        svg1 = gerar_svg(dados_demo(), REFERENCIA_DEMO)
        svg2 = gerar_svg(dados_demo(), REFERENCIA_DEMO)
        self.assertEqual(svg1, svg2)
        self.assertIn("grade de 2026", svg1)
        self.assertIn("301 adesivos em 348 dias", svg1)
        self.assertIn("Ler 20 minutos", svg1)

    def test_cli_demo_e_help(self):
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["help"]), 0)
        self.assertEqual(main(["comando-que-nao-existe"]), 2)

    def test_cli_fluxo_arquivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            arquivo = str(Path(tmp) / "meus.json")
            self.assertEqual(main(["adicionar", arquivo, "Ler 20 minutos"]), 0)
            hoje = date.today().isoformat()
            self.assertEqual(main(["marcar", arquivo, "ler-20-minutos", hoje]), 0)
            self.assertEqual(main(["listar", arquivo]), 0)
            self.assertEqual(main(["analise", arquivo]), 0)
            saida = str(Path(tmp) / "g.svg")
            self.assertEqual(main(["grafico", saida, "--arquivo", arquivo]), 0)
            self.assertIn("<svg", Path(saida).read_text(encoding="utf-8"))


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.arquivo = Path(cls.tmp.name) / "habitos.json"
        estado = Estado(dados_demo(), arquivo=cls.arquivo, referencia=REFERENCIA_DEMO)
        cls.servidor = criar_servidor(estado, porta=0)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()
        cls.tmp.cleanup()

    def _pedir(self, caminho, metodo="GET", corpo=None):
        dados = json.dumps(corpo).encode() if corpo is not None else None
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{caminho}", data=dados, method=metodo,
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read().decode("utf-8")

    def test_pagina(self):
        codigo, corpo = self._pedir("/")
        self.assertEqual(codigo, 200)
        self.assertIn("calendário de parede", corpo)
        self.assertNotIn("http://cdn", corpo)
        self.assertNotIn("https://fonts", corpo)

    def test_api_resumo_mes_grade(self):
        codigo, corpo = self._pedir("/api/resumo")
        self.assertEqual(codigo, 200)
        self.assertEqual(json.loads(corpo)["resumo"]["feitos_hoje"], 4)
        codigo, corpo = self._pedir("/api/mes?ano=2026&mes=12")
        self.assertEqual(json.loads(corpo)["dias"][13]["data"], "2026-12-14")
        codigo, corpo = self._pedir("/api/grade?habito=ler&ano=2026")
        self.assertEqual(json.loads(corpo)["feitos_no_ano"], 301)

    def test_api_erros(self):
        self.assertEqual(self._pedir("/api/grade?habito=nada")[0], 404)
        self.assertEqual(self._pedir("/api/grade")[0], 400)
        self.assertEqual(self._pedir("/api/mes?mes=13")[0], 400)
        self.assertEqual(self._pedir("/nada")[0], 404)
        self.assertEqual(self._pedir("/api/resumo", metodo="DELETE")[0], 405)
        self.assertEqual(self._pedir("/api/resumo", metodo="POST", corpo={})[0], 405)

    def test_api_marcar_persiste(self):
        codigo, corpo = self._pedir("/api/marcar", metodo="POST",
                                    corpo={"habito": "sem-acucar",
                                           "data": "2026-12-14", "feito": True})
        self.assertEqual(codigo, 200)
        self.assertTrue(json.loads(corpo)["mudou"])
        gravado = carregar(self.arquivo)
        self.assertIn("2026-12-14", gravado["registros"]["sem-acucar"])
        # Desfaz para não contaminar os outros testes.
        codigo, _ = self._pedir("/api/marcar", metodo="POST",
                                corpo={"habito": "sem-acucar",
                                       "data": "2026-12-14", "feito": False})
        self.assertEqual(codigo, 200)

    def test_api_marcar_erros(self):
        self.assertEqual(self._pedir("/api/marcar", metodo="POST",
                                     corpo={"habito": "nada", "data": "2026-12-14"})[0], 404)
        self.assertEqual(self._pedir("/api/marcar", metodo="POST",
                                     corpo={"habito": "ler", "data": "2026-12-25"})[0], 400)
        self.assertEqual(self._pedir("/api/marcar", metodo="POST",
                                     corpo={"habito": "ler", "data": "ontem"})[0], 400)


if __name__ == "__main__":
    unittest.main()
