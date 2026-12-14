"""Gráfico SVG determinístico: grade do ano do hábito em destaque + adesão 30d."""
from __future__ import annotations

from datetime import date
from xml.sax.saxutils import escape

from .core import analisar, grade_ano
from .report import MESES

LARGURA, ALTURA = 980, 430


def gerar_svg(dados, referencia):
    analise = analisar(dados, referencia)
    destaque = analise["habitos"][0]
    grade = grade_ano(dados, destaque["id"], referencia.year, referencia)
    cor = destaque["cor"]

    # Grade: colunas = semanas (seg no topo), linhas = dias da semana.
    x0, y0, passo, raio = 46, 92, 16, 6
    primeiro = date(referencia.year, 1, 1)
    desloc = primeiro.weekday()  # células vazias antes de 1º de janeiro
    adesivos, rotulos_mes = [], []
    mes_visto = set()
    for indice, celula in enumerate(grade["celulas"]):
        pos = indice + desloc
        coluna, linha = pos // 7, pos % 7
        cx, cy = x0 + coluna * passo, y0 + linha * passo
        if celula["mes"] not in mes_visto:
            mes_visto.add(celula["mes"])
            rotulos_mes.append(
                f'<text x="{cx}" y="{y0 - 12}" font-size="11" fill="#6b5d43">'
                f'{MESES[celula["mes"] - 1][:3]}</text>')
        if celula["futuro"]:
            preenchimento, opacidade, traco = "#efe6cf", "1", "#d9cba6"
        elif celula["feito"]:
            preenchimento, opacidade, traco = cor, "0.92", "#fffdf4"
        else:
            preenchimento, opacidade, traco = "#f7efdb", "1", "#d9cba6"
        anel = (f'<circle cx="{cx}" cy="{cy}" r="{raio + 2.5}" fill="none" '
                f'stroke="#b3392e" stroke-width="1.6"/>') if celula["hoje"] else ""
        adesivos.append(
            f'<circle cx="{cx}" cy="{cy}" r="{raio}" fill="{preenchimento}" '
            f'fill-opacity="{opacidade}" stroke="{traco}" stroke-width="1.2">'
            f'<title>{celula["data"]}{" · feito" if celula["feito"] else ""}</title>'
            f'</circle>{anel}')

    # Barras de adesão dos últimos 30 dias, uma por hábito.
    barras = []
    by = 252
    for h in analise["habitos"]:
        pct = h["adesao_30d"]["percentual"]
        largura = round(560 * pct / 100.0, 1)
        pct_txt = str(pct).replace(".", ",")
        barras.append(
            f'<text x="46" y="{by + 13}" font-size="13" fill="#3d3423">'
            f'{escape(h["nome"])}</text>'
            f'<rect x="250" y="{by}" width="560" height="15" rx="7" fill="#efe6cf"/>'
            f'<rect x="250" y="{by}" width="{largura}" height="15" rx="7" fill="{h["cor"]}"/>'
            f'<text x="824" y="{by + 13}" font-size="13" fill="#3d3423">'
            f'{h["adesao_30d"]["feitos"]}/{h["adesao_30d"]["dias"]} · {pct_txt}%</text>')
        by += 30

    dias_semana = "".join(
        f'<text x="18" y="{y0 + i * passo + 4}" font-size="10" fill="#6b5d43">{d}</text>'
        for i, d in enumerate(["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]))
    r = analise["resumo"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{LARGURA}" height="{ALTURA}" viewBox="0 0 {LARGURA} {ALTURA}" font-family="Georgia, 'Times New Roman', serif">
<rect width="{LARGURA}" height="{ALTURA}" fill="#fff8e7"/>
<rect x="10" y="10" width="{LARGURA - 20}" height="{ALTURA - 20}" fill="none" stroke="#d9cba6" stroke-width="2"/>
<text x="46" y="44" font-size="24" fill="#3d3423">ARA 478 · Hábitos — grade de {referencia.year}</text>
<text x="46" y="66" font-size="14" fill="#6b5d43">{escape(destaque["nome"])}: {grade["feitos_no_ano"]} adesivos em {grade["dias_decorridos"]} dias ({str(grade["adesao_ano"]).replace(".", ",")}%) · sequência atual de {destaque["sequencia_atual"]} dias · referência {analise["referencia"]}</text>
{''.join(rotulos_mes)}
{dias_semana}
{''.join(adesivos)}
<text x="46" y="238" font-size="16" fill="#3d3423">Adesão dos últimos 30 dias (média {str(r["adesao_media_30d"]).replace(".", ",")}%)</text>
{''.join(barras)}
</svg>
'''
