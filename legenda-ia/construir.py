"""Passo 3 — transforma vídeo + palavras + plano de direção em um projeto HyperFrames.

Uso: python construir.py <video> <palavras.json> <plano.json> <pasta_projeto>
Depois: hyperframes render (ver renderizar.sh)
"""
import json, os, re, shutil, subprocess, sys, html

# ---------------------------------------------------------------- estilos base
ESTILOS = {
    "viral": {  # estilo Hormozi / Reels: caixa alta, contorno, palavra a palavra
        "fonte": "Montserrat", "peso": 900, "caixa_alta": True, "fator": 0.80,
        "base_v": 104, "base_h": 84, "cor": "#FFFFFF",
        "contorno": "0 0 0 #000", "stroke": "6px #000",
        "sombra": "0 8px 0 rgba(0,0,0,.55), 0 14px 30px rgba(0,0,0,.45)",
        "revela": "palavra", "ativa": "cor",
        "papeis": {"destaque": "#FFE600", "positivo": "#3CFF7A", "negativo": "#FF3B3B",
                   "dinheiro": "#FFC21A", "info": "#38D6FF"},
        "fonte_heroi": None,
    },
    "premium": {  # editorial / documentário: minúsculas, serifa itálica nos destaques
        "fonte": "Poppins", "peso": 600, "caixa_alta": False, "fator": 0.60,
        "base_v": 78, "base_h": 62, "cor": "#FFFFFF", "stroke": "0px transparent",
        "sombra": "0 2px 6px rgba(0,0,0,.55), 0 10px 40px rgba(0,0,0,.45)",
        "revela": "grupo", "ativa": "acende",
        "papeis": {"destaque": "#F5C76B", "positivo": "#8CF5BE", "negativo": "#FF8A80",
                   "dinheiro": "#F5C76B", "info": "#A8D8FF"},
        "fonte_heroi": "Playfair Display",
    },
    "caixa": {  # karaokê com pílula colorida atrás da palavra falada
        "fonte": "Montserrat", "peso": 800, "caixa_alta": True, "fator": 0.78,
        "base_v": 92, "base_h": 74, "cor": "#FFFFFF", "stroke": "0px transparent",
        "sombra": "0 6px 18px rgba(0,0,0,.5)",
        "revela": "grupo", "ativa": "pilula", "gap": 0.44,
        "papeis": {"destaque": "#7B5CFF", "positivo": "#18B85C", "negativo": "#F0284A",
                   "dinheiro": "#E8A400", "info": "#0E8CF0"},
        "fonte_heroi": None,
    },
}

PONTUACAO_FIM = re.compile(r"[,.;:…]+$")


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def probe(video):
    j = json.loads(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                       "stream=width,height:format=duration", "-of", "json", video]))
    s = j["streams"][0]
    return s["width"], s["height"], float(j["format"]["duration"])


def centro_rosto(video, dur):
    """Centro médio do rosto (0–1) com YuNet; None se não houver rosto."""
    modelo = os.path.join(os.path.dirname(__file__), "..", "models", "yunet.onnx")
    try:
        import cv2, numpy as np
        if not os.path.exists(modelo):
            return None
        cap = cv2.VideoCapture(video)
        det, pts = None, []
        for i in range(12):
            cap.set(cv2.CAP_PROP_POS_MSEC, dur * 1000 * (i + 0.5) / 12)
            ok, f = cap.read()
            if not ok:
                continue
            h, w = f.shape[:2]
            esc = 640 / max(w, h)
            f = cv2.resize(f, (int(w * esc), int(h * esc)))
            if det is None:
                det = cv2.FaceDetectorYN.create(modelo, "", (f.shape[1], f.shape[0]), 0.7)
            _, faces = det.detect(f)
            if faces is not None and len(faces):
                x, y, fw, fh = max(faces, key=lambda r: r[2] * r[3])[:4]
                pts.append(((x + fw / 2) / f.shape[1], (y + fh / 2) / f.shape[0], (y + fh) / f.shape[0]))
        if len(pts) < 3:
            return None
        a = np.median(np.array(pts), axis=0)
        return {"x": float(a[0]), "y": float(a[1]), "queixo": float(a[2])}
    except Exception as e:  # rosto é opcional
        print("aviso: detecção de rosto falhou:", e)
        return None


def validar(palavras, plano):
    ids = [p["id"] for p in palavras]
    seq = [w for g in plano["grupos"] for w in g["palavras"]]
    faltam = [i for i in ids if i not in seq]
    if seq != [i for i in ids if i in seq]:
        sys.exit("plano inválido: grupos fora de ordem ou com ids repetidos")
    if faltam:
        print(f"aviso: {len(faltam)} palavras fora de qualquer grupo: {faltam[:8]}")
    for wid in plano.get("destaques", {}):
        if wid not in ids:
            sys.exit(f"plano inválido: destaque em id inexistente {wid}")


def texto_visivel(t, est):
    t = PONTUACAO_FIM.sub("", t)
    return t.upper() if est["caixa_alta"] else t


def main():
    video, f_pal, f_plano, proj = sys.argv[1:5]
    palavras = json.load(open(f_pal))
    plano = json.load(open(f_plano))
    validar(palavras, plano)
    P = {p["id"]: p for p in palavras}
    est = dict(ESTILOS[plano.get("estilo", "viral")])
    est.update(plano.get("ajustes_estilo", {}))
    W, H, DUR = probe(video)
    vertical = H > W
    rosto = centro_rosto(video, DUR)
    print("rosto:", rosto)

    os.makedirs(os.path.join(proj, "assets"), exist_ok=True)
    os.makedirs(os.path.join(proj, "compositions"), exist_ok=True)
    nome_video = "assets/video" + os.path.splitext(video)[1]
    shutil.copy(video, os.path.join(proj, nome_video))
    os.makedirs(os.path.join(proj, "assets", "fonts"), exist_ok=True)
    emoji_src = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
    if os.path.exists(emoji_src):
        shutil.copy(emoji_src, os.path.join(proj, "assets", "fonts", "NotoColorEmoji.ttf"))

    # ------------------------------------------------ geometria
    # área segura: no vertical a interface do TikTok/Reels ocupa mais a direita
    pad_e, pad_d = ((W * 0.075, W * 0.14) if vertical else (W * 0.11, W * 0.11))
    max_w = W - pad_e - pad_d
    base = est["base_v"] if vertical else est["base_h"]
    escala_w = W / (1080 if vertical else 1920)
    base *= escala_w
    if vertical:
        y_pos = {"baixo": H * 0.585, "centro": H * 0.47, "cima": H * 0.24}
    else:
        y_pos = {"baixo": H - 150 * escala_w, "centro": H * 0.5, "cima": H * 0.16}
    # se há rosto e a legenda "baixo" cairia sobre ele, desce abaixo do queixo
    if rosto and vertical:
        y_queixo = rosto["queixo"] * H + 60 * escala_w
        if y_pos["baixo"] < y_queixo:
            y_pos["baixo"] = min(y_queixo + base, H * 0.66)

    destaques = plano.get("destaques", {})
    grupos = []
    for gi, g in enumerate(plano["grupos"]):
        ws = [P[i] for i in g["palavras"]]
        prox = plano["grupos"][gi + 1]["palavras"][0] if gi + 1 < len(plano["grupos"]) else None
        ini = max(0.0, ws[0]["start"] - 0.06)
        fim = ws[-1]["end"] + 0.35
        if prox:
            fim = min(fim, P[prox]["start"] - 0.06)
        fim = max(fim, ws[-1]["end"])
        fim = min(fim, DUR - 0.02)
        layout = g.get("layout", "linha")
        mult = 1.75 if layout == "impacto" else 1.0
        # tamanho: o grupo cabe em até 2 linhas; a maior palavra cabe numa linha
        chars = sum(len(texto_visivel(w["text"], est)) * (1.3 if w["id"] in destaques else 1) for w in ws) + len(ws)
        maior = max(len(texto_visivel(w["text"], est)) * (1.3 if w["id"] in destaques else 1) for w in ws)
        linhas = (2 if len(ws) > 1 else 1) if layout == "impacto" else (3 if vertical else 2)
        fs = base * mult
        fs = min(fs, max_w * linhas * 0.92 / (chars * est["fator"]))
        fs = min(fs, max_w / (maior * est["fator"] + 0.5))
        fs = max(fs, base * 0.5)
        grupos.append({"i": gi, "ini": ini, "fim": fim, "ws": ws, "layout": layout,
                       "pos": g.get("posicao", "centro" if layout == "impacto" else "baixo"),
                       "fs": round(fs, 1)})

    # ------------------------------------------------ HTML das legendas
    hfont = est["fonte_heroi"]
    css = f"""
#root {{ position:absolute; inset:0; overflow:visible; pointer-events:none; }}
.g {{ position:absolute; left:{pad_e:.0f}px; width:{max_w:.0f}px; display:flex; flex-direction:column; align-items:center;
      transform:translateY(-50%); visibility:hidden; }}
.g.com-emoji {{ transform:translateY(calc(-50% - 0.62em)); }}
.gi {{ display:flex; flex-wrap:wrap; justify-content:center; align-items:baseline;
       max-width:{max_w:.0f}px; column-gap:{est.get('gap', 0.26)}em; row-gap:0.02em; overflow:visible; }}
.w {{ position:relative; display:inline-block; font-family:'{est["fonte"]}',sans-serif;
      font-weight:{est["peso"]}; color:{est["cor"]}; line-height:1.08; letter-spacing:-0.01em;
      -webkit-text-stroke:{est["stroke"]}; paint-order:stroke fill; text-shadow:{est["sombra"]};
      transform-origin:50% 60%; white-space:nowrap; }}
.w .t {{ position:relative; z-index:2; }}
.w .pil {{ position:absolute; left:-0.16em; right:-0.16em; top:0.02em; bottom:-0.04em;
           border-radius:0.2em; z-index:1; opacity:0; }}
.w .risco {{ position:absolute; left:-4%; width:108%; top:52%; height:0.11em; border-radius:0.06em;
             background:currentColor; transform:scaleX(0); transform-origin:0 50%; z-index:3; }}
.w.heroi {{ font-size:1.3em; }}
.w.heroi.serif {{ font-family:'{hfont or est["fonte"]}',serif; font-style:italic; font-weight:700;
                  letter-spacing:0; }}
@font-face {{ font-family:'Noto Color Emoji'; src:url('assets/fonts/NotoColorEmoji.ttf'); }}
.emo {{ display:block; margin-bottom:0.08em; text-align:center; font-family:'Noto Color Emoji',sans-serif;
        line-height:1; -webkit-text-stroke:0; text-shadow:0 10px 30px rgba(0,0,0,.35); }}
"""
    corpo = []
    for g in grupos:
        y = y_pos[g["pos"]]
        partes = []
        emoji = None
        for w in g["ws"]:
            d = destaques.get(w["id"], {})
            cls = ["w"]
            if d.get("tipo") == "heroi":
                cls.append("heroi")
                if hfont:
                    cls.append("serif")
            txt = texto_visivel(w["text"], est)
            if hfont and d.get("tipo") == "heroi":
                txt = PONTUACAO_FIM.sub("", w["text"])  # serif itálica fica melhor sem caixa alta
            extra = '<span class="pil"></span>' if est["ativa"] == "pilula" or d.get("anim") == "pilula" else ""
            if d.get("anim") == "riscado":
                extra += '<span class="risco"></span>'
            partes.append(f'<span id="{w["id"]}" class="{" ".join(cls)}">{extra}<span class="t">{html.escape(txt)}</span></span>')
            if d.get("emoji") and not emoji:
                emoji = (w["id"], d["emoji"])
        emo_html = ""
        if emoji:
            emo_html = (f'<div id="e{g["i"]}" class="emo" style="font-size:{g["fs"]*1.15:.0f}px">{emoji[1]}</div>')
        corpo.append(
            f'<div id="g{g["i"]}" class="g{" com-emoji" if emoji else ""}" style="top:{y:.0f}px;font-size:{g["fs"]}px">'
            f'{emo_html}<div id="gi{g["i"]}" class="gi">{"".join(partes)}</div></div>')

    dados = {
        "grupos": [{"i": g["i"], "ini": g["ini"], "fim": g["fim"], "layout": g["layout"],
                    "emoji": next((w["id"] for w in g["ws"] if destaques.get(w["id"], {}).get("emoji")), None),
                    "ws": [{"id": w["id"], "s": w["start"], "e": w["end"]} for w in g["ws"]]}
                   for g in grupos],
        "destaques": destaques,
        "estilo": {k: est[k] for k in ("revela", "ativa", "cor", "papeis")},
    }
    js = open(os.path.join(os.path.dirname(__file__), "animacoes.js")).read()
    legendas = f"""<template>
<style>{css}</style>
<div id="root" data-composition-id="legendas" data-width="{W}" data-height="{H}"
     data-layout-allow-overflow data-layout-allow-overlap>
{chr(10).join(corpo)}
</div>
<script>
const MAXW = {max_w:.0f};
const DADOS = {json.dumps(dados, ensure_ascii=False)};
{js}
</script>
</template>
"""
    open(os.path.join(proj, "compositions", "legendas.html"), "w").write(legendas)

    # ------------------------------------------------ raiz: vídeo, zooms, flashes
    origem = f'{(rosto["x"] if rosto else 0.5)*100:.1f}% {(rosto["y"] if rosto else 0.42)*100:.1f}%'
    zooms = plano.get("zooms", [])
    flashes = plano.get("flashes", [])
    tl = []
    ir = lambda n: "" if n == 0 else ",immediateRender:false"
    for n, z in enumerate(sorted(zooms, key=lambda z: z["inicio"])):
        s, e, k = z["inicio"], min(z["fim"], DUR), z.get("escala", 1.15)
        if z.get("tipo", "punch") == "suave":
            tl.append(f'tl.fromTo("#video",{{scale:1}},{{scale:{k},duration:{e-s:.3f},ease:"sine.inOut"{ir(n)}}},{s:.3f});')
        else:
            tl.append(f'tl.fromTo("#video",{{scale:{k*0.97:.3f}}},{{scale:{k},duration:{e-s:.3f},ease:"none"{ir(n)}}},{s:.3f});')
        tl.append(f'tl.set("#video",{{scale:1}},{e:.3f});')
    for n, f in enumerate(sorted(flashes, key=lambda f: f["t"])):
        t = f["t"]
        tl.append(f'tl.fromTo("#flash",{{opacity:0}},{{opacity:{f.get("forca",0.55)},duration:0.04{ir(n)}}},{t:.3f});')
        tl.append(f'tl.to("#flash",{{opacity:0,duration:0.22,ease:"power2.out"}},{t+0.04:.3f});')
    fontes = "+".join(sorted({f"family={est['fonte'].replace(' ', '+')}:wght@{est['peso']}"} |
                             ({f"family={hfont.replace(' ', '+')}:ital,wght@1,700"} if hfont else set())))
    raiz = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<link href="https://fonts.googleapis.com/css2?{fontes.replace('+family', '&family')}&display=swap" rel="stylesheet" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:#000; }}
#video {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; object-fit:cover;
          transform-origin:{origem}; }}
#flash {{ position:absolute; inset:0; background:#fff; opacity:0; z-index:5; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}"
     data-width="{W}" data-height="{H}">
  <video id="video" class="clip" src="{nome_video}" data-start="0" data-duration="{DUR:.3f}"
         data-track-index="0" data-has-audio="true" playsinline style="z-index:1"></video>
  <div id="flash" class="clip" data-start="0" data-duration="{DUR:.3f}" data-track-index="1"></div>
  <div id="legendas" data-composition-id="legendas" data-composition-src="compositions/legendas.html"
       data-start="0" data-duration="{DUR:.3f}" data-track-index="2" data-track-kind="captions"
       data-width="{W}" data-height="{H}" style="z-index:10"></div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tl)}
tl.set({{}}, {{}}, {DUR:.3f});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(proj, "index.html"), "w").write(raiz)
    print(f"projeto pronto em {proj}  ({W}x{H}, {DUR:.1f}s, {len(grupos)} grupos, "
          f"{len(destaques)} destaques, {len(zooms)} zooms)")


if __name__ == "__main__":
    main()
