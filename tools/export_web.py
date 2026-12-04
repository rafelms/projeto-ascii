"""Exporta a pose 3D, a letra e a música para a versão web e gera o arquivo único.

Saídas:
    web/motion3d.js       dados de movimento (33 pontos 3D por frame, metros, y para cima)
    web/letra.js          legendas lidas de web/letra.txt
    web/musica.js         web/musica.mp3 (trecho 3:13.5–3:55.5) em base64
    web/WYWH-ascii.html   página completa com tudo embutido (abre direto no navegador)

Para recortar a música de novo (precisa de ffmpeg):
    ffmpeg -ss 193.5 -t 42 -i "<musica completa>.mp3" -ac 2 -ar 44100 -b:a 128k web/musica.mp3

Uso: py tools/export_web.py
"""
import base64
import json
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")


def _gauss_smooth(a: np.ndarray, sigma: float) -> np.ndarray:
    """Suaviza ao longo do eixo 0 (tempo) com kernel gaussiano e borda replicada."""
    if sigma <= 0:
        return a
    r = int(sigma * 3) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    pad = np.concatenate([np.repeat(a[:1], r, 0), a, np.repeat(a[-1:], r, 0)])
    out = np.zeros_like(a)
    for i, w in enumerate(k):
        out += w * pad[i:i + len(a)]
    return out


def _fill_gaps(a: np.ndarray) -> np.ndarray:
    """Interpola linearmente frames sem detecção (NaN)."""
    n = len(a)
    flat = a.reshape(n, -1)
    t = np.arange(n)
    for c in range(flat.shape[1]):
        col = flat[:, c]
        ok = ~np.isnan(col)
        if ok.all() or not ok.any():
            continue
        col[~ok] = np.interp(t[~ok], t[ok], col[ok])
    return flat.reshape(a.shape)


# ---- movimento ----
with open(os.path.join(ROOT, "data", "pose.json"), encoding="utf-8") as f:
    d = json.load(f)
world = d["world"]

# primeiro trecho contínuo longo com a pessoa detectada (+6 frames de margem)
start = next(i for i in range(len(world)) if all(world[i:i + 20])) + 6
world = world[start:]
arr = np.full((len(world), 33, 3), np.nan)
for i, fr in enumerate(world):
    if fr:
        arr[i] = fr
arr = _fill_gaps(arr)
arr[..., 1] *= -1  # y para cima
arr[..., 2] *= -1  # z positivo = em direção à câmera
arr[..., :2] = _gauss_smooth(arr[..., :2], 1.4)
arr[..., 2] = _gauss_smooth(arr[..., 2], 2.5)

flat = [round(float(v), 4) for v in arr.reshape(-1)]
motion_path = os.path.join(WEB, "motion3d.js")
with open(motion_path, "w", encoding="utf-8") as f:
    f.write("// gerado por tools/export_web.py — pose 3D do vídeo de referência (metros, y para cima)\n")
    f.write("window.MOTION=" + json.dumps({"fps": d["fps"], "n": len(arr), "data": flat}, separators=(",", ":")) + ";\n")
print(len(arr), "frames ->", motion_path)

# ---- letra ----
txt_path = os.path.join(WEB, "letra.txt")
lyr = open(txt_path, encoding="utf-8").read() if os.path.exists(txt_path) else ""
letra_path = os.path.join(WEB, "letra.js")
with open(letra_path, "w", encoding="utf-8") as f:
    f.write("// gerado por tools/export_web.py a partir de web/letra.txt\n")
    f.write("window.LYRICS=" + json.dumps(lyr, ensure_ascii=False) + ";\n")
n_lines = sum(1 for s in lyr.splitlines() if s.strip() and not s.strip().startswith("#"))
print(n_lines, "linhas de legenda ->", letra_path)

# ---- música ----
mp3_path = os.path.join(WEB, "musica.mp3")
musica_path = os.path.join(WEB, "musica.js")
with open(musica_path, "w", encoding="utf-8") as f:
    f.write("// gerado por tools/export_web.py a partir de web/musica.mp3\n")
    if os.path.exists(mp3_path):
        b64 = base64.b64encode(open(mp3_path, "rb").read()).decode("ascii")
        f.write('window.MUSIC_B64="' + b64 + '";\n')
        print("musica ->", musica_path, os.path.getsize(musica_path), "bytes")
    else:
        f.write("window.MUSIC_B64=null;\n")
        print("sem web/musica.mp3: página fica sem som")

# ---- arquivo único ----
with open(os.path.join(WEB, "index.html"), encoding="utf-8") as f:
    html = f.read()
for name in ("motion3d.js", "letra.js", "musica.js"):
    tag = f'<script src="{name}"></script>'
    assert tag in html, f"index.html precisa carregar {name}"
    with open(os.path.join(WEB, name), encoding="utf-8") as f:
        js = f.read().replace("</script", "<\\/script")
    html = html.replace(tag, "<script>\n" + js + "</script>")
single_path = os.path.join(WEB, "WYWH-ascii.html")
with open(single_path, "w", encoding="utf-8") as f:
    f.write(html)
print("arquivo unico ->", single_path, os.path.getsize(single_path), "bytes")
