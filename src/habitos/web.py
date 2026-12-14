"""Folha de calendário de parede (HTML/CSS/JS embutidos, sem CDN nem fontes externas)."""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 478 · Hábitos — calendário de parede</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; padding: 34px 16px 48px;
    font-family: Georgia, "Times New Roman", serif; color: #3d3423;
    /* parede caiada com leve mancha do tempo */
    background:
      radial-gradient(ellipse 700px 420px at 18% 8%, rgba(255,250,230,.55), transparent 70%),
      radial-gradient(ellipse 560px 380px at 88% 92%, rgba(120,96,58,.20), transparent 70%),
      repeating-linear-gradient(93deg, rgba(90,72,40,.035) 0 2px, transparent 2px 7px),
      linear-gradient(160deg, #e2d3ac, #cdbb8d 55%, #bfa978);
  }
  .prego { width: 16px; height: 16px; margin: 0 auto -6px; border-radius: 50%;
    background: radial-gradient(circle at 35% 30%, #f4e9c8, #8a7a52 70%);
    box-shadow: 0 2px 4px rgba(60,45,20,.5); position: relative; z-index: 3; }
  .folha {
    max-width: 880px; margin: 0 auto; position: relative;
    background:
      repeating-linear-gradient(0deg, rgba(150,125,75,.05) 0 1px, transparent 1px 26px),
      linear-gradient(175deg, #fffdf4, #fff6dd 70%, #f7ecc9);
    border-radius: 4px 4px 10px 10px;
    box-shadow: 0 22px 44px rgba(70,52,18,.42), 0 3px 8px rgba(70,52,18,.3);
    padding: 40px 40px 30px;
    transform: rotate(-.35deg);
  }
  /* argolas do espiral */
  .espiral { position: absolute; top: -13px; left: 34px; right: 34px;
    display: flex; justify-content: space-between; }
  .argola { width: 15px; height: 30px; border: 3px solid #7d6c46; border-radius: 50%;
    border-bottom-color: transparent; transform: rotate(8deg);
    box-shadow: inset 0 1px 1px rgba(255,255,255,.6); }
  .furo { position: absolute; top: 12px; width: 11px; height: 11px; border-radius: 50%;
    background: #d8c69a; box-shadow: inset 0 1px 3px rgba(90,70,30,.65); }
  header { text-align: center; border-bottom: 3px double #b3392e; padding-bottom: 12px; }
  header .ano { letter-spacing: .55em; font-size: 13px; color: #8a6d3b; text-transform: uppercase; }
  header h1 { margin: 2px 0 0; font-size: 58px; font-weight: 400; color: #b3392e;
    text-transform: capitalize; line-height: 1.05; }
  header .slogan { font-style: italic; color: #6b5d43; margin-top: 4px; }
  .nav { display: flex; justify-content: space-between; align-items: center; margin: 14px 0 6px; }
  .nav button, .abas button {
    font-family: inherit; font-size: 14px; cursor: pointer; color: #5d4c2c;
    background: #fffdf4; border: 1px solid #c9b47e; border-radius: 3px; padding: 5px 14px;
    box-shadow: 0 1px 2px rgba(90,70,30,.25);
  }
  .nav button:hover, .abas button:hover { background: #fdf3d3; }
  .abas button.ativa { background: #b3392e; color: #fff8e7; border-color: #8f2a21; }
  .semana, .dias { display: grid; grid-template-columns: repeat(7, 1fr); }
  .semana div { text-align: center; font-size: 12px; letter-spacing: .18em;
    text-transform: uppercase; color: #8a6d3b; padding: 8px 0 4px; }
  .semana div.dom { color: #b3392e; }
  .dia { min-height: 86px; border-top: 1px solid #e3d3a8; border-left: 1px solid #efe2bd;
    padding: 5px 7px; position: relative; cursor: pointer; }
  .dia:nth-child(7n+1) { border-left: none; }
  .dia .num { font-size: 19px; color: #4c3f27; }
  .dia.dom .num { color: #b3392e; }
  .dia.futuro { cursor: default; opacity: .45; }
  .dia.vazio { cursor: default; background: repeating-linear-gradient(45deg,
    transparent 0 8px, rgba(160,135,80,.07) 8px 9px); }
  .dia.hoje { background: rgba(179,57,46,.07); outline: 2px solid #b3392e; outline-offset: -2px; }
  .dia.hoje::after { content: "hoje"; position: absolute; right: 6px; top: 5px;
    font-family: "Segoe Print", "Bradley Hand", cursive; font-size: 12px; color: #b3392e;
    transform: rotate(-6deg); }
  .adesivos { display: flex; flex-wrap: wrap; gap: 3px; margin-top: 5px; }
  .adesivo { width: 21px; height: 21px; border-radius: 50% 46% 52% 48%;
    border: 2px solid #fffdf4; box-shadow: 0 1px 3px rgba(70,52,18,.4);
    color: #fff; font-size: 12px; line-height: 17px; text-align: center;
    font-family: "Segoe Print", "Bradley Hand", cursive; }
  /* tira de adesivos para escolher o hábito */
  .tira { margin-top: 20px; border-top: 1px dashed #c9b47e; padding-top: 14px; }
  .tira p { margin: 0 0 10px; font-style: italic; color: #6b5d43; font-size: 14px; }
  .habitos { display: flex; flex-wrap: wrap; gap: 10px; }
  .habito { display: flex; align-items: center; gap: 9px; cursor: pointer;
    border: 1px solid #e0cf9f; background: rgba(255,255,255,.55);
    border-radius: 4px; padding: 7px 12px 7px 8px; font-family: inherit; font-size: 15px;
    color: #3d3423; text-align: left; }
  .habito .adesivo { width: 27px; height: 27px; line-height: 23px; font-size: 15px; flex: none; }
  .habito small { display: block; color: #8a6d3b; font-size: 12px; }
  .habito.sel { outline: 2px solid #b3392e; outline-offset: 1px; background: #fffdf4;
    transform: rotate(-.6deg); }
  .notas { margin-top: 18px; display: flex; flex-wrap: wrap; gap: 8px 26px;
    font-family: "Segoe Print", "Bradley Hand", cursive; color: #5d4c2c; font-size: 15px; }
  .notas b { color: #b3392e; font-weight: 400; }
  /* grade do ano */
  .grade-ano { display: none; overflow-x: auto; padding-bottom: 6px; }
  .grade-ano .celulas { display: grid; grid-auto-flow: column;
    grid-template-rows: repeat(7, 15px); gap: 3px; width: max-content; }
  .cel { width: 15px; height: 15px; border-radius: 50% 46% 52% 48%;
    border: 1.5px solid #fffdf4; background: #f1e5c4; box-shadow: 0 1px 2px rgba(70,52,18,.25); }
  .cel.futuro { background: #efe6cf; opacity: .55; box-shadow: none; }
  .cel.hoje { outline: 2px solid #b3392e; }
  .meses-ano { display: flex; justify-content: space-between; font-size: 12px;
    color: #8a6d3b; text-transform: uppercase; letter-spacing: .12em; margin: 6px 2px; }
  footer { max-width: 880px; margin: 16px auto 0; text-align: center; color: #5d4c2c;
    font-size: 13px; font-style: italic; }
  .erro { color: #b3392e; font-family: "Segoe Print", cursive; min-height: 20px; margin-top: 8px; }
  @media (max-width: 640px) {
    .folha { padding: 34px 16px 22px; } header h1 { font-size: 40px; }
    .dia { min-height: 62px; } .adesivo { width: 16px; height: 16px; font-size: 10px; line-height: 12px; }
  }
</style>
</head>
<body>
<div class="prego" aria-hidden="true"></div>
<main class="folha">
  <div class="espiral" id="espiral" aria-hidden="true"></div>
  <header>
    <div class="ano" id="ano">—</div>
    <h1 id="mes">Hábitos</h1>
    <div class="slogan">um adesivo por dia, sem pressa e sem nuvem</div>
  </header>

  <div class="nav">
    <button id="anterior" type="button">← mês anterior</button>
    <div class="abas">
      <button id="aba-mes" type="button" class="ativa">folha do mês</button>
      <button id="aba-ano" type="button">grade do ano</button>
    </div>
    <button id="proximo" type="button">mês seguinte →</button>
  </div>

  <section id="visao-mes">
    <div class="semana">
      <div>seg</div><div>ter</div><div>qua</div><div>qui</div><div>sex</div><div>sáb</div><div class="dom">dom</div>
    </div>
    <div class="dias" id="dias"></div>
  </section>

  <section id="visao-ano" class="grade-ano">
    <div class="meses-ano"><span>jan</span><span>fev</span><span>mar</span><span>abr</span><span>mai</span><span>jun</span><span>jul</span><span>ago</span><span>set</span><span>out</span><span>nov</span><span>dez</span></div>
    <div class="celulas" id="celulas"></div>
    <p id="resumo-ano" style="font-style:italic;color:#6b5d43"></p>
  </section>

  <div class="tira">
    <p>Escolha um adesivo e clique num dia para colar ou descolar:</p>
    <div class="habitos" id="habitos"></div>
  </div>
  <div class="notas" id="notas"></div>
  <div class="erro" id="erro" role="alert"></div>
</main>
<footer>ARA 478 · Hábitos — roda só em 127.0.0.1, os dados ficam no seu arquivo local.</footer>

<script>
"use strict";
const MESES = ["janeiro","fevereiro","março","abril","maio","junho","julho",
               "agosto","setembro","outubro","novembro","dezembro"];
let ano, mes, selecionado = null, habitos = [], analise = null;

const $ = id => document.getElementById(id);
for (let i = 0; i < 14; i++) {
  const a = document.createElement("div"); a.className = "argola";
  $("espiral").appendChild(a);
}
function giro(texto) { // rotação estável do adesivo, como colado à mão
  let h = 0; for (const c of texto) h = (h * 31 + c.charCodeAt(0)) % 997;
  return (h % 25) - 12;
}
async function api(caminho, opcoes) {
  const r = await fetch(caminho, opcoes);
  const corpo = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(corpo.erro || ("erro " + r.status));
  return corpo;
}
function mostrarErro(e) { $("erro").textContent = e ? e.message : ""; }

async function carregar() {
  try {
    mostrarErro(null);
    analise = await api("/api/resumo");
    habitos = analise.habitos;
    if (!selecionado || !habitos.some(h => h.id === selecionado))
      selecionado = habitos[0].id;
    if (ano === undefined) {
      const [a, m] = analise.referencia.split("-").map(Number);
      ano = a; mes = m;
    }
    desenharHabitos(); desenharNotas();
    await desenharMes();
    if ($("visao-ano").style.display === "block") await desenharAno();
  } catch (e) { mostrarErro(e); }
}
function desenharHabitos() {
  const caixa = $("habitos"); caixa.innerHTML = "";
  for (const h of habitos) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "habito" + (h.id === selecionado ? " sel" : "");
    b.innerHTML = `<span class="adesivo" style="background:${h.cor};transform:rotate(${giro(h.id)}deg)">✓</span>
      <span>${h.nome}<small>${h.sequencia_atual} dias seguidos · recorde ${h.melhor_sequencia} ·
      30 dias: ${String(h.adesao_30d.percentual).replace(".", ",")}%</small></span>`;
    b.onclick = async () => { selecionado = h.id; desenharHabitos();
      if ($("visao-ano").style.display === "block") await desenharAno(); };
    caixa.appendChild(b);
  }
}
function desenharNotas() {
  const r = analise.resumo;
  const pendentes = habitos.filter(h => !h.feito_hoje).map(h => h.nome);
  $("notas").innerHTML =
    `<span>hoje: <b>${r.feitos_hoje} de ${r.total_habitos}</b> adesivos</span>` +
    `<span>adesão média (30 dias): <b>${String(r.adesao_media_30d).replace(".", ",")}%</b></span>` +
    `<span>total colado: <b>${r.total_registros}</b> dias</span>` +
    (pendentes.length ? `<span>ainda falta: <b>${pendentes.join(", ")}</b></span>`
                      : `<span><b>folha de hoje completa!</b></span>`);
}
async function desenharMes() {
  const dados = await api(`/api/mes?ano=${ano}&mes=${mes}`);
  $("mes").textContent = MESES[mes - 1];
  $("ano").textContent = ano;
  const cores = Object.fromEntries(dados.habitos.map(h => [h.id, h.cor]));
  const caixa = $("dias"); caixa.innerHTML = "";
  for (let i = 0; i < dados.primeiro_dia_semana; i++) {
    const v = document.createElement("div"); v.className = "dia vazio"; caixa.appendChild(v);
  }
  for (const d of dados.dias) {
    const el = document.createElement("div");
    el.className = "dia" + (d.dia_semana === 6 ? " dom" : "") +
                   (d.hoje ? " hoje" : "") + (d.futuro ? " futuro" : "");
    el.title = d.data + (d.futuro ? " (futuro)" : " — clique para colar/descolar o adesivo escolhido");
    el.innerHTML = `<span class="num">${d.dia}</span><div class="adesivos">` +
      d.feitos.map(id => `<span class="adesivo" style="background:${cores[id]};
        transform:rotate(${giro(id + d.data)}deg)">✓</span>`).join("") + "</div>";
    if (!d.futuro) el.onclick = () => alternar(d.data, !d.feitos.includes(selecionado));
    caixa.appendChild(el);
  }
}
async function desenharAno() {
  const g = await api(`/api/grade?habito=${encodeURIComponent(selecionado)}&ano=${ano}`);
  $("mes").textContent = MESES[mes - 1]; $("ano").textContent = ano;
  const caixa = $("celulas"); caixa.innerHTML = "";
  const desloc = g.celulas[0].dia_semana;
  for (let i = 0; i < desloc; i++) {
    const v = document.createElement("div"); v.style.visibility = "hidden";
    v.className = "cel"; caixa.appendChild(v);
  }
  for (const c of g.celulas) {
    const el = document.createElement("div");
    el.className = "cel" + (c.futuro ? " futuro" : "") + (c.hoje ? " hoje" : "");
    if (c.feito) el.style.background = g.habito.cor;
    el.title = c.data + (c.feito ? " · feito" : c.futuro ? " · futuro" : " · sem adesivo");
    caixa.appendChild(el);
  }
  $("resumo-ano").textContent =
    `${g.habito.nome} em ${ano}: ${g.feitos_no_ano} adesivos em ${g.dias_decorridos} dias ` +
    `(${String(g.adesao_ano).replace(".", ",")}%).`;
}
async function alternar(data, feito) {
  try {
    await api("/api/marcar", { method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ habito: selecionado, data, feito }) });
    await carregar();
  } catch (e) { mostrarErro(e); }
}
$("anterior").onclick = async () => { mes--; if (mes < 1) { mes = 12; ano--; }
  await desenharMes().catch(mostrarErro);
  if ($("visao-ano").style.display === "block") await desenharAno().catch(mostrarErro); };
$("proximo").onclick = async () => { mes++; if (mes > 12) { mes = 1; ano++; }
  await desenharMes().catch(mostrarErro);
  if ($("visao-ano").style.display === "block") await desenharAno().catch(mostrarErro); };
$("aba-mes").onclick = () => { $("visao-mes").style.display = "block";
  $("visao-ano").style.display = "none";
  $("aba-mes").classList.add("ativa"); $("aba-ano").classList.remove("ativa"); };
$("aba-ano").onclick = async () => { $("visao-mes").style.display = "none";
  $("visao-ano").style.display = "block";
  $("aba-ano").classList.add("ativa"); $("aba-mes").classList.remove("ativa");
  await desenharAno().catch(mostrarErro); };
carregar();
</script>
</body>
</html>
"""
