// CHK3 · Gera chk3/slides/CHK3.pptx (16:9) na identidade visual do CHK1.
//
// Uso (a partir da raiz do repositório; precisa do pacote npm pptxgenjs):
//     node chk3/slides/gerar_slides.js
// Os números vêm de chk3/resultados/*.csv|json; as figuras, de chk3/figuras/escuro/.
// Os votos da turma ficam "pendente" até existir chk3/forms/respostas.csv analisado
// (chk3/resultados/votos.json); nenhum voto é escrito à mão aqui.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const RAIZ = path.resolve(__dirname, "..", "..");
const CHK3 = path.join(RAIZ, "chk3");
const FIG = path.join(CHK3, "figuras", "escuro");
const RES = path.join(CHK3, "resultados");

// ---------------------------------------------------------------- dados
function lerCsv(arq) {
  const [cab, ...linhas] = fs.readFileSync(arq, "utf8").trim().split(/\r?\n/);
  const campos = cab.split(",");
  return linhas.map((l) => {
    const v = l.split(","); // os campos lidos aqui não têm vírgula dentro
    return Object.fromEntries(campos.map((c, i) => [c, v[i]]));
  });
}
const resumoTI = lerCsv(path.join(RES, "tempo_igual_resumo.csv"));
const resumo = lerCsv(path.join(RES, "resumo_seeds.csv"));
const rs = (cena, spp, filtro) => resumo.find((r) => r.cena == cena && r.spp == spp && r.filtro == filtro);
const ganho = (cena, spp, f) => Number(rs(cena, spp, f).psnr_db_media) - Number(rs(cena, spp, "sem_filtro").psnr_db_media);
const tBase = JSON.parse(fs.readFileSync(path.join(RES, "tempos_render_base.json"), "utf8")).renders;
const tRender = (nome) => tBase.find((r) => r.nome === nome).tempo_mediano_s;
const margem = JSON.parse(fs.readFileSync(path.join(RES, "margem_plano.json"), "utf8")).cenas;
const espectro = JSON.parse(fs.readFileSync(path.join(RES, "espectro_4spp.json"), "utf8"));
const analise = JSON.parse(fs.readFileSync(path.join(RES, "analise.json"), "utf8"));
const ajuste = JSON.parse(fs.readFileSync(path.join(RES, "ajuste_tempo.json"), "utf8"));
const arqVotos = path.join(RES, "votos.json");
const votos = fs.existsSync(arqVotos) ? JSON.parse(fs.readFileSync(arqVotos, "utf8")) : null;

const num = (v, d) => Number(v).toFixed(d).replace(".", ",").replace("-", "−");
const NOME = { sem_filtro: "sem filtro", gaussiano: "gaussiano", mediana: "mediana", bilateral: "bilateral" };
const ti = (cena, spp, filtro) => resumoTI.find((r) => r.cena == cena && r.spp == spp && r.filtro == filtro);
const extras = (cena, filtro) => {
  const v = [1, 4, 16, 64].map((s) => Number(ti(cena, s, filtro).extras));
  const a = Math.min(...v), b = Math.max(...v);
  return a === b ? `+${a}` : `+${a} a +${b}`;
};
// vitórias com a margem de tempo (critério), por cena e métrica
const vitorias = (cena, met) => {
  const out = {};
  for (const f of ["gaussiano", "mediana", "bilateral"]) {
    out[f] = [1, 4, 16, 64].filter((s) => Number(ti(cena, s, f)[`seeds_filtro_vence_${met}_k_media`]) === 5);
  }
  return out;
};
const melhor = (spp, met) => {
  const x = analise.revisao_chk2.psnr_vs_ssim.find((r) => r.spp === spp && r.fonte === "seed0");
  return NOME[met === "psnr" ? x.melhor_psnr : x.melhor_ssim];
};
const faixa = espectro.media_por_faixa;

// falas de chk3/slides/roteiro_falas.md, uma seção "## N · ..." por slide, vão para as notas
const roteiro = fs.readFileSync(path.join(__dirname, "roteiro_falas.md"), "utf8").replace(/\r\n/g, "\n");
const fala = (n) => {
  const blocos = roteiro.split(/^## /m);
  const b = blocos.find((x) => x.startsWith(`${n} · `));
  if (!b) throw new Error(`roteiro_falas.md sem a seção do slide ${n}`);
  return b.split("\n").slice(1).join("\n").split(/^---/m)[0].replace(/\*\*/g, "").replace(/^> /gm, "").trim();
};

// conferências: o texto dos slides depende destes fatos; se um número mudar, o script para
function confere(cond, msg) { if (!cond) throw new Error("os dados não sustentam o texto do slide: " + msg); }
const v1p = vitorias(1, "psnr"), v1s = vitorias(1, "ssim"), v2p = vitorias(2, "psnr"), v2s = vitorias(2, "ssim");
confere(margem["1"].k_media === 7 && margem["2"].k_media === 12, "margem +7 / +12");
confere(JSON.stringify(v1s.gaussiano) === "[4,16,64]" && JSON.stringify(v1s.bilateral) === "[4,16,64]", "SSIM cena 1");
confere(JSON.stringify(v2s.gaussiano) === "[4,16,64]" && JSON.stringify(v2s.bilateral) === "[4,16,64]", "SSIM cena 2");
confere(JSON.stringify(v1p) === JSON.stringify({ gaussiano: [16], mediana: [], bilateral: [16] }), "PSNR cena 1");
confere(JSON.stringify(v2p) === JSON.stringify({ gaussiano: [4, 16, 64], mediana: [64], bilateral: [16] }), "PSNR cena 2");
confere(Math.abs(faixa.gaussiano_parte_ruido[1] - faixa.h2[1]) < 0.02, "espectro do gaussiano segue |H|²");
confere(["gaussiano", "mediana", "bilateral"].every((f) => faixa[f][0] >= 0.99), "nenhum reduz a baixa frequência");
confere(["gaussiano", "mediana", "sem_filtro"].every((f) => Number(rs(1, 4, f).ssim_tijolos_media) < Number(rs(1, 4, "bilateral").ssim_tijolos_media)), "bilateral lidera nos tijolos");

// ---------------------------------------------------------------- identidade
const PRETO = "000000", CARTAO = "121417", LIMAO = "C2F74B", TEXTO = "EFEFEF", TEXTO2 = "9C9C9C", ESCURO = "0B0C0E";
const COR = { gaussiano: "338CED", mediana: "E76624", bilateral: "00A888" };
const TIT = "Arimo", CORPO = "IBM Plex Sans";
const W = 13.333, M = 0.6;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "Ray tracing: do ruído à imagem limpa · CHK3";
pres.author = "Equipe Turing";
pres.theme = { headFontFace: TIT, bodyFontFace: CORPO };

function layout(nome, fundo, cor, corRotulo, corNumero) {
  pres.defineSlideMaster({
    title: nome,
    background: { color: fundo },
    slideNumber: { x: W - M - 0.6, y: 7.0, w: 0.6, h: 0.3, fontFace: CORPO, fontSize: 11, color: corNumero, align: "right" },
    objects: [
      { placeholder: { options: { name: "rotulo", type: "body", x: M, y: 0.38, w: W - 2 * M, h: 0.35, fontFace: CORPO,
          fontSize: 13, bold: true, color: corRotulo, charSpacing: 2, margin: 0, valign: "top" }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: M, y: 0.72, w: W - 2 * M, h: 0.85, fontFace: TIT,
          fontSize: 34, bold: true, color: cor, margin: 0, valign: "top", align: "left" }, text: "" } },
      { placeholder: { options: { name: "fonte", type: "body", x: M, y: 7.0, w: W - 2 * M - 1.0, h: 0.3, fontFace: CORPO,
          fontSize: 10, color: corNumero, margin: 0, valign: "top" }, text: "" } },
    ],
  });
}
layout("CONTEUDO", PRETO, TEXTO, LIMAO, TEXTO2);
layout("DESTAQUE", LIMAO, ESCURO, ESCURO, "3A4410");
pres.defineSlideMaster({ title: "CAPA", background: { color: PRETO } });

function slide(nomeLayout, secao, rotulo, titulo, fonte) {
  const s = pres.addSlide({ masterName: nomeLayout, sectionTitle: secao });
  if (rotulo) s.addText(rotulo, { placeholder: "rotulo" });
  if (titulo) s.addText(titulo, { placeholder: "title" });
  if (fonte) s.addText(fonte, { placeholder: "fonte" });
  return s;
}
const txt = (s, t, o) => s.addText(t, { isTextBox: true, fontFace: CORPO, margin: 0, valign: "top", ...o });
const cartao = (s, x, y, w, h, nome, cor = CARTAO) =>
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: cor }, line: { color: cor }, rectRadius: 0.08, objectName: nome });
const img = (s, arq, o) => s.addImage({ path: path.join(FIG, arq), ...o });

// ---------------------------------------------------------------- slides
pres.addSection({ title: "Ato 4: resultados" });

// 1 · a resposta ---------------------------------------------------------
{
  const s = slide("DESTAQUE", "Ato 4: resultados", "ATO 4 · A RESPOSTA", null,
    "Fonte: chk3/resultados/tempo_igual_resumo.csv e margem_plano.json · 5 seeds por condição");
  txt(s, "Filtrar uma imagem renderizada com poucas amostras compensa mais do que renderizar com mais amostras?",
    { x: M, y: 0.8, w: 11.2, h: 0.75, fontSize: 18, color: ESCURO });
  s.addText("Depende da métrica e da cena", { isTextBox: true, x: M, y: 1.65, w: 12.1, h: 1.1, fontFace: TIT, fontSize: 54,
    bold: true, color: ESCURO, margin: 0, valign: "top" });
  const linhas = [
    ["SSIM", "gaussiano e bilateral compensam de 4 a 64 SPP, nas duas cenas"],
    ["PSNR", "na cena 1, só em 16 SPP; na cena 2, em mais casos"],
    ["1 SPP", "a vantagem em SSIM não resiste à margem de tempo"],
  ];
  linhas.forEach(([k, v], i) => {
    const y = 3.15 + i * 0.85;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y, w: 1.55, h: 0.6, fill: { color: ESCURO }, line: { color: ESCURO },
      rectRadius: 0.08, objectName: `chave_${k}` });
    txt(s, k, { x: M, y, w: 1.55, h: 0.6, fontFace: TIT, fontSize: 22, bold: true, color: LIMAO, align: "center", valign: "middle" });
    txt(s, v, { x: M + 1.85, y, w: 10.2, h: 0.6, fontSize: 24, color: ESCURO, valign: "middle" });
  });
  txt(s, `Em tempo igual, com margem: a imagem sem filtro recebe as amostras que o filtro custa e mais +${margem["1"].k_media} (cena 1) ou +${margem["2"].k_media} (cena 2), a diferença de tempo medida. Conta só o que vence nas 5 seeds. Render na GPU, filtros na CPU.`,
    { x: M, y: 5.85, w: 12.1, h: 0.8, fontSize: 15, color: ESCURO });
  s.addNotes(fala(1));
}

// 2 · dá para ver ----------------------------------------------------------
{
  const s = slide("CONTEUDO", "Ato 4: resultados", "ATO 4 · DÁ PARA VER", "Os três filtros limpam o ruído de jeitos diferentes",
    "4 SPP, seed 0, cena 1 · recorte ampliado 4× por vizinho mais próximo · PSNR e SSIM da imagem inteira · chk3/resultados.csv");
  img(s, "slide_da_para_ver_04spp.png", { x: M, y: 1.75, w: 12.1, h: 12.1 * 3.75 / 13 });
  s.addNotes(fala(2));
}

// 3 · em tempo igual ---------------------------------------------------------
{
  const s = slide("CONTEUDO", "Ato 4: resultados", "ATO 4 · EM TEMPO IGUAL", "Filtrar ou gastar o mesmo tempo em amostras?",
    "Fonte: chk3/resultados/tempo_igual_resumo.csv · barras: média de 5 seeds · círculos: tempo igual exato");
  const h = 5.05, w = h * 13 / 7.4;
  img(s, "tempo_igual.png", { x: M, y: 1.75, w, h });
  const x = M + w + 0.35, cw = W - M - x;
  cartao(s, x, 1.75, cw, h, "cartao_custo");
  const itens = [
    { text: "Custo em amostras (cena 1)", options: { bold: true, color: LIMAO, fontSize: 15, breakLine: true, paraSpaceAfter: 4 } },
    { text: `gaussiano ${extras(1, "gaussiano")}`, options: { bullet: { indent: 16 }, breakLine: true } },
    { text: `bilateral ${extras(1, "bilateral")}`, options: { bullet: { indent: 16 }, breakLine: true } },
    { text: `mediana ${extras(1, "mediana")}`, options: { bullet: { indent: 16 }, breakLine: true, paraSpaceAfter: 10 } },
    { text: "Margem de tempo", options: { bold: true, color: LIMAO, fontSize: 15, breakLine: true, paraSpaceAfter: 4 } },
    { text: `+${margem["1"].k_media} amostras na cena 1`, options: { bullet: { indent: 16 }, breakLine: true } },
    { text: `+${margem["2"].k_media} na cena 2`, options: { bullet: { indent: 16 }, breakLine: true, paraSpaceAfter: 10 } },
    { text: "PSNR (✓ nas 5 seeds)", options: { bold: true, color: LIMAO, fontSize: 15, breakLine: true, paraSpaceAfter: 4 } },
    { text: "cena 1: só 16 SPP", options: { bullet: { indent: 16 }, breakLine: true } },
    { text: "cena 2: 4, 16 e 64 SPP", options: { bullet: { indent: 16 } } },
  ];
  txt(s, itens, { x: x + 0.22, y: 1.98, w: cw - 0.4, h: h - 0.4, fontSize: 14, color: TEXTO, paraSpaceAfter: 2 });
  s.addNotes(fala(3));
}

// 4 · qualidade × custo ---------------------------------------------------------
{
  const s = slide("CONTEUDO", "Ato 4: resultados", "ATO 4 · QUALIDADE × CUSTO", "A resposta em PSNR não se repete na cena 2",
    "Fonte: chk3/resultados/resumo_seeds.csv · custo = render (GPU) + filtro (CPU) · versão com SSIM: chk3/figuras/mapa_qualidade_custo.png");
  img(s, "mapa_psnr_cenas.png", { x: M, y: 1.7, w: 12.1, h: 12.1 * 5.4 / 13 });
  s.addNotes(fala(4));
}

// 5 · turma e métricas (destaque) ------------------------------------------------
{
  const n = votos ? String(votos.n_respostas) : "pendente";
  const s = slide("DESTAQUE", "Ato 4: resultados", "ATO 4 · TURMA E MÉTRICAS · SUGESTÃO DO PROFESSOR",
    "Qual métrica se aproxima do que a turma enxerga?",
    "Imagens do formulário: seed 0, cena 1 · métricas: chk3/resultados.csv · votos: chk3/resultados/votos.json · palpite: chk3/forms/expectativa.md");
  txt(s, "Se depende da métrica, perguntamos à turma qual imagem está mais perto da referência.",
    { x: M, y: 1.62, w: 12.1, h: 0.45, fontSize: 18, color: ESCURO });
  const palpite = { 1: "gaussiano", 4: "bilateral", 16: "bilateral", 64: "não vejo diferença" };
  const NOME = { sem_filtro: "sem filtro", gaussiano: "gaussiano", mediana: "mediana", bilateral: "bilateral",
    nao_vejo_diferenca: "não vejo diferença" };
  const cab = ["SPP", "Melhor PSNR", "Melhor SSIM", "Mais votado (% dos votos)", "Voto concordou com", "Nosso palpite"]
    .map((t) => ({ text: t, options: { bold: true, color: LIMAO, fill: { color: ESCURO }, fontFace: TIT } }));
  const linhas = [1, 4, 16, 64].map((spp) => {
    const v = votos && votos.por_spp[spp];
    if (v) {
      confere(v.melhor_psnr === melhor(spp, "psnr").replace(" ", "_") || melhor(spp, "psnr") === NOME[v.melhor_psnr],
        `votos.json e resultados.csv discordam do melhor PSNR em ${spp} SPP`);
      confere(Math.abs(Object.values(v.percentual).reduce((a, b) => a + b, 0) - 100) < 0.5, `percentuais de ${spp} SPP`);
    }
    let votado = "pendente", concordou = "pendente";
    if (v && v.empate) {
      votado = "empate: " + v.empatados.map((o) => `${NOME[o]} ${num(v.percentual[o], 0)}%`).join(" · ");
      const mets = [["PSNR", v.melhor_psnr], ["SSIM", v.melhor_ssim]].filter(([, f]) => v.empatados.includes(f)).map(([m]) => m);
      concordou = mets.length ? `empate (inclui o melhor ${mets.join(" e ")})` : "empate";
    } else if (v) {
      votado = `${NOME[v.mais_votado]} (${num(v.percentual_mais_votado, 0)}%)`;
      concordou = v.concordou_com;
    }
    return [String(spp), melhor(spp, "psnr"), melhor(spp, "ssim"), votado, concordou, palpite[spp]].map((t) => ({ text: t }));
  });
  s.addTable([cab, ...linhas], { x: M, y: 2.2, w: 12.1, colW: [0.75, 1.75, 1.75, 3.45, 2.6, 1.8], rowH: 0.5,
    fontFace: CORPO, fontSize: 15, color: ESCURO, border: { type: "solid", pt: 1, color: "8FB52E" }, valign: "middle" });
  let rodape;
  if (votos) {
    const ap = votos.aparelhos;
    const sem = [1, 4, 16, 64].filter((spp) => !votos.por_spp[spp].empate);
    confere(sem.length === 1 && sem[0] === 16 && votos.por_spp[16].concordou_com === "PSNR",
      "o texto do slide 5 supõe um só SPP sem empate (16), concordando com o PSNR");
    confere([1, 4, 16, 64].every((spp) => !votos.por_spp[spp].palpite_confirmado), "o texto supõe que nenhum palpite se confirmou");
    rodape = [
      { text: `Respostas: ${n} (${ap.celular} no celular, ${ap.computador} no computador, ${ap.tablet} no tablet). `, options: { bold: true } },
      { text: `Empate: até ${votos.criterio_empate_votos} votos de diferença.`, options: { breakLine: true } },
      { text: "Nestas imagens e nesta turma, o voto não seguiu uma métrica só: o único mais votado sem empate (16 SPP) coincidiu com o melhor PSNR. Nosso palpite não se confirmou em nenhum SPP.", options: { breakLine: true } },
      { text: "O voto compara os filtros entre si, no mesmo SPP. Ele não responde “filtro ou mais amostras”.", options: { italic: true } },
    ];
  } else {
    rodape = [
      { text: `Respostas: ${n}.`, options: { bold: true, breakLine: true } },
      { text: "O voto compara os filtros entre si, no mesmo SPP. Ele não responde “filtro ou mais amostras”." },
    ];
  }
  txt(s, rodape, { x: M, y: 5.3, w: 12.1, h: 1.55, fontSize: 15, color: ESCURO, paraSpaceAfter: 4 });
  s.addNotes(fala(5));
}

pres.addSection({ title: "Ato 3: método" });

// 6 · como testamos ------------------------------------------------------------
{
  const s = slide("CONTEUDO", "Ato 3: método", "ATO 3 · COMO TESTAMOS", "Do render à comparação em tempo igual",
    "Blender 5.3 (Cycles, OptiX em 2× RTX 5070 Ti) · Python 3.14, SciPy, OpenCV, scikit-image · ver chk3/ambiente.md");
  const etapas = [
    ["Cena", "2 cenas no Blender, 960×540, denoiser desligado"],
    ["Render", "1, 4, 16 e 64 SPP · 5 seeds · referência 4096 SPP"],
    ["Filtros", "gaussiano, mediana e bilateral, parâmetros congelados"],
    ["Métricas", "MSE, PSNR, SSIM e custo (render + filtro)"],
    ["Tempo igual", "N + extras + margem, renderizado de fato"],
  ];
  const bw = 2.12, gap = 0.37, y = 2.0, bh = 2.3;
  etapas.forEach(([t, d], i) => {
    const x = M + i * (bw + gap);
    cartao(s, x, y, bw, bh, `etapa_${i + 1}`);
    txt(s, String(i + 1), { x: x + 0.2, y: y + 0.2, w: 0.6, h: 0.5, fontFace: TIT, fontSize: 26, bold: true, color: LIMAO });
    txt(s, t, { x: x + 0.2, y: y + 0.75, w: bw - 0.35, h: 0.45, fontFace: TIT, fontSize: 18, bold: true, color: TEXTO });
    txt(s, d, { x: x + 0.2, y: y + 1.22, w: bw - 0.35, h: 1.0, fontSize: 14, color: TEXTO2 });
    if (i < etapas.length - 1) {
      s.addShape(pres.shapes.LINE, { x: x + bw + 0.06, y: y + bh / 2, w: 0.25, h: 0,
        line: { color: LIMAO, width: 2.5, endArrowType: "triangle" }, objectName: `seta_${i + 1}` });
    }
  });
  cartao(s, M, 4.7, 12.1, 1.6, "cartao_formulario");
  txt(s, "Formulário da turma", { x: M + 0.25, y: 4.88, w: 4, h: 0.4, fontFace: TIT, fontSize: 18, bold: true, color: LIMAO });
  txt(s, "4 perguntas, uma por SPP, com as imagens da seed 0 · letras A–D embaralhadas e sem nomes de filtros · anônimo, sem e-mail · nosso palpite registrado antes do envio",
    { x: M + 0.25, y: 5.33, w: 11.6, h: 0.85, fontSize: 15, color: TEXTO });
  s.addNotes(fala(6));
}

// 7 · o que usamos ------------------------------------------------------------------
{
  const s = slide("CONTEUDO", "Ato 3: método", "ATO 3 · O QUE USAMOS", "Três filtros clássicos, parâmetros congelados",
    "Gonzalez e Woods (2008); Tomasi e Manduchi (1998); Wang et al. (2004) · espectro: chk3/resultados/espectro_4spp.json");
  const filtros = [
    ["gaussiano", "σ = 0,75", "≈ 9 ms", extras(1, "gaussiano")],
    ["mediana", "janela 3×3", "≈ 115 ms", extras(1, "mediana")],
    ["bilateral", "σ espacial 3, σ cor 0,3", "≈ 5 ms", extras(1, "bilateral")],
  ];
  filtros.forEach(([f, p, t, e], i) => {
    const y = 1.75 + i * 1.12;
    cartao(s, M, y, 6.0, 0.95, `filtro_${f}`);
    s.addShape(pres.shapes.OVAL, { x: M + 0.22, y: y + 0.33, w: 0.28, h: 0.28, fill: { color: COR[f] }, line: { color: COR[f] }, objectName: `cor_${f}` });
    txt(s, f, { x: M + 0.68, y: y + 0.14, w: 2.0, h: 0.4, fontFace: TIT, fontSize: 18, bold: true, color: TEXTO });
    txt(s, p, { x: M + 0.68, y: y + 0.52, w: 2.6, h: 0.35, fontSize: 14, color: TEXTO2 });
    txt(s, `${t} na CPU`, { x: M + 3.35, y: y + 0.14, w: 2.5, h: 0.4, fontSize: 16, bold: true, color: TEXTO });
    txt(s, `${e} amostras`, { x: M + 3.35, y: y + 0.52, w: 2.5, h: 0.35, fontSize: 14, color: TEXTO2 });
  });
  txt(s, [
    { text: "Métricas contra a referência: ", options: { bold: true, color: LIMAO } },
    { text: "MSE, PSNR, SSIM e custo em tempo. O voto da turma aparece ao lado delas." },
  ], { x: M, y: 5.2, w: 6.0, h: 0.8, fontSize: 15, color: TEXTO });
  const fx = 7.05, fw = W - M - fx, fh = fw * 4.6 / 7;
  img(s, "espectro_slide.png", { x: fx, y: 1.75, w: fw, h: fh });
  txt(s, `Gaussiano: a parte do ruído segue |H(f)|² (${num(faixa.gaussiano_parte_ruido[1], 2)} contra ${num(faixa.h2[1], 2)} em 0,1–0,25 ciclo/px). Nenhum filtro reduz o erro de baixa frequência.`,
    { x: fx, y: 1.75 + fh + 0.15, w: fw, h: 0.9, fontSize: 14, color: TEXTO });
  s.addNotes(fala(7));
}

pres.addSection({ title: "Ato 2: hipóteses" });

// 8 · o que esperávamos --------------------------------------------------------------
{
  const s = slide("CONTEUDO", "Ato 2: hipóteses", "ATO 2 · O QUE ESPERÁVAMOS", "Hipóteses do CHK1 contra o que aconteceu",
    "Hipóteses: README do CHK1 · Li, Wu e Chuang (2012) · números: chk3/resultados.csv e resumo_seeds.csv");
  cartao(s, M, 1.75, 3.2, 4.75, "cartao_artigo");
  txt(s, "Artigo-espelho", { x: M + 0.25, y: 1.95, w: 2.7, h: 0.4, fontFace: TIT, fontSize: 18, bold: true, color: LIMAO });
  txt(s, "Li, Wu e Chuang (2012) compararam filtros sobre renders de poucas amostras contra uma referência de 4096. O gaussiano teve erro baixo e, mesmo assim, deixou a imagem borrada.",
    { x: M + 0.25, y: 2.45, w: 2.7, h: 2.6, fontSize: 15, color: TEXTO });
  txt(s, "Por isso medimos erro (PSNR) e estrutura (SSIM).", { x: M + 0.25, y: 5.35, w: 2.7, h: 0.9, fontSize: 15, bold: true, color: TEXTO });
  const hip = [
    ["Filtros reduzem o erro principalmente com poucas amostras", "PARCIAL", `No mesmo N, sim (gaussiano +${num(ganho(1, 1, "gaussiano"), 1)} dB em 1 SPP). Em tempo igual, 1 SPP perde para mais amostras.`],
    ["A vantagem diminui com mais amostras", "PARCIAL", `Na cena 1, sim. Na cena 2, o gaussiano ainda ganha ${num(ganho(2, 64, "gaussiano"), 1)} dB em 64 SPP.`],
    ["O gaussiano tende a borrar texturas", "CONFIRMADA", "O erro de borrar aparece nas frequências do xadrez e dos tijolos."],
    ["A mediana remove pontos brilhantes isolados", "CONFIRMADA", "Nos recortes (avaliação visual). Na cáustica, os pontos agrupados ficam."],
    ["O bilateral preserva bordas", "CONFIRMADA", `Maior SSIM local nos tijolos em 4 SPP (${num(rs(1, 4, "bilateral").ssim_tijolos_media, 3)}, média das seeds).`],
  ];
  const x0 = M + 3.5, hw = W - M - x0;
  hip.forEach(([h, st, d], i) => {
    const y = 1.75 + i * 0.97;
    const corSt = st === "CONFIRMADA" ? LIMAO : "F2C14E";
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x0, y: y + 0.06, w: 1.55, h: 0.36, fill: { color: corSt }, line: { color: corSt },
      rectRadius: 0.06, objectName: `status_${i + 1}` });
    txt(s, st, { x: x0, y: y + 0.06, w: 1.55, h: 0.36, fontSize: 12, bold: true, color: ESCURO, align: "center", valign: "middle" });
    txt(s, h, { x: x0 + 1.75, y, w: hw - 1.75, h: 0.4, fontSize: 15, bold: true, color: TEXTO });
    txt(s, d, { x: x0 + 1.75, y: y + 0.4, w: hw - 1.75, h: 0.5, fontSize: 14, color: TEXTO2 });
  });
  s.addNotes(fala(8));
}

pres.addSection({ title: "Ato 1: o problema" });

// 9 · o problema -------------------------------------------------------------------
{
  const inc = analise.revisao_chk2.inclinacao_mse_sem_filtro.ajuste_total_media_seeds;
  const s = slide("CONTEUDO", "Ato 1: o problema", "ATO 1 · O PROBLEMA", "Pouca amostra, muito ruído",
    "Renders da equipe no Blender Cycles (cena 1) · Kajiya (1986) · inclinação: chk3/resultados/analise.json");
  const iw = 5.9, ih = iw * 540 / 960;
  img(s, "slide_1spp.png", { x: M, y: 1.75, w: iw, h: ih });
  img(s, "slide_referencia.png", { x: W - M - iw, y: 1.75, w: iw, h: ih });
  txt(s, `1 amostra por pixel · render de ${num(tRender("teste_0001spp_s0"), 2)} s`, { x: M, y: 1.75 + ih + 0.1, w: iw, h: 0.4, fontSize: 15, color: TEXTO });
  txt(s, `4096 amostras por pixel (referência) · ${num(tRender("ref_4096spp_s1"), 1)} s`, { x: W - M - iw, y: 1.75 + ih + 0.1, w: iw, h: 0.4, fontSize: 15, color: TEXTO });
  txt(s, "Erro ∝ 1/√N", { x: M, y: 5.6, w: 5.5, h: 0.9, fontFace: TIT, fontSize: 40, bold: true, color: LIMAO });
  txt(s, [
    { text: "Metade do ruído custa 4× mais amostras.", options: { breakLine: true } },
    { text: "Medido: MSE ∝ N" },
    { text: num(inc, 2), options: { superscript: true } },
    { text: "; a teoria prevê N" },
    { text: "−1", options: { superscript: true } },
    { text: "." },
  ],
    { x: M + 5.7, y: 5.65, w: 6.4, h: 0.9, fontSize: 17, color: TEXTO });
  s.addNotes(fala(9));
}

pres.addSection({ title: "Encerramento" });

// 10 · capa como encerramento --------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CAPA", sectionTitle: "Encerramento" });
  // desenho simples de câmera, raios e esfera (substituível pela arte da capa do CHK1)
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.2, y: 2.75, w: 1.3, h: 0.9, fill: { color: CARTAO }, line: { color: LIMAO, width: 2 }, rectRadius: 0.1, objectName: "camera_corpo" });
  s.addShape(pres.shapes.TRAPEZOID, { x: 8.45, y: 2.85, w: 0.45, h: 0.7, rotate: 90, fill: { color: CARTAO }, line: { color: LIMAO, width: 2 }, objectName: "camera_lente" });
  [2.45, 2.85, 3.25, 3.65].forEach((yAlvo, i) => {  // raios da lente (9,0; 3,2) até a esfera
    const y0 = 3.2, alto = Math.abs(yAlvo - y0);
    s.addShape(pres.shapes.LINE, { x: 9.0, y: Math.min(y0, yAlvo), w: 2.05, h: Math.max(alto, 0.001), flipV: yAlvo < y0,
      line: { color: LIMAO, width: 1.5, dashType: "dash" }, objectName: `raio_${i + 1}` });
  });
  s.addShape(pres.shapes.OVAL, { x: 10.9, y: 2.25, w: 1.6, h: 1.6, fill: { color: CARTAO }, line: { color: LIMAO, width: 2 }, objectName: "esfera" });
  txt(s, "RAY-TRACING", { x: M, y: 1.6, w: 6.5, h: 1.2, fontFace: TIT, fontSize: 60, bold: true, color: LIMAO });
  txt(s, "do ruído à imagem limpa", { x: M, y: 2.85, w: 6.5, h: 0.6, fontFace: TIT, fontSize: 26, color: TEXTO });
  txt(s, "Filtrar uma imagem com poucas amostras compensa mais do que renderizar com mais amostras? Depende da métrica e da cena.",
    { x: M, y: 4.2, w: 12.1, h: 0.9, fontSize: 20, color: TEXTO });
  txt(s, "Obrigado · Perguntas?", { x: M, y: 5.2, w: 12.1, h: 0.8, fontFace: TIT, fontSize: 36, bold: true, color: LIMAO });
  txt(s, "Equipe Turing · Felipe Brito Albernaz, Gustavo de Almeida Leite, João Vítor Fernandes Ferreira, Mateus Nery Bailao · INF0413 PDSI, UFG",
    { x: M, y: 6.6, w: 12.1, h: 0.5, fontSize: 12, color: TEXTO2 });
  s.addNotes(fala(10));
}

// 11 · referências (não é falado) --------------------------------------------------------
{
  const s = slide("CONTEUDO", "Encerramento", "REFERÊNCIAS", "Referências", "Repositório: github.com/Mateus-Nery/PDSI-RayTracing (branch chk3)");
  const refs = [
    "GONZALEZ, R. C.; WOODS, R. E. Digital image processing. 3. ed. Upper Saddle River: Pearson Prentice Hall, 2008.",
    "KAJIYA, J. T. The rendering equation. ACM SIGGRAPH Computer Graphics, v. 20, n. 4, p. 143-150, 1986.",
    "LI, T.-M.; WU, Y.-T.; CHUANG, Y.-Y. SURE-based optimization for adaptive sampling and reconstruction. ACM Transactions on Graphics, v. 31, n. 6, art. 194, 2012.",
    "TOMASI, C.; MANDUCHI, R. Bilateral filtering for gray and color images. In: INTERNATIONAL CONFERENCE ON COMPUTER VISION, 6., 1998, Bombay. Proceedings [...]. Piscataway: IEEE, 1998. p. 839-846.",
    "WANG, Z.; BOVIK, A. C.; SHEIKH, H. R.; SIMONCELLI, E. P. Image quality assessment: from error visibility to structural similarity. IEEE Transactions on Image Processing, v. 13, n. 4, p. 600-612, 2004.",
  ];
  txt(s, refs.map((r, i) => ({ text: r, options: { breakLine: i < refs.length - 1, paraSpaceAfter: 10 } })),
    { x: M, y: 1.75, w: 12.1, h: 4.9, fontSize: 15, color: TEXTO });
}

// grava sem as entradas de pasta no ZIP (alguns serviços de nuvem não abrem arquivos com elas)
const JSZip = require("jszip");
pres.write({ outputType: "nodebuffer" }).then(async (buf) => {
  const orig = await JSZip.loadAsync(buf);
  const zip = new JSZip();
  for (const n of Object.keys(orig.files)) {  // copia só os arquivos; JSZip.remove() apagaria o conteúdo da pasta
    if (!orig.files[n].dir) zip.file(n, await orig.files[n].async("nodebuffer"), { createFolders: false });
  }
  const saida = path.join(__dirname, "CHK3.pptx");
  fs.writeFileSync(saida, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  console.log("[slides] " + saida);
});
