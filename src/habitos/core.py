"""Núcleo do ARA 478 Hábitos: sequências, adesão e grade do ano.

Tudo local: os dados vivem num arquivo JSON escolhido pelo usuário.
Nenhuma função daqui acessa a rede.
"""
from __future__ import annotations

import json
import os
import re
import tempfile
import unicodedata
from datetime import date, timedelta
from pathlib import Path

UM_DIA = timedelta(days=1)
COR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class ErroHabitos(ValueError):
    """Erro de validação com mensagem pronta para mostrar ao usuário."""


def parse_data(texto):
    if not isinstance(texto, str):
        raise ErroHabitos(f"data inválida: {texto!r} (esperado AAAA-MM-DD)")
    try:
        return date.fromisoformat(texto)
    except ValueError:
        raise ErroHabitos(f"data inválida: {texto!r} (esperado AAAA-MM-DD)") from None


def slugify(nome):
    base = unicodedata.normalize("NFKD", str(nome)).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", base.lower()).strip("-")
    if not slug:
        raise ErroHabitos(f"nome sem letras aproveitáveis: {nome!r}")
    return slug


def validar(dados):
    """Valida e normaliza o dicionário de dados; devolve cópia limpa."""
    if not isinstance(dados, dict):
        raise ErroHabitos("o arquivo deve conter um objeto JSON")
    habitos_brutos = dados.get("habitos")
    registros_brutos = dados.get("registros", {})
    if not isinstance(habitos_brutos, list) or not habitos_brutos:
        raise ErroHabitos("'habitos' deve ser uma lista com pelo menos um hábito")
    if not isinstance(registros_brutos, dict):
        raise ErroHabitos("'registros' deve ser um objeto {id: [datas]}")

    habitos, vistos = [], set()
    for item in habitos_brutos:
        if not isinstance(item, dict):
            raise ErroHabitos("cada hábito deve ser um objeto")
        nome = str(item.get("nome", "")).strip()
        if not nome:
            raise ErroHabitos("hábito sem nome")
        hid = str(item.get("id") or slugify(nome)).strip()
        if not ID_RE.match(hid):
            raise ErroHabitos(f"id inválido: {hid!r} (use letras minúsculas, dígitos e hífens)")
        if hid in vistos:
            raise ErroHabitos(f"id duplicado: {hid}")
        vistos.add(hid)
        cor = str(item.get("cor", "#2e7d4f")).strip()
        if not COR_RE.match(cor):
            raise ErroHabitos(f"cor inválida em {hid}: {cor!r} (esperado #rrggbb)")
        inicio = parse_data(item.get("inicio")) if item.get("inicio") else None
        habitos.append({
            "id": hid,
            "nome": nome,
            "cor": cor.lower(),
            "inicio": inicio.isoformat() if inicio else None,
        })

    registros = {}
    for hid, datas in registros_brutos.items():
        if hid not in vistos:
            raise ErroHabitos(f"registros para hábito desconhecido: {hid}")
        if not isinstance(datas, list):
            raise ErroHabitos(f"registros de {hid} devem ser uma lista de datas")
        limpas = sorted({parse_data(d).isoformat() for d in datas})
        registros[hid] = limpas
    for h in habitos:
        registros.setdefault(h["id"], [])
        if h["inicio"] is None:
            h["inicio"] = registros[h["id"]][0] if registros[h["id"]] else None
    return {"habitos": habitos, "registros": registros}


def carregar(caminho):
    caminho = Path(caminho)
    try:
        bruto = caminho.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise ErroHabitos(f"arquivo não encontrado: {caminho}") from None
    try:
        dados = json.loads(bruto)
    except json.JSONDecodeError as exc:
        raise ErroHabitos(f"JSON inválido em {caminho}: {exc}") from None
    return validar(dados)


def salvar(dados, caminho):
    """Grava de forma atômica (temporário na mesma pasta + replace)."""
    dados = validar(dados)
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(caminho.parent), prefix=".ara478-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(dados, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp, caminho)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return dados


def _conjunto(dados, hid):
    return {parse_data(d) for d in dados["registros"].get(hid, [])}


def sequencia_atual(feitos, referencia):
    """Dias consecutivos até hoje; se hoje ainda não foi feito, conta até ontem."""
    cursor = referencia if referencia in feitos else referencia - UM_DIA
    total = 0
    while cursor in feitos:
        total += 1
        cursor -= UM_DIA
    return total


def melhor_sequencia(feitos):
    melhor = atual = 0
    anterior = None
    for dia in sorted(feitos):
        atual = atual + 1 if anterior is not None and dia - anterior == UM_DIA else 1
        melhor = max(melhor, atual)
        anterior = dia
    return melhor


def _taxa(feitos, inicio_janela, fim_janela):
    """(feitos, dias da janela, percentual) numa janela inclusiva."""
    if fim_janela < inicio_janela:
        return 0, 0, 0.0
    dias = (fim_janela - inicio_janela).days + 1
    feitos_na_janela = sum(1 for d in feitos if inicio_janela <= d <= fim_janela)
    return feitos_na_janela, dias, round(100.0 * feitos_na_janela / dias, 1)


def analisar_habito(habito, datas, referencia):
    feitos = {d for d in (parse_data(x) for x in datas) if d <= referencia}
    inicio = parse_data(habito["inicio"]) if habito.get("inicio") else (
        min(feitos) if feitos else referencia)
    if inicio > referencia:
        inicio = referencia
    f30, d30, t30 = _taxa(feitos, max(inicio, referencia - timedelta(days=29)), referencia)
    f7, d7, t7 = _taxa(feitos, max(inicio, referencia - timedelta(days=6)), referencia)
    ftudo, dtudo, ttudo = _taxa(feitos, inicio, referencia)
    ultimo = max(feitos) if feitos else None
    # Falhas nos últimos 30 dias (datas, da mais recente para a mais antiga).
    janela = max(inicio, referencia - timedelta(days=29))
    falhas = []
    cursor = referencia
    while cursor >= janela:
        if cursor not in feitos:
            falhas.append(cursor.isoformat())
        cursor -= UM_DIA
    return {
        "id": habito["id"],
        "nome": habito["nome"],
        "cor": habito["cor"],
        "inicio": inicio.isoformat(),
        "feito_hoje": referencia in feitos,
        "sequencia_atual": sequencia_atual(feitos, referencia),
        "melhor_sequencia": melhor_sequencia(feitos),
        "total_feitos": len(feitos),
        "ultimo_dia": ultimo.isoformat() if ultimo else None,
        "dias_desde_ultimo": (referencia - ultimo).days if ultimo else None,
        "adesao_7d": {"feitos": f7, "dias": d7, "percentual": t7},
        "adesao_30d": {"feitos": f30, "dias": d30, "percentual": t30},
        "adesao_total": {"feitos": ftudo, "dias": dtudo, "percentual": ttudo},
        "falhas_30d": falhas,
    }


def analisar(dados, referencia=None):
    dados = validar(dados)
    referencia = referencia or date.today()
    if isinstance(referencia, str):
        referencia = parse_data(referencia)
    habitos = [analisar_habito(h, dados["registros"][h["id"]], referencia)
               for h in dados["habitos"]]
    habitos.sort(key=lambda h: (-h["sequencia_atual"], -h["adesao_30d"]["percentual"], h["nome"]))
    feitos_hoje = sum(1 for h in habitos if h["feito_hoje"])
    media30 = round(sum(h["adesao_30d"]["percentual"] for h in habitos) / len(habitos), 1)
    return {
        "referencia": referencia.isoformat(),
        "habitos": habitos,
        "resumo": {
            "total_habitos": len(habitos),
            "feitos_hoje": feitos_hoje,
            "pendentes_hoje": len(habitos) - feitos_hoje,
            "adesao_media_30d": media30,
            "maior_sequencia_atual": max(h["sequencia_atual"] for h in habitos),
            "total_registros": sum(h["total_feitos"] for h in habitos),
        },
    }


def grade_ano(dados, hid, ano, referencia=None):
    """Grade do ano: uma célula por dia, agrupada em semanas (seg–dom)."""
    dados = validar(dados)
    referencia = referencia or date.today()
    if isinstance(referencia, str):
        referencia = parse_data(referencia)
    habito = next((h for h in dados["habitos"] if h["id"] == hid), None)
    if habito is None:
        raise ErroHabitos(f"hábito desconhecido: {hid}")
    if not isinstance(ano, int) or not 1900 <= ano <= 2200:
        raise ErroHabitos(f"ano inválido: {ano!r}")
    feitos = _conjunto(dados, hid)
    primeiro = date(ano, 1, 1)
    ultimo = date(ano, 12, 31)
    celulas = []
    cursor = primeiro
    while cursor <= ultimo:
        celulas.append({
            "data": cursor.isoformat(),
            "dia": cursor.day,
            "mes": cursor.month,
            "dia_semana": cursor.weekday(),  # 0=segunda
            "feito": cursor in feitos,
            "futuro": cursor > referencia,
            "hoje": cursor == referencia,
        })
        cursor += UM_DIA
    decorridos = [c for c in celulas if not c["futuro"]]
    feitos_ano = sum(1 for c in decorridos if c["feito"])
    return {
        "habito": {"id": habito["id"], "nome": habito["nome"], "cor": habito["cor"]},
        "ano": ano,
        "referencia": referencia.isoformat(),
        "celulas": celulas,
        "feitos_no_ano": feitos_ano,
        "dias_decorridos": len(decorridos),
        "adesao_ano": round(100.0 * feitos_ano / len(decorridos), 1) if decorridos else 0.0,
    }


def grade_mes(dados, ano, mes, referencia=None):
    """Dias de um mês com os hábitos feitos em cada dia (para a folha do calendário)."""
    dados = validar(dados)
    referencia = referencia or date.today()
    if isinstance(referencia, str):
        referencia = parse_data(referencia)
    if not isinstance(mes, int) or not 1 <= mes <= 12:
        raise ErroHabitos(f"mês inválido: {mes!r}")
    if not isinstance(ano, int) or not 1900 <= ano <= 2200:
        raise ErroHabitos(f"ano inválido: {ano!r}")
    conjuntos = {h["id"]: _conjunto(dados, h["id"]) for h in dados["habitos"]}
    cursor = date(ano, mes, 1)
    dias = []
    while cursor.month == mes:
        dias.append({
            "data": cursor.isoformat(),
            "dia": cursor.day,
            "dia_semana": cursor.weekday(),
            "hoje": cursor == referencia,
            "futuro": cursor > referencia,
            "feitos": [h["id"] for h in dados["habitos"] if cursor in conjuntos[h["id"]]],
        })
        cursor += UM_DIA
    return {
        "ano": ano, "mes": mes, "referencia": referencia.isoformat(),
        "primeiro_dia_semana": date(ano, mes, 1).weekday(),
        "habitos": dados["habitos"],
        "dias": dias,
    }


def marcar(dados, hid, dia, feito=True, referencia=None):
    """Marca/desmarca um dia. Devolve (dados novos, mudou?)."""
    dados = validar(dados)
    referencia = referencia or date.today()
    if isinstance(referencia, str):
        referencia = parse_data(referencia)
    if isinstance(dia, str):
        dia = parse_data(dia)
    if hid not in dados["registros"]:
        raise ErroHabitos(f"hábito desconhecido: {hid}")
    if dia > referencia:
        raise ErroHabitos(f"não dá para marcar o futuro: {dia.isoformat()}")
    atuais = set(dados["registros"][hid])
    antes = len(atuais)
    if feito:
        atuais.add(dia.isoformat())
    else:
        atuais.discard(dia.isoformat())
    dados["registros"][hid] = sorted(atuais)
    return dados, len(atuais) != antes


def adicionar_habito(dados, nome, cor="#2e7d4f", inicio=None):
    dados = validar(dados)
    nome = str(nome).strip()
    if not nome:
        raise ErroHabitos("nome vazio")
    hid = slugify(nome)
    if any(h["id"] == hid for h in dados["habitos"]):
        raise ErroHabitos(f"já existe um hábito com id {hid}")
    if not COR_RE.match(str(cor)):
        raise ErroHabitos(f"cor inválida: {cor!r} (esperado #rrggbb)")
    inicio_iso = parse_data(inicio).isoformat() if inicio else date.today().isoformat()
    dados["habitos"].append({"id": hid, "nome": nome, "cor": str(cor).lower(), "inicio": inicio_iso})
    dados["registros"][hid] = []
    return validar(dados), hid


def _serie(inicio, referencia, regra):
    dias, cursor = [], inicio
    while cursor <= referencia:
        if regra(cursor):
            dias.append(cursor.isoformat())
        cursor += UM_DIA
    return dias


def dados_demo():
    """Dados determinísticos da demo (referência fixa: 2026-12-14, segunda)."""
    referencia = date(2026, 12, 14)
    habitos = [
        {"id": "ler", "nome": "Ler 20 minutos", "cor": "#2e7d4f", "inicio": "2026-01-01"},
        {"id": "meditar", "nome": "Meditar 10 minutos", "cor": "#7a4fa3", "inicio": "2026-01-05"},
        {"id": "escrever", "nome": "Escrever no diário", "cor": "#2f6fb2", "inicio": "2026-03-02"},
        {"id": "caminhar", "nome": "Caminhar 30 minutos", "cor": "#d9534f", "inicio": "2026-02-01"},
        {"id": "sem-acucar", "nome": "Sem açúcar", "cor": "#e08a1e", "inicio": "2026-06-01"},
    ]
    registros = {
        # Falhava aos domingos; último domingo falhado: 22/11 → sequência de 22 dias.
        "ler": _serie(date(2026, 1, 1), referencia,
                      lambda d: d >= date(2026, 11, 27) or d.weekday() != 6),
        # Falha a cada 9 dias; última falha em 29/11 → sequência de 15 dias.
        "meditar": _serie(date(2026, 1, 5), referencia,
                          lambda d: d > date(2026, 12, 2) or d.timetuple().tm_yday % 9 != 0),
        # Falhava aos sábados; o sábado 12/12 entrou → sequência de 9 dias.
        "escrever": _serie(date(2026, 3, 2), referencia,
                           lambda d: d >= date(2026, 12, 6) or d.weekday() != 5),
        # Chuva a cada 11 dias; última falha em 29/11 → sequência de 15 dias.
        "caminhar": _serie(date(2026, 2, 1), referencia,
                           lambda d: d > date(2026, 12, 9) or d.timetuple().tm_yday % 11 != 3),
        # Escorrega a cada 13 dias (09/12); hoje pendente, sequência de 4 até ontem.
        "sem-acucar": _serie(date(2026, 6, 1), referencia - UM_DIA,
                             lambda d: d > date(2026, 12, 10) or d.timetuple().tm_yday % 13 != 5),
    }
    return validar({"habitos": habitos, "registros": registros})


REFERENCIA_DEMO = date(2026, 12, 14)
