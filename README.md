# ascii-project — peixes e estátua em pontos

<p align="center">
  <img src="docs/preview-peixes.gif" alt="Dois koi nadando em espiral, desenhados em pontos, braille e símbolos" width="800">
</p>

<p align="center">
  Com som e legenda (31 s, 3:14–3:45): <a href="docs/preview-peixes.mp4">docs/preview-peixes.mp4</a>
</p>

Wallpaper animado em HTML (WebGL2), todo em dithering monocromático, no ritmo da música
(Wish You Were Here, trecho 3:14–3:55 em loop):

1. Dois koi nadam em espiral um em volta do outro, em yin-yang, enquanto as legendas
   aparecem (3:16–3:45).
2. Os peixes se enrolam no centro e viram uma estátua grega de mármore com o rosto do
   personagem (cachos, óculos, bigode, cavanhaque, corrente), que dança a coreografia
   gravada em `data/pose.json`.
3. A estátua se desfaz e os peixes voltam.

Tudo é convertido em um de três estilos: pontos (Bayer 8x8), braille (pontos redondos 2x4)
ou símbolos (` .:-=+*#%@` + traços `| / - \` nas bordas). No modo auto ele alterna entre
os três a cada ~7 s.

## Abrir

Abra `web/WYWH-ascii.html` no Chrome, Edge ou Firefox (não precisa instalar nada):

```powershell
start web\WYWH-ascii.html
```

No Linux: `xdg-open web/WYWH-ascii.html`. Clique uma vez para liberar o som.

Como wallpaper: no Windows, Lively Wallpaper (abrir arquivo HTML, com entrada de mouse
ligada); no Linux, um app de wallpaper com suporte a HTML (ex.: Komorebi).
Na URL: `?clean` esconde a dica, `?dot=3` fixa o tamanho do ponto.

## Interação

- **Clique** (ou `Enter`): liga o som e troca na hora entre peixes e estátua; a cena
  escolhida fica ~25 s e depois volta ao ciclo da música.
- **Peixes**: o centro da espiral vai até o cursor; movimento rápido perto da cabeça
  assusta o peixe. O cursor deixa ondas na água.
- **Estátua**: a cabeça segue o cursor; ~4 s sem mexer o mouse e ela volta à dança.
- **Volume**: controle no canto inferior direito (mudo, `−`/`+`, barra clicável, rodinha
  do mouse). O nível fica salvo.

| Tecla | Ação |
|---|---|
| `↑` / `↓` | volume |
| `S` | mudo |
| `M` | estilo (auto / pontos / braille / símbolos) |
| `C` | câmera (auto / corpo inteiro / meio corpo / rosto) |
| `+` / `−` | tamanho do ponto |
| `T` | tom da tinta |
| `L` | lado da luz |
| `F` | tela cheia |
| `Espaço` | pausa |
| `D` | fps e tempo da música |

## Editar

`web/index.html` é o código-fonte (carrega `motion3d.js`, `letra.js` e `musica.js`).
Depois de editar ele, `web/letra.txt` ou `web/musica.mp3`, regere o arquivo único:

```powershell
py tools/export_web.py
```

Dependência: `numpy` (`py -m pip install -r requirements.txt`).

**Legendas** (`web/letra.txt`): uma linha por legenda; `[m:ss.s]` no começo marca quando
ela entra (a tecla `D` mostra o tempo da música). Linhas sem tempo são distribuídas por
igual entre 3:16 e 3:45.

**Música**: `web/musica.mp3` é o trecho 3:13,5–3:55,5, recortado com ffmpeg:

```powershell
ffmpeg -ss 193.5 -t 42 -i "referencias\Pink Floyd - Wish You Were Here (Official Video) - Pink Floyd.mp3" -ac 2 -ar 44100 -b:a 128k web\musica.mp3
```

**Movimento**: `data/pose.json` vem de `tools/extract_pose.py` (precisa de `mediapipe`,
`opencv-python` e do modelo `pose_landmarker_full.task`):

```powershell
py tools/extract_pose.py <video.mp4> <pose_landmarker_full.task> data/pose.json
```

## Estrutura

- `web/index.html` — código-fonte (shaders da estátua, dos peixes e do dithering + JS)
- `web/WYWH-ascii.html` — arquivo único gerado (é o que se abre / usa como wallpaper)
- `web/letra.txt` — legendas · `web/musica.mp3` — trecho da música
- `web/motion3d.js`, `web/letra.js`, `web/musica.js` — gerados por `tools/export_web.py`
- `data/pose.json` — esqueleto 3D extraído do vídeo (33 pontos por frame)
- `tools/export_web.py` — gera os `.js` e o arquivo único
- `tools/extract_pose.py` — extrai a pose de um vídeo
- `referencias/` — imagem e música originais
- `docs/preview-peixes.gif` — prévia do README (9 s: pontos, braille, símbolos)
- `docs/preview-peixes.mp4` — prévia com música e legendas (31 s)
