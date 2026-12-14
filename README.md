<p align="center"><img src="assets/demo.gif" alt="ARA 478 Hábitos em ação: adesivos sendo colados dia a dia na folha de dezembro" width="820"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo do ARA 478 Hábitos" width="110"></p>

<h1 align="center">ARA 478 · Hábitos</h1>

<p align="center"><em>Um adesivo por dia, sem pressa e sem nuvem.</em></p>

<p align="center">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-2e7d4f">
  <img alt="Só biblioteca padrão" src="https://img.shields.io/badge/depend%C3%AAncias-nenhuma-2f6fb2">
  <img alt="Local e privado" src="https://img.shields.io/badge/local-127.0.0.1%3A4780-b3392e">
  <img alt="Licença MIT" src="https://img.shields.io/badge/licen%C3%A7a-MIT-e08a1e">
</p>

O **Hábitos** é o rastreador de hábitos da família ARA: um calendário de parede
digital, pendurado num prego, com espiral, folha de papel e adesivos coloridos
para colar em cada dia cumprido. Ele calcula **sequências** (streaks) atuais e
recordes, **taxa de adesão** de 7 e 30 dias e desde o início, mostra a
**grade do ano** inteira e guarda tudo num **arquivo JSON local** — nenhum dado
sai da sua máquina, não há conta, não há nuvem, não há rastreamento.

<p align="center"><img src="assets/print.png" alt="Folha de dezembro de 2026 com adesivos coloridos e o bilhete de sequências" width="820"></p>

## O que ele faz

- **Folha do mês** como calendário de parede: escolha um adesivo na tira de
  hábitos e clique num dia para colar ou descolar. Domingos em vermelho,
  o dia de hoje circulado à mão.
- **Grade do ano**: os 365 dias do hábito escolhido, um adesivo por dia feito,
  com a adesão do ano calculada sobre os dias já decorridos.
- **Sequências honestas**: a sequência atual conta os dias consecutivos até
  hoje; se hoje ainda está pendente, ela conta até ontem (sem punir você de
  manhã), e a folha avisa o que ainda falta.
- **Adesão em três janelas**: últimos 7 dias, últimos 30 dias e desde o
  início do hábito — janelas cortadas pela data de início, para um hábito
  novo não nascer "reprovado".
- **Arquivo local seu**: um JSON legível, gravado de forma atômica
  (temporário + troca), que você pode abrir, editar, versionar ou apagar.
- **CLI completa** para quem prefere o terminal, e **API JSON** local para
  scripts seus.

## A demo, com números de verdade

A demo é determinística (referência fixa: segunda-feira, 14 de dezembro de
2026) e roda igual em qualquer máquina ou clone:

```console
$ ./bin/ara478 demo
ARA 478 · Hábitos
Referência: 14 de dezembro de 2026 · 4 de 5 hábitos feitos hoje · adesão média (30 dias): 92,0%

hábito                   hoje   sequência  recorde      30 dias   desde o início
----------------------------------------------------------------------------------
Ler 20 minutos           feito      22 d     22 d   28/30   93,3%  301/348   86,5%
Caminhar 30 minutos      feito      15 d     15 d   28/30   93,3%  289/317   91,2%
Meditar 10 minutos       feito      15 d     15 d   28/30   93,3%  307/344   89,2%
Escrever no diário       feito       9 d      9 d   27/30   90,0%  248/288   86,1%
Sem açúcar               falta       4 d     12 d   27/30   90,0%  181/197   91,9%
----------------------------------------------------------------------------------
Maior sequência atual: Ler 20 minutos com 22 dias (recorde 22).
Ainda falta hoje: Sem açúcar.
Total de adesivos colados: 1326 dias registrados.
```

São cinco hábitos com histórias próprias: *Ler 20 minutos* falhava aos
domingos e quebrou o padrão há 22 dias; *Sem açúcar* escorregou em 9 de
dezembro e hoje ainda está pendente, com a sequência de 4 dias esperando o
adesivo. Os mesmos dados estão em [`exemplo/habitos.json`](exemplo/habitos.json).

<p align="center"><img src="assets/grafico.svg" alt="Grade do ano de Ler 20 minutos e adesão de 30 dias dos cinco hábitos" width="820"></p>

O gráfico acima é gerado pelo próprio código (`./bin/ara478 grafico`) e
conferido byte a byte no CI: a grade de 2026 de *Ler 20 minutos* tem
**301 adesivos em 348 dias decorridos (86,5%)**.

## Como rodar

Requer apenas **Python 3.10+** (só biblioteca padrão, nada para instalar):

```console
$ git clone <este-repositório> && cd ara478-habitos
$ ./bin/ara478 demo        # a demo determinística acima
$ ./bin/ara478 serve       # calendário de parede em http://127.0.0.1:4780/
```

Na primeira vez, `serve` começa com os hábitos da demo e cria `habitos.json`
na primeira marcação. Para usar o seu arquivo desde o início:

```console
$ ./bin/ara478 adicionar meus-habitos.json "Ler 20 minutos" --cor "#2e7d4f"
$ ./bin/ara478 adicionar meus-habitos.json "Tocar violão" --cor "#7a4fa3"
$ ./bin/ara478 serve --arquivo meus-habitos.json
```

## CLI

```console
$ ./bin/ara478 help
ARA 478 · Hábitos — um adesivo por dia, sem pressa e sem nuvem
...
```

| Comando | O que faz |
| --- | --- |
| `demo` | análise da demo determinística (14/12/2026) |
| `serve [--arquivo F] [--porta 4780]` | sobe a folha do calendário em `127.0.0.1` |
| `grafico [SAIDA.svg] [--arquivo F] [--data D]` | gera o SVG da grade do ano + adesão 30d |
| `analise ARQUIVO [--data AAAA-MM-DD]` | analisa o seu arquivo (padrão: hoje) |
| `listar ARQUIVO` | lista hábitos, cores, inícios e totais |
| `marcar ARQUIVO HABITO DATA [--desmarcar]` | cola ou descola o adesivo de um dia |
| `adicionar ARQUIVO "Nome" [--cor #rrggbb] [--inicio D]` | cria um hábito novo |
| `help` | ajuda completa |

Exemplo real, marcando o adesivo que falta na demo:

```console
$ cp exemplo/habitos.json /tmp/meus.json
$ ./bin/ara478 marcar /tmp/meus.json sem-acucar 2026-12-14
adesivo colado: sem-acucar em 2026-12-14
$ ./bin/ara478 analise /tmp/meus.json --data 2026-12-14 | tail -3
Maior sequência atual: Ler 20 minutos com 22 dias (recorde 22).
Todos os hábitos feitos hoje. Folha completa!
Total de adesivos colados: 1327 dias registrados.
```

## O arquivo de dados

```json
{
  "habitos": [
    {"id": "ler", "nome": "Ler 20 minutos", "cor": "#2e7d4f", "inicio": "2026-01-01"}
  ],
  "registros": {
    "ler": ["2026-01-01", "2026-01-02"]
  }
}
```

- `id`: minúsculas, dígitos e hífens (gerado do nome, sem acentos).
- `cor`: `#rrggbb`, a cor do adesivo.
- `inicio`: primeiro dia do hábito; limita as janelas de adesão.
- `registros`: as datas (`AAAA-MM-DD`) em que o adesivo foi colado.
  Datas futuras não podem ser marcadas; duplicatas são removidas na leitura.

## Web e API JSON

O servidor escuta **somente em `127.0.0.1:4780`** (a porta pode mudar com
`--porta`, o endereço não). A página é um único HTML embutido, sem fontes ou
scripts externos — funciona offline.

| Rota | Método | Resposta |
| --- | --- | --- |
| `/` | GET | a folha do calendário de parede |
| `/api/resumo[?data=AAAA-MM-DD]` | GET | análise completa (sequências, adesões, resumo) |
| `/api/habitos` | GET | só a lista de hábitos analisados |
| `/api/mes[?ano=&mes=]` | GET | dias do mês com os hábitos feitos em cada um |
| `/api/grade?habito=ID[&ano=]` | GET | grade do ano do hábito (365/366 células) |
| `/api/marcar` | POST | `{"habito": "ler", "data": "2026-12-14", "feito": true}` |

Erros seguem o esperado: `400` para entrada inválida (data errada, futuro,
parâmetro faltando), `404` para rota ou hábito desconhecido e `405` para
método não permitido — sempre com `{"erro": "..."}` em português. Marcar pela
API grava no arquivo local na hora, de forma atômica.

## Testes

```console
$ make test     # 28 testes: sequências, adesão, grade, validação, CLI e API
$ make check    # testes + demo + gráfico conferido byte a byte
$ make assets   # regenera print.png e demo.gif a partir da demo (requer Pillow)
```

Os testes sobem o servidor numa porta efêmera e exercitam a API de verdade
(200/400/404/405, persistência da marcação), além de fixar os valores-âncora
da demo: sequências de 22/15/15/9/4 dias, adesão média de 92,0% e 1.326
registros.

## Estrutura

```
ara478/
├── bin/ara478            lançador (sem instalar nada)
├── src/habitos/
│   ├── core.py           validação, sequências, adesão, grades, demo
│   ├── report.py         relatório em texto (pt-BR)
│   ├── grafico.py        SVG determinístico da grade do ano
│   ├── web.py            a folha do calendário (HTML/CSS/JS embutidos)
│   ├── server.py         servidor 127.0.0.1:4780 + API JSON
│   └── cli.py            demo, serve, grafico, analise, marcar...
├── tests/test_habitos.py 28 testes
├── tools/make_assets.py  gera print.png e demo.gif com PIL
├── exemplo/habitos.json  os dados da demo, para brincar
└── assets/               logo.svg, demo.gif, print.png, grafico.svg
```

## Limitações honestas

- Hábitos são **diários**: não há meta semanal ("3× por semana") nem dias de
  folga programados — um hábito de dias alternados terá sequências curtas,
  embora a adesão continue fazendo sentido.
- Um adesivo por dia: sem contagem de repetições, duração ou intensidade.
- Sem lembretes, notificações ou sincronização — é de propósito: a folha fica
  na sua parede (a digital) e o arquivo, no seu disco. Para levar para outra
  máquina, copie o JSON.
- O servidor é para uso pessoal local; não exponha a porta para a rede.
- `tools/make_assets.py` precisa de Pillow, mas só para regenerar as imagens
  do README — a ferramenta em si usa apenas a biblioteca padrão.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).

---

<p align="center"><em>Família ARA · ferramentas locais e privadas, uma por número.</em></p>
