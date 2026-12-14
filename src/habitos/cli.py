"""CLI do ARA 478 Hábitos: demo, serve, grafico, analise, marcar, adicionar, listar."""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from .core import (REFERENCIA_DEMO, ErroHabitos, adicionar_habito, analisar,
                   carregar, dados_demo, marcar, parse_data, salvar, slugify, validar)
from .grafico import gerar_svg
from .report import relatorio
from .server import PORTA, Estado, servir

AJUDA = """ARA 478 · Hábitos — um adesivo por dia, sem pressa e sem nuvem

Uso: ara478 <comando> [opções]

Comandos:
  demo                     mostra a análise da demo determinística (14/12/2026)
  serve [--arquivo F] [--porta 4780]
                           sobe o calendário de parede em http://127.0.0.1:4780/
                           (sem arquivo existente, começa com a demo e grava
                           as marcações em habitos.json)
  grafico [SAIDA.svg]      gera o SVG da grade do ano (padrão: assets/grafico.svg
                           a partir da demo; com --arquivo usa os seus dados)
  analise ARQUIVO [--data AAAA-MM-DD]
                           analisa o seu arquivo local de hábitos
  listar ARQUIVO           lista os hábitos do arquivo
  marcar ARQUIVO HABITO DATA [--desmarcar]
                           cola (ou descola) o adesivo de um dia
  adicionar ARQUIVO "Nome" [--cor #rrggbb] [--inicio AAAA-MM-DD]
                           cria um hábito novo no arquivo
  help                     esta ajuda

Tudo roda localmente: nenhum dado sai da sua máquina.
"""


def _referencia(texto):
    return parse_data(texto) if texto else date.today()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    comando, resto = argv[0], argv[1:]
    try:
        if comando == "demo":
            print(relatorio(analisar(dados_demo(), REFERENCIA_DEMO)), end="")
            return 0

        if comando == "grafico":
            parser = argparse.ArgumentParser(prog="ara478 grafico")
            parser.add_argument("saida", nargs="?", default="assets/grafico.svg")
            parser.add_argument("--arquivo")
            parser.add_argument("--data")
            args = parser.parse_args(resto)
            if args.arquivo:
                dados, referencia = carregar(args.arquivo), _referencia(args.data)
            else:
                dados, referencia = dados_demo(), REFERENCIA_DEMO
            destino = Path(args.saida)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(gerar_svg(dados, referencia), encoding="utf-8")
            print(f"gráfico gravado em {destino}")
            return 0

        if comando == "serve":
            parser = argparse.ArgumentParser(prog="ara478 serve")
            parser.add_argument("--arquivo", default="habitos.json")
            parser.add_argument("--porta", type=int, default=PORTA)
            args = parser.parse_args(resto)
            if not 1 <= args.porta <= 65535:
                raise ErroHabitos(f"porta inválida: {args.porta}")
            caminho = Path(args.arquivo)
            if caminho.exists():
                dados = carregar(caminho)
            else:
                dados = dados_demo()
                print(f"{caminho} ainda não existe: começando com os hábitos da demo; "
                      "a primeira marcação cria o arquivo.")
            servir(Estado(dados, arquivo=caminho), porta=args.porta)
            return 0

        if comando == "analise":
            parser = argparse.ArgumentParser(prog="ara478 analise")
            parser.add_argument("arquivo")
            parser.add_argument("--data")
            args = parser.parse_args(resto)
            print(relatorio(analisar(carregar(args.arquivo), _referencia(args.data))), end="")
            return 0

        if comando == "listar":
            if len(resto) != 1:
                raise ErroHabitos("uso: ara478 listar ARQUIVO")
            dados = carregar(resto[0])
            for h in dados["habitos"]:
                print(f"{h['id']:<16} {h['nome']}  ({h['cor']}, desde {h['inicio']}, "
                      f"{len(dados['registros'][h['id']])} dias)")
            return 0

        if comando == "marcar":
            parser = argparse.ArgumentParser(prog="ara478 marcar")
            parser.add_argument("arquivo")
            parser.add_argument("habito")
            parser.add_argument("data")
            parser.add_argument("--desmarcar", action="store_true")
            args = parser.parse_args(resto)
            dados, mudou = marcar(carregar(args.arquivo), args.habito,
                                  parse_data(args.data), feito=not args.desmarcar)
            salvar(dados, args.arquivo)
            acao = "descolado" if args.desmarcar else "colado"
            print(f"adesivo {acao}: {args.habito} em {args.data}"
                  + ("" if mudou else " (já estava assim)"))
            return 0

        if comando == "adicionar":
            parser = argparse.ArgumentParser(prog="ara478 adicionar")
            parser.add_argument("arquivo")
            parser.add_argument("nome")
            parser.add_argument("--cor", default="#2e7d4f")
            parser.add_argument("--inicio")
            args = parser.parse_args(resto)
            caminho = Path(args.arquivo)
            if caminho.exists():
                dados, hid = adicionar_habito(carregar(caminho), args.nome,
                                              args.cor, args.inicio)
            else:
                hid = slugify(args.nome)
                inicio = parse_data(args.inicio).isoformat() if args.inicio \
                    else date.today().isoformat()
                dados = validar({"habitos": [{"id": hid, "nome": args.nome.strip(),
                                              "cor": args.cor, "inicio": inicio}],
                                 "registros": {hid: []}})
            salvar(dados, caminho)
            print(f"hábito criado: {hid} ({args.nome}) em {caminho}")
            return 0

        print(f"comando desconhecido: {comando}\n", file=sys.stderr)
        print(AJUDA, file=sys.stderr)
        return 2
    except ErroHabitos as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    except BrokenPipeError:
        return 0
