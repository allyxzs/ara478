"""Servidor web local do ARA 478 Hábitos — só 127.0.0.1, porta 4780."""
from __future__ import annotations

import json
import threading
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .core import ErroHabitos, analisar, grade_ano, grade_mes, marcar, parse_data, salvar
from .web import PAGINA

HOST = "127.0.0.1"
PORTA = 4780


class Estado:
    """Dados em memória + arquivo local onde as marcações são gravadas."""

    def __init__(self, dados, arquivo=None, referencia=None):
        self.dados = dados
        self.arquivo = Path(arquivo) if arquivo else None
        self.referencia = referencia  # None = hoje de verdade
        self.trava = threading.Lock()

    def hoje(self):
        return self.referencia or date.today()

    def marcar(self, hid, dia, feito):
        with self.trava:
            novos, mudou = marcar(self.dados, hid, dia, feito, referencia=self.hoje())
            self.dados = novos
            if self.arquivo is not None:
                salvar(self.dados, self.arquivo)
            return mudou


def _inteiro(params, nome, padrao=None):
    bruto = params.get(nome, [None])[0]
    if bruto is None:
        if padrao is None:
            raise ErroHabitos(f"parâmetro obrigatório ausente: {nome}")
        return padrao
    try:
        return int(bruto)
    except ValueError:
        raise ErroHabitos(f"parâmetro {nome} deve ser inteiro: {bruto!r}") from None


def fazer_handler(estado):
    class Handler(BaseHTTPRequestHandler):
        server_version = "ARA478/1.0"

        def log_message(self, *args):  # silêncio: ferramenta pessoal
            pass

        def _json(self, codigo, objeto):
            corpo = json.dumps(objeto, ensure_ascii=False).encode("utf-8")
            self.send_response(codigo)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def _erro(self, codigo, mensagem):
            self._json(codigo, {"erro": mensagem})

        def do_GET(self):
            rota = urlparse(self.path)
            params = parse_qs(rota.query)
            try:
                if rota.path == "/":
                    corpo = PAGINA.encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(corpo)))
                    self.end_headers()
                    self.wfile.write(corpo)
                elif rota.path == "/api/resumo":
                    ref = params.get("data", [None])[0]
                    referencia = parse_data(ref) if ref else estado.hoje()
                    self._json(200, analisar(estado.dados, referencia))
                elif rota.path == "/api/habitos":
                    self._json(200, {"habitos": analisar(estado.dados, estado.hoje())["habitos"]})
                elif rota.path == "/api/mes":
                    hoje = estado.hoje()
                    ano = _inteiro(params, "ano", hoje.year)
                    mes = _inteiro(params, "mes", hoje.month)
                    self._json(200, grade_mes(estado.dados, ano, mes, estado.hoje()))
                elif rota.path == "/api/grade":
                    hid = params.get("habito", [None])[0]
                    if not hid:
                        raise ErroHabitos("parâmetro obrigatório ausente: habito")
                    ano = _inteiro(params, "ano", estado.hoje().year)
                    try:
                        grade = grade_ano(estado.dados, hid, ano, estado.hoje())
                    except ErroHabitos as exc:
                        if "desconhecido" in str(exc):
                            return self._erro(404, str(exc))
                        raise
                    self._json(200, grade)
                else:
                    self._erro(404, f"rota não encontrada: {rota.path}")
            except ErroHabitos as exc:
                self._erro(400, str(exc))

        def do_POST(self):
            rota = urlparse(self.path)
            if rota.path != "/api/marcar":
                if rota.path.startswith("/api/") or rota.path == "/":
                    return self._erro(405, f"método não permitido: POST {rota.path}")
                return self._erro(404, f"rota não encontrada: {rota.path}")
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                return self._erro(400, "Content-Length inválido")
            if tamanho <= 0 or tamanho > 65536:
                return self._erro(400, "corpo JSON ausente ou grande demais")
            try:
                corpo = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                return self._erro(400, "corpo não é JSON válido")
            if not isinstance(corpo, dict):
                return self._erro(400, "corpo deve ser um objeto JSON")
            hid, dia, feito = corpo.get("habito"), corpo.get("data"), corpo.get("feito", True)
            if not isinstance(hid, str) or not hid:
                return self._erro(400, "campo 'habito' obrigatório")
            if not isinstance(feito, bool):
                return self._erro(400, "campo 'feito' deve ser true ou false")
            try:
                dia = parse_data(dia)
            except ErroHabitos as exc:
                return self._erro(400, str(exc))
            if hid not in estado.dados["registros"]:
                return self._erro(404, f"hábito desconhecido: {hid}")
            try:
                mudou = estado.marcar(hid, dia, feito)
            except ErroHabitos as exc:
                return self._erro(400, str(exc))
            self._json(200, {"ok": True, "mudou": mudou, "habito": hid,
                             "data": dia.isoformat(), "feito": feito,
                             "resumo": analisar(estado.dados, estado.hoje())["resumo"]})

        def _metodo_nao_permitido(self):
            self._erro(405, f"método não permitido: {self.command}")

        do_PUT = _metodo_nao_permitido
        do_DELETE = _metodo_nao_permitido
        do_PATCH = _metodo_nao_permitido

    return Handler


def criar_servidor(estado, porta=PORTA):
    return ThreadingHTTPServer((HOST, porta), fazer_handler(estado))


def servir(estado, porta=PORTA):
    servidor = criar_servidor(estado, porta)
    print(f"ARA 478 · Hábitos em http://{HOST}:{porta}/  (Ctrl+C para parar)")
    if estado.arquivo:
        print(f"Marcações gravadas em {estado.arquivo}")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nAté amanhã — não esquece o adesivo de hoje.")
    finally:
        servidor.server_close()
