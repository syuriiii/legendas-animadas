// Motor de animação das legendas inteligentes (GSAP, determinístico).
// Lê DADOS = { grupos, destaques, estilo } gerado pelo construir.py.
const tl = gsap.timeline({ paused: true });
// trava de segurança: nenhuma palavra pode passar da largura útil
document.querySelectorAll(".g").forEach((g) => {
  let fs = parseFloat(g.style.fontSize);
  for (let i = 0; i < 25; i++) {
    const largo = Math.max(...[...g.querySelectorAll(".w")].map((w) => w.offsetWidth * 1.08));
    if (largo <= MAXW) break;
    fs *= 0.95; g.style.fontSize = fs.toFixed(1) + "px";
  }
});
const E = DADOS.estilo;
const corDe = (d) => (d && d.cor ? E.papeis[d.cor] || d.cor : E.papeis.destaque);

DADOS.grupos.forEach((g) => {
  const G = "#g" + g.i, GI = "#gi" + g.i;
  const ws = g.ws;
  const impacto = g.layout === "impacto";

  // ---- grupo aparece / some (corte duro no fim para nunca ficar legenda velha)
  tl.set(G, { visibility: "visible" }, g.ini);
  if (E.revela === "grupo" || impacto) {
    tl.fromTo(GI, { opacity: 0, y: 18, filter: "blur(6px)" },
      { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.16, ease: "power3.out" }, g.ini);
  } else {
    tl.fromTo(GI, { opacity: 1 }, { opacity: 1, duration: 0.01 }, g.ini);
  }
  tl.to(GI, { opacity: 0, duration: 0.1, ease: "power2.in" }, g.fim - 0.1);
  tl.set(G, { visibility: "hidden" }, g.fim);

  ws.forEach((w, k) => {
    const el = "#" + w.id, txt = el + " .t";
    const d = DADOS.destaques[w.id];
    const heroi = d && d.tipo === "heroi";
    const cor = corDe(d);
    const s = w.s, fimAtiva = k + 1 < ws.length ? ws[k + 1].s : Math.max(w.e, g.fim - 0.1);

    // ---- revelação palavra a palavra (estilo viral)
    if (E.revela === "palavra" && !impacto) {
      tl.fromTo(el, { opacity: 0, scale: 0.55, y: 14 },
        { opacity: 1, scale: 1, y: 0, duration: 0.13, ease: "back.out(3)" }, s - 0.04);
    } else if (E.ativa === "acende") {
      tl.fromTo(el, { opacity: 0.42 }, { opacity: 1, duration: 0.08 }, s - 0.02);
    }

    // ---- palavra ativa
    if (E.ativa === "cor" && !heroi) {
      tl.fromTo(txt, { color: E.cor }, { color: E.papeis.destaque, duration: 0.05 }, s);
      tl.to(txt, { color: E.cor, duration: 0.08 }, fimAtiva);
    } else if (E.ativa === "pilula" || (d && d.anim === "pilula")) {
      tl.fromTo(el + " .pil", { opacity: 0, scaleX: 0.6, backgroundColor: cor },
        { opacity: 1, scaleX: 1, backgroundColor: cor, duration: 0.1, ease: "power3.out" }, s - 0.02);
      tl.to(el + " .pil", { opacity: 0, duration: 0.08 }, fimAtiva);
      tl.fromTo(el, { scale: 1 }, { scale: 1.08, duration: 0.1, ease: "power2.out" }, s - 0.02);
      tl.to(el, { scale: 1, duration: 0.1 }, fimAtiva);
    }

    if (!d) return;

    // ---- destaque: cor do papel (fica colorido até o grupo sair)
    if ((heroi || d.cor) && E.ativa !== "pilula") {  // na pílula, a cor vai no fundo e o texto fica branco
      tl.fromTo(txt, { color: E.cor }, { color: cor, duration: 0.06 }, s - 0.02);
    }

    // ---- animação escolhida pelo diretor
    const a = d.anim || (heroi ? "pop" : null);
    if (a === "pop") {
      tl.fromTo(el, { scale: 0.3, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.28, ease: "back.out(4)" }, s - 0.04);
    } else if (a === "slam") {
      tl.fromTo(el, { scale: 2.8, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.14, ease: "power4.in" }, s - 0.1);
      tl.fromTo(GI, { x: 0 }, { keyframes: { x: [-14, 12, -8, 5, 0] }, duration: 0.24, ease: "none" }, s + 0.04);
    } else if (a === "tremer") {
      tl.fromTo(el, { x: 0, rotation: 0 }, { keyframes: { x: [-7, 7, -6, 6, -3, 0], rotation: [-3, 3, -2, 2, 0, 0] }, duration: 0.4, ease: "none" }, s);
    } else if (a === "brilho") {
      tl.fromTo(txt, { textShadow: `0 0 0px ${cor}, 0 0 0px ${cor}` },
        { textShadow: `0 0 28px ${cor}, 0 0 60px ${cor}`, duration: 0.12, ease: "power2.out" }, s);
      tl.to(txt, { textShadow: `0 0 10px ${cor}, 0 0 24px ${cor}`, duration: 0.5, ease: "sine.out" }, s + 0.12);
    } else if (a === "sobe") {
      tl.fromTo(el, { y: 50, opacity: 0, filter: "blur(10px)" }, { y: 0, opacity: 1, filter: "blur(0px)", duration: 0.3, ease: "expo.out" }, s - 0.05);
    } else if (a === "riscado") {
      tl.fromTo(el + " .risco", { scaleX: 0 }, { scaleX: 1, duration: 0.22, ease: "power3.inOut" }, Math.max(s, w.e - 0.12));
    } else if (a === "contar") {
      // conta de 0 até o número (ex.: 90% → 0%…90%)
      const node = document.querySelector(txt);
      const alvo = node.textContent;
      const m = alvo.match(/^(\D*)(\d+(?:[.,]\d+)?)(.*)$/);
      if (m) {
        const fim = parseFloat(m[2].replace(",", "."));
        const casas = (m[2].split(/[.,]/)[1] || "").length;
        const o = { v: 0 };
        const pinta = () => { node.textContent = m[1] + o.v.toFixed(casas).replace(".", ",") + m[3]; };
        tl.fromTo(o, { v: 0 }, { v: fim, duration: Math.max(0.35, Math.min(0.7, w.e - s + 0.3)), ease: "power2.out", onUpdate: pinta, onStart: pinta }, s - 0.04);
        tl.fromTo(el, { scale: 0.6 }, { scale: 1, duration: 0.3, ease: "back.out(3)" }, s - 0.04);
      }
    }
  });

  // ---- emoji do grupo
  if (g.emoji) {
    const w = ws.find((x) => x.id === g.emoji);
    tl.fromTo("#e" + g.i, { scale: 0, rotation: -25, opacity: 0, y: 20 },
      { scale: 1, rotation: 0, opacity: 1, y: 0, duration: 0.35, ease: "back.out(3.5)" }, w.s - 0.02);
    tl.to("#e" + g.i, { y: -10, rotation: 6, duration: Math.max(0.2, g.fim - w.s - 0.4), ease: "sine.inOut" }, w.s + 0.33);
  }
});

window.__timelines["legendas"] = tl;
