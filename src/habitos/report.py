"""Relatório em texto (pt-BR) do ARA 478 Hábitos."""
from __future__ import annotations

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]


def _pct(valor):
    return f"{valor:.1f}".replace(".", ",") + "%"


def _data_br(iso):
    if not iso:
        return "—"
    ano, mes, dia = iso.split("-")
    return f"{dia}/{mes}/{ano}"


def relatorio(analise, titulo="ARA 478 · Hábitos"):
    ref = analise["referencia"]
    ano, mes, dia = (int(x) for x in ref.split("-"))
    r = analise["resumo"]
    linhas = [
        titulo,
        f"Referência: {dia} de {MESES[mes - 1]} de {ano} · "
        f"{r['feitos_hoje']} de {r['total_habitos']} hábitos feitos hoje · "
        f"adesão média (30 dias): {_pct(r['adesao_media_30d'])}",
        "",
        f"{'hábito':<24} {'hoje':<6} {'sequência':>9} {'recorde':>8} "
        f"{'30 dias':>12} {'desde o início':>16}",
        "-" * 82,
    ]
    for h in analise["habitos"]:
        hoje = "feito" if h["feito_hoje"] else "falta"
        a30, at = h["adesao_30d"], h["adesao_total"]
        linhas.append(
            f"{h['nome']:<24} {hoje:<6} {h['sequencia_atual']:>6} d  "
            f"{h['melhor_sequencia']:>5} d  "
            f"{a30['feitos']:>3}/{a30['dias']:<3} {_pct(a30['percentual']):>6} "
            f"{at['feitos']:>4}/{at['dias']:<4} {_pct(at['percentual']):>6}"
        )
    linhas.append("-" * 82)
    destaque = analise["habitos"][0]
    linhas.append(
        f"Maior sequência atual: {destaque['nome']} com "
        f"{destaque['sequencia_atual']} dias (recorde {destaque['melhor_sequencia']})."
    )
    pendentes = [h["nome"] for h in analise["habitos"] if not h["feito_hoje"]]
    if pendentes:
        linhas.append("Ainda falta hoje: " + ", ".join(pendentes) + ".")
    else:
        linhas.append("Todos os hábitos feitos hoje. Folha completa!")
    linhas.append(f"Total de adesivos colados: {r['total_registros']} dias registrados.")
    return "\n".join(linhas) + "\n"
