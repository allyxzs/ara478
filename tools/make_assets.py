#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820×460) da saída real da demo.

Desenha, com PIL, a folha de dezembro/2026 do calendário de parede usando
os registros verdadeiros de `dados_demo()` — nada de números inventados.
Requer Pillow apenas para gerar os assets (a ferramenta em si é só stdlib).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from PIL import Image, ImageDraw, ImageFont

from habitos.core import REFERENCIA_DEMO, analisar, dados_demo, grade_mes

RAIZ = Path(__file__).resolve().parent.parent
LARG, ALT = 820, 460

PAREDE = (205, 187, 141)
PAPEL = (255, 248, 231)
TINTA = (61, 52, 35)
VERMELHO = (179, 57, 46)
OURO = (138, 109, 59)
LINHA = (227, 211, 168)

FONTES = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
FONTES_B = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def fonte(tamanho, negrito=False):
    for caminho in (FONTES_B if negrito else FONTES):
        try:
            return ImageFont.truetype(caminho, tamanho)
        except OSError:
            continue
    return ImageFont.load_default()


def hex_rgb(cor):
    return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))


def desenhar(ate_dia=31, mostrar_notas=True):
    """Folha de dezembro com adesivos colados até `ate_dia`."""
    dados = dados_demo()
    analise = analisar(dados, REFERENCIA_DEMO)
    mes = grade_mes(dados, 2026, 12, REFERENCIA_DEMO)
    cores = {h["id"]: hex_rgb(h["cor"]) for h in dados["habitos"]}

    img = Image.new("RGB", (LARG, ALT), PAREDE)
    d = ImageDraw.Draw(img)
    # sombra e folha
    d.rounded_rectangle([52, 34, 628, 438], 8, fill=(150, 128, 84))
    d.rounded_rectangle([44, 26, 620, 430], 8, fill=PAPEL)
    # argolas do espiral
    for i in range(11):
        x = 72 + i * 52
        d.ellipse([x, 12, x + 16, 40], outline=(125, 108, 70), width=3)
        d.ellipse([x + 3, 30, x + 13, 40], fill=(216, 198, 154))
    # cabeçalho
    d.text((332, 48), "2 0 2 6", font=fonte(13), fill=OURO, anchor="ma")
    d.text((332, 64), "dezembro", font=fonte(44), fill=VERMELHO, anchor="ma")
    d.line([70, 122, 594, 122], fill=VERMELHO, width=2)
    d.line([70, 126, 594, 126], fill=VERMELHO, width=1)

    x0, y0, cw, ch = 70, 136, 75, 47
    for i, nome in enumerate(["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]):
        d.text((x0 + i * cw + cw // 2, y0), nome, font=fonte(12),
               fill=VERMELHO if i == 6 else OURO, anchor="ma")
    y0 += 20
    pos = mes["primeiro_dia_semana"]
    for dia in mes["dias"]:
        coluna, linha = pos % 7, pos // 7
        x, y = x0 + coluna * cw, y0 + linha * ch
        if dia["hoje"]:
            d.rectangle([x + 1, y + 1, x + cw - 2, y + ch - 2],
                        outline=VERMELHO, width=2)
            d.text((x + cw - 6, y + 3), "hoje", font=fonte(11), fill=VERMELHO, anchor="ra")
        d.line([x, y, x + cw, y], fill=LINHA, width=1)
        cor_num = VERMELHO if dia["dia_semana"] == 6 else TINTA
        if dia["futuro"]:
            cor_num = (180, 165, 130)
        d.text((x + 6, y + 4), str(dia["dia"]), font=fonte(16), fill=cor_num)
        if dia["dia"] <= ate_dia:
            for j, hid in enumerate(dia["feitos"]):
                ax = x + 7 + j * 13
                d.ellipse([ax, y + 26, ax + 11, y + 37], fill=cores[hid],
                          outline=(255, 253, 244), width=1)
        pos += 1

    # bilhete ao lado, preso com fita
    d.rounded_rectangle([646, 52, 792, 404], 4, fill=(255, 253, 244))
    d.rectangle([700, 40, 738, 62], fill=(238, 220, 160))
    d.text((719, 76), "sequências", font=fonte(17, True), fill=TINTA, anchor="ma")
    y = 112
    for h in analise["habitos"]:
        d.ellipse([660, y + 3, 674, y + 17], fill=hex_rgb(h["cor"]),
                  outline=(255, 253, 244), width=1)
        nome = h["nome"].split(" ")[0]
        d.text((680, y + 1), nome, font=fonte(13), fill=TINTA)
        d.text((782, y), f"{h['sequencia_atual']} d", font=fonte(14, True),
               fill=VERMELHO, anchor="ra")
        y += 30
    if mostrar_notas:
        r = analise["resumo"]
        notas = [f"hoje: {r['feitos_hoje']} de {r['total_habitos']}",
                 f"adesão 30 d: {str(r['adesao_media_30d']).replace('.', ',')}%",
                 f"total: {r['total_registros']} dias",
                 "falta: Sem açúcar"]
        y += 14
        for nota in notas:
            d.text((660, y), nota, font=fonte(13), fill=(93, 76, 44))
            y += 24
    d.text((719, 424), "ARA 478 · Hábitos", font=fonte(13), fill=(93, 76, 44), anchor="ma")
    return img


def main():
    assets = RAIZ / "assets"
    assets.mkdir(exist_ok=True)
    desenhar().save(assets / "print.png")

    quadros = [desenhar(ate_dia=d, mostrar_notas=False) for d in range(1, 15)]
    quadros += [desenhar()] * 6  # segura a folha completa com as notas
    quadros[0].save(assets / "demo.gif", save_all=True, append_images=quadros[1:],
                    duration=[260] * 14 + [420] * 6, loop=0)
    print(f"print.png e demo.gif gravados em {assets} ({LARG}×{ALT})")


if __name__ == "__main__":
    main()
