"""Gera as imagens SVG do README do perfil (cabeçalho animado, ícones, botões e cards)."""
import json, os, subprocess, base64, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

FONTES = {
    'reg':  '/usr/share/fonts/opentype/inter/Inter-Regular.otf',
    'med':  '/usr/share/fonts/opentype/inter/Inter-Medium.otf',
    'semi': '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',
    'bold': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
    'xbold': '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',
    'mono': '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf',
    'monob': '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf',
}
_cache = {}
def fonte(n):
    if n not in _cache:
        f = TTFont(FONTES[n]); _cache[n] = (f, f.getGlyphSet(), f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm)
    return _cache[n]

def largura(txt, f, tam, esp=0):
    _, _, cmap, hmtx, upm = fonte(f)
    return sum(hmtx[cmap.get(ord(c), cmap[ord('?')])][0] for c in txt) * tam / upm + esp * max(len(txt) - 1, 0)

def texto(txt, x, y, f, tam, esp=0, alinhar='start'):
    """Texto convertido em contorno (path), para não depender de fonte instalada."""
    _, gs, cmap, hmtx, upm = fonte(f)
    if alinhar == 'middle': x -= largura(txt, f, tam, esp) / 2
    elif alinhar == 'end': x -= largura(txt, f, tam, esp)
    k = tam / upm; partes = []
    for c in txt:
        g = cmap.get(ord(c), cmap[ord('?')])
        pen = SVGPathPen(gs, ntos=lambda v: ('%.1f' % v).rstrip('0').rstrip('.'))
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        d = pen.getCommands()
        if d: partes.append(d)
        x += hmtx[g][0] * k + esp
    return ' '.join(partes)

def quebrar(txt, f, tam, maxw):
    linhas, atual = [], ''
    for p in txt.split():
        t = (atual + ' ' + p).strip()
        if largura(t, f, tam) <= maxw: atual = t
        else: linhas.append(atual); atual = p
    if atual: linhas.append(atual)
    return linhas

TEMAS = {
    'dark':  dict(bg='#0B1020', panel='#101A2E', panel2='#15213A', borda='#243352', txt='#E6EDF3', mut='#8B98AE',
                  a1='#38BDF8', a2='#818CF8', ok='#22C55E', grade='#1B2742'),
    'light': dict(bg='#FFFFFF', panel='#F6F8FA', panel2='#EEF2F7', borda='#D0D7DE', txt='#1F2328', mut='#59636E',
                  a1='#0969DA', a2='#6D28D9', ok='#1A7F37', grade='#E3E8EF'),
}

def salvar(nome, svg):
    with open(os.path.join(OUT, nome), 'w', encoding='utf-8') as f: f.write(svg)

# ---------------------------------------------------------------- ícones
SI = json.loads(subprocess.check_output(['node', '-e', '''
const s=require("simple-icons");const o={};
for(const k of ["siC","siJavascript","siHtml5","siCss","siBootstrap","siGit","siGithub","siVercel","siPostman","siFigma","siDiscord","siPython","siOpenjdk","siGmail","siMarkdown","siNodedotjs","siExpress","siNpm","siNodemon"]) o[k]=s[k].path;
console.log(JSON.stringify(o))'''], cwd=os.path.dirname(os.path.abspath(__file__))))

def si(nome):
    return lambda cor: f'<path fill="{cor}" d="{SI[nome]}"/>'

def traco(conteudo):
    """Ícone desenhado à mão em linhas (viewBox 24)."""
    return lambda cor: f'<g fill="none" stroke="{cor}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{conteudo}</g>'

ICONES = {
    'C': si('siC'), 'JavaScript': si('siJavascript'), 'HTML5': si('siHtml5'), 'CSS3': si('siCss'),
    'Bootstrap': si('siBootstrap'), 'Git': si('siGit'), 'GitHub': si('siGithub'), 'Vercel': si('siVercel'),
    'Postman': si('siPostman'), 'Figma': si('siFigma'), 'BDFD': si('siDiscord'), 'Python': si('siPython'),
    'Java': si('siOpenjdk'), 'Markdown': si('siMarkdown'),
    'Node.js': si('siNodedotjs'), 'Express': si('siExpress'), 'npm': si('siNpm'), 'Nodemon': si('siNodemon'),
    'API REST': traco('<path d="M8 4H7a2 2 0 0 0-2 2v4l-2 2 2 2v4a2 2 0 0 0 2 2h1M16 4h1a2 2 0 0 1 2 2v4l2 2-2 2v4a2 2 0 0 1-2 2h-1"/><path d="M9.5 12h5M12.5 9.5 15 12l-2.5 2.5"/>'),
    'capelo': lambda cor: f'<g fill="{cor}"><path d="M12 3.5 1.5 8.8 12 14l10.5-5.2z"/><path d="M5.8 11.6v4.2c0 1.7 2.8 3.3 6.2 3.3s6.2-1.6 6.2-3.3v-4.2L12 14.7z"/><rect x="20.2" y="9" width="1.5" height="6.5" rx=".7"/></g>',
    'pessoas': lambda cor: f'<g fill="{cor}"><circle cx="9" cy="7.8" r="3.3"/><path d="M2.5 19.5c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6z"/><circle cx="16.8" cy="8.6" r="2.7" opacity=".75"/><path d="M15.6 13.7c3.3-.5 6.2 1.9 6.2 5.8h-4.6c0-2.3-.6-4.2-1.6-5.8z" opacity=".75"/></g>',
    'codigo': traco('<path d="M8 7 3 12l5 5M16 7l5 5-5 5M14 4l-4 16"/>'),
    'camadas': lambda cor: f'<path fill="{cor}" d="M12 3 2 8l10 5 10-5z"/><g fill="none" stroke="{cor}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"><path d="m2 12.2 10 5 10-5M2 16.4l10 5 10-5"/></g>',
    'maleta': lambda cor: f'<g fill="{cor}"><path d="M9 4.5h6a1.5 1.5 0 0 1 1.5 1.5v1.5h-2V6.5h-5v1H7.5V6A1.5 1.5 0 0 1 9 4.5z"/><rect x="2.5" y="8" width="19" height="12" rx="2.2"/></g><rect x="10.5" y="12" width="3" height="2.6" rx=".6" fill="#00000066"/>',
    'raio': lambda cor: f'<path fill="{cor}" d="M13.5 2 4.5 13.5h6.2L9.8 22l9.7-12.2h-6.3z"/>',
    # arquivo binário: folha com a dobra e os bits 1 0 / 0 1 dentro
    'binario': traco('<path d="M14 2.5H7a2 2 0 0 0-2 2v15a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-12z"/><path d="M14 2.5v5h5"/>'
                     '<path d="M8.6 10.2l1-.7v4.2"/><rect x="11.6" y="9.5" width="2.6" height="4.2" rx="1.3"/>'
                     '<rect x="8.1" y="15.3" width="2.6" height="4.2" rx="1.3"/><path d="M12.9 16l1-.7v4.2"/>'),
    'VS Code': traco('<path d="M8 7 3 12l5 5M16 7l5 5-5 5M14 4l-4 16"/>'),
    'Power BI': lambda cor: f'<g fill="{cor}"><rect x="3" y="13" width="4.5" height="8" rx="1.2"/><rect x="9.75" y="8" width="4.5" height="13" rx="1.2"/><rect x="16.5" y="3" width="4.5" height="18" rx="1.2"/></g>',
    'Excel': traco('<rect x="3" y="3" width="18" height="18" rx="2.5"/><path d="M3 9h18M3 15h18M9 3v18"/>'),
    'TOTVS PIMS': traco('<circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/><circle cx="12" cy="12" r="6.3"/>'),
    'Scrum': traco('<path d="M20 12a8 8 0 1 1-2.4-5.7"/><path d="M20 3.5v4.8h-4.8"/><circle cx="12" cy="12" r="2.2"/>'),
    'IEEE 830': traco('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M8.5 12.5h7M8.5 16h7"/>'),
    'LinkedIn': lambda cor: f'<rect x="2" y="2" width="20" height="20" rx="3.5" fill="{cor}"/><path fill="#00000000" d=""/>',
    'web': traco('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3z"/>'),
    'terminal': traco('<rect x="2.5" y="4" width="19" height="16" rx="2.5"/><path d="m7 9.5 3 2.5-3 2.5M12.5 15h4.5"/>'),
    'trator': traco('<circle cx="7" cy="16" r="4"/><circle cx="18" cy="17.5" r="2.5"/><path d="M4 12V6h6l2 6h6.5a1.5 1.5 0 0 1 1.5 1.5V15M11 16h4.5M7 6V3.5"/>'),
}

def linkedin(cor, bg):
    # "in" vazado dentro do quadrado
    return (f'<rect x="2" y="2" width="20" height="20" rx="3.5" fill="{cor}"/>'
            f'<g fill="{bg}"><rect x="6" y="9.5" width="2.6" height="8.5" rx=".4"/><circle cx="7.3" cy="6.9" r="1.5"/>'
            f'<path d="M10.6 9.5h2.5v1.2c.5-.8 1.5-1.4 2.8-1.4 2.1 0 3.1 1.3 3.1 3.6V18h-2.6v-4.6c0-1.1-.4-1.8-1.4-1.8s-1.8.7-1.8 1.9V18h-2.6z"/></g>')

def icone(nome, cor, x, y, tam, bg):
    s = tam / 24
    corpo = linkedin(cor, bg) if nome == 'LinkedIn' else ICONES[nome](cor)
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})">{corpo}</g>'

def linha_icones(arq, nomes, tema):
    t = TEMAS[tema]; tile, gap, lab = 76, 18, 30
    larg = max(tile, max(largura(n, 'mono', 12.5) for n in nomes) + 8)
    W = int(len(nomes) * larg + (len(nomes) - 1) * gap + 4); H = tile + lab + 4
    els = []
    for i, n in enumerate(nomes):
        cx = 2 + i * (larg + gap) + larg / 2
        els.append(f'<rect x="{cx - tile/2:.1f}" y="2" width="{tile}" height="{tile}" rx="18" fill="{t["panel"]}" stroke="{t["borda"]}" stroke-width="1.5"/>')
        els.append(icone(n, t['txt'], cx - 17, 2 + tile/2 - 17, 34, t['panel']))
        els.append(f'<path fill="{t["mut"]}" d="{texto(n, cx, tile + 24, "mono", 12.5, alinhar="middle")}"/>')
    salvar(arq, f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{", ".join(nomes)}"><title>{", ".join(nomes)}</title>{"".join(els)}</svg>')

# ---------------------------------------------------------------- botões de contato
def botao(arq, nome_icone, rotulo, tema):
    t = TEMAS[tema]; tam = 15
    W = int(18 + 22 + 10 + largura(rotulo, 'semi', tam) + 20); H = 44
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{rotulo}"><title>{rotulo}</title>'
           f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{t["a1"]}"/><stop offset="1" stop-color="{t["a2"]}"/></linearGradient></defs>'
           f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="21" fill="{t["panel"]}" stroke="url(#g)" stroke-width="1.5"/>'
           f'{icone(nome_icone, t["a1"], 18, 11, 22, t["panel"])}'
           f'<path fill="{t["txt"]}" d="{texto(rotulo, 50, 27.5, "semi", tam)}"/></svg>')
    salvar(arq, svg)

# ---------------------------------------------------------------- cabeçalho animado
def cabecalho(arq, tema, L):
    t = TEMAS[tema]; W, H = 1200, 360
    cmd = '$ whoami'; x0 = 64
    # digitação do comando: o recorte cresce letra a letra (SMIL, funciona dentro de <img>)
    n = len(cmd); larg_letra = largura('a', 'monob', 24)
    ws = ';'.join(f'{larg_letra * i:.1f}' for i in range(n + 1))
    kt = ';'.join(f'{i / n:.3f}' for i in range(n + 1))
    xs = ';'.join(f'{x0 + larg_letra * i + 4:.1f}' for i in range(n + 1))
    # grade de "commits" à direita, acendendo em onda
    gx, gy, cel, gap, cols, lins = 842, 96, 20, 6, 11, 7
    niveis = [.25, .45, .7, 1]
    import random; random.seed(7)
    grade = []
    for c in range(cols):
        for r in range(lins):
            nv = random.choice(niveis)
            atraso = (c + r) * 0.12
            grade.append(f'<rect class="q" x="{gx + c*(cel+gap)}" y="{gy + r*(cel+gap)}" width="{cel}" height="{cel}" rx="5" '
                         f'fill="url(#g)" fill-opacity="{nv}" style="animation-delay:{atraso:.2f}s"/>')
    # chips
    chips, cx = [], x0
    for i, ch in enumerate(L['chips']):
        w = largura(ch, 'monob', 14) + 32
        chips.append(f'<g class="fade" style="animation-delay:{2.3 + i*0.18:.2f}s"><rect x="{cx}" y="290" width="{w:.1f}" height="34" rx="17" fill="{t["panel2"]}" stroke="{t["borda"]}" stroke-width="1.5"/>'
                     f'<path fill="{t["a1"]}" d="{texto(ch, cx + w/2, 312, "monob", 14, alinhar="middle")}"/></g>')
        cx += w + 12
    nome_d = texto(L['nome'], x0, 182, 'xbold', 60, esp=-1)
    sub_d = texto(L['sub'], x0, 226, 'med', 22)
    st_d = texto(L['status'], x0 + 22, 266, 'mono', 15.5)
    barra = texto(L['barra'], W/2, 37, 'mono', 13, alinhar='middle')
    rodape = texto(L['grade'], gx + (cols*(cel+gap)-gap)/2, gy + lins*(cel+gap) + 26, 'mono', 12.5, alinhar='middle')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{L['aria']}">
<title>{L['aria']}</title>
<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['a1']}"/><stop offset="1" stop-color="{t['a2']}"/></linearGradient>
<linearGradient id="gn" x1="0" x2="1"><stop offset="0" stop-color="{t['txt']}"/><stop offset=".55" stop-color="{t['a1']}"/><stop offset="1" stop-color="{t['a2']}"/></linearGradient>
<radialGradient id="luz"><stop offset="0" stop-color="{t['a1']}" stop-opacity=".22"/><stop offset="1" stop-color="{t['a1']}" stop-opacity="0"/></radialGradient>
<radialGradient id="luz2"><stop offset="0" stop-color="{t['a2']}" stop-opacity=".18"/><stop offset="1" stop-color="{t['a2']}" stop-opacity="0"/></radialGradient>
<pattern id="pontos" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{t['grade']}"/></pattern>
<clipPath id="card"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20"/></clipPath>
<clipPath id="digita"><rect x="{x0}" y="80" width="0" height="40"><animate attributeName="width" values="{ws}" keyTimes="{kt}" calcMode="discrete" begin="0.4s" dur="1s" fill="freeze"/></rect></clipPath>
</defs>
<style>
.fade{{opacity:0;animation:sobe .7s cubic-bezier(.2,.7,.2,1) both}}
@keyframes sobe{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
.q{{animation:pulsa 3.2s ease-in-out infinite}}
@keyframes pulsa{{0%,100%{{opacity:.35}}45%{{opacity:1}}}}
.cursor{{animation:pisca 1s steps(1) infinite}}
@keyframes pisca{{50%{{opacity:0}}}}
.ponto{{animation:vivo 2s ease-in-out infinite;transform-origin:{x0+7}px 261px}}
@keyframes vivo{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
.luz{{animation:flutua 9s ease-in-out infinite alternate}}
@keyframes flutua{{from{{transform:translate(0,0)}}to{{transform:translate(-90px,30px)}}}}
@media (prefers-reduced-motion:reduce){{.fade,.q,.cursor,.ponto,.luz{{animation:none;opacity:1}}}}
</style>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{t['bg']}"/>
<rect width="{W}" height="{H}" fill="url(#pontos)"/>
<circle class="luz" cx="980" cy="80" r="300" fill="url(#luz)"/>
<circle class="luz" cx="260" cy="380" r="280" fill="url(#luz2)" style="animation-delay:-4s"/>
<rect y="0" width="{W}" height="58" fill="{t['panel']}" fill-opacity=".85"/>
<rect y="57" width="{W}" height="1" fill="{t['borda']}"/>
<circle cx="32" cy="29" r="6.5" fill="#FF5F57"/><circle cx="54" cy="29" r="6.5" fill="#FEBC2E"/><circle cx="76" cy="29" r="6.5" fill="#28C840"/>
<path fill="{t['mut']}" d="{barra}"/>
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="none" stroke="{t['borda']}" stroke-width="1.5"/>
<g clip-path="url(#digita)"><path fill="{t['a1']}" d="{texto(cmd, x0, 108, 'monob', 24)}"/></g>
<rect class="cursor" x="{x0 + 4}" y="86" width="12" height="27" rx="2" fill="{t['a1']}"><animate attributeName="x" values="{xs}" keyTimes="{kt}" calcMode="discrete" begin="0.4s" dur="1s" fill="freeze"/></rect>
<g class="fade" style="animation-delay:1.5s"><path fill="url(#gn)" d="{nome_d}"/></g>
<g class="fade" style="animation-delay:1.8s"><path fill="{t['txt']}" d="{sub_d}"/></g>
<g class="fade" style="animation-delay:2.05s"><circle class="ponto" cx="{x0+7}" cy="261" r="6" fill="{t['ok']}"/><path fill="{t['mut']}" d="{st_d}"/></g>
{''.join(chips)}
<g class="fade" style="animation-delay:.9s">{''.join(grade)}<path fill="{t['mut']}" d="{rodape}"/></g>
</svg>'''
    salvar(arq, svg)

# ---------------------------------------------------------------- cards de projeto
def card(arq, tema, P):
    t = TEMAS[tema]; W, H = 600, 330; pad = 36
    els = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="{t["panel"]}" stroke="{t["borda"]}" stroke-width="1.5"/>',
           f'<rect x="0" y="0" width="{W}" height="6" fill="url(#g)" clip-path="url(#c)"/>',
           f'<rect x="{pad}" y="34" width="54" height="54" rx="14" fill="{t["panel2"]}" stroke="{t["borda"]}" stroke-width="1.5"/>',
           icone(P['icone'], t['a1'], pad + 13, 47, 28, t['panel2']),
           f'<path fill="{t["mut"]}" d="{texto(P["sobre"], pad + 72, 57, "monob", 12, esp=1.2)}"/>',
           f'<path fill="{t["a1"]}" d="{texto(P["onde"], pad + 72, 79, "mono", 13.5)}"/>']
    y = 140
    for ln in quebrar(P['titulo'], 'bold', 30, W - 2*pad):
        els.append(f'<path fill="{t["txt"]}" d="{texto(ln, pad, y, "bold", 30, esp=-.3)}"/>'); y += 38
    y += 4
    for ln in quebrar(P['desc'], 'reg', 17, W - 2*pad):
        els.append(f'<path fill="{t["mut"]}" d="{texto(ln, pad, y, "reg", 17)}"/>'); y += 26
    cx = pad
    for ch in P['chips']:
        w = largura(ch, 'mono', 13) + 26
        els.append(f'<rect x="{cx}" y="{H-62}" width="{w:.1f}" height="30" rx="15" fill="{t["panel2"]}" stroke="{t["borda"]}" stroke-width="1.2"/>'
                   f'<path fill="{t["txt"]}" d="{texto(ch, cx + w/2, H-42, "mono", 13, alinhar="middle")}"/>')
        cx += w + 10
    salvar(arq, f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{P["titulo"]}"><title>{P["titulo"]}</title>'
                f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{t["a1"]}"/><stop offset="1" stop-color="{t["a2"]}"/></linearGradient><clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20"/></clipPath></defs>{"".join(els)}</svg>')


# ---------------------------------------------------------------- cabeçalho: terminal com arte ASCII
import cena as CENA
from xml.sax.saxutils import escape
from PIL import Image

def cabecalho_terminal(arq, tema, L):
    """Janela de terminal: `cat gustavo.info`, `echo $STATUS` e, à direita, o canavial em ASCII."""
    t = TEMAS[tema]; W, H = 1200, 440; x0 = 48
    sol = '#FBBF24' if tema == 'dark' else '#C2410C'
    arte = '#A3AFC4' if tema == 'dark' else '#6E7781'
    img, geo = CENA.cena(); linhas = CENA.ascii_linhas(img)
    # área da arte (à direita, atrás do texto)
    ax, ay, aw = 592, 66, 590; cw = aw / CENA.COLS; fs = cw / .6; lh = (H - ay - 14) / CENA.ROWS
    esc = aw / (CENA.COLS * CENA.CW)                       # pixels da cena -> pixels do SVG
    # separa os caracteres do sol (camada dourada) do resto
    scx, scy, srr = geo['sx'], geo['hz'], geo['sr'] * 2.05
    base, dourado = [], []
    for r, ln in enumerate(linhas):
        b, g = '', ''
        for c, ch in enumerate(ln):
            px, py = (c + .5) * CENA.CW, (r + .5) * CENA.CH
            if ch != ' ' and math.hypot(px - scx, py - scy) < srr and py <= scy + CENA.CH: g += ch; b += ' '
            else: b += ch; g += ' '
        base.append(b); dourado.append(g)
    def camada(ls, cor, extra=''):
        return f'<g fill="{cor}" {extra}>' + ''.join(
            f'<text x="{ax}" y="{ay + (i + 1) * lh:.1f}" textLength="{aw}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{escape(l)}</text>'
            for i, l in enumerate(ls) if l.strip()) + '</g>'
    # estrelas piscando no céu vazio
    import random; random.seed(21); estrelas = []
    for _ in range(400):
        r, c = random.randint(0, int(CENA.ROWS * .42)), random.randint(0, CENA.COLS - 1)
        if linhas[r][c] == ' ' and all(abs(c - c2) > 3 or abs(r - r2) > 1 for r2, c2, _ in estrelas):
            estrelas.append((r, c, random.choice(['.', '.', '+', '*', "'"])))
        if len(estrelas) >= 34: break
    est = ''.join(f'<text class="tw" x="{ax + c * cw:.1f}" y="{ay + (r + 1) * lh:.1f}" style="animation-delay:{random.uniform(0, 4):.2f}s">{escape(ch)}</text>'
                  for r, c, ch in estrelas)
    # fumaça saindo do escapamento
    fx = ax + (geo['tx'] + 63.5 * geo['k']) * esc; fy = ay + (geo['base'] - 66 * geo['k']) * esc
    fum = ''.join(f'<text class="fum" x="{fx - 2:.1f}" y="{fy:.1f}" style="animation-delay:{i * .8:.1f}s">{ch}</text>' for i, ch in enumerate('o°o'))
    # texto do terminal (contornos)
    T = lambda txt, x, y, f='mono', tam=17, cor=None: f'<path fill="{cor or t["txt"]}" d="{texto(txt, x, y, f, tam)}"/>'
    usr = 'gustavo@devnexus'; wl = largura('a', 'monob', 18)
    def prompt(y, cmd, ini, dur, idc):
        px = x0 + largura(usr + ':~$ ', 'monob', 18)
        n = len(cmd); ws = ';'.join(f'{wl * i:.1f}' for i in range(n + 1)); kt = ';'.join(f'{i / n:.3f}' for i in range(n + 1))
        return (f'<g class="fade" style="animation-delay:{ini - .3:.2f}s">{T(usr, x0, y, "monob", 18, t["a1"])}{T(":", x0 + largura(usr, "monob", 18), y, "monob", 18, t["mut"])}'
                f'{T("~", x0 + largura(usr + ":", "monob", 18), y, "monob", 18, t["a2"])}{T("$", x0 + largura(usr + ":~", "monob", 18), y, "monob", 18, t["mut"])}</g>'
                f'<clipPath id="{idc}"><rect x="{px}" y="{y - 22}" width="0" height="30"><animate attributeName="width" values="{ws}" keyTimes="{kt}" calcMode="discrete" begin="{ini}s" dur="{dur}s" fill="freeze"/></rect></clipPath>'
                f'<g clip-path="url(#{idc})">{T(cmd, px, y, "monob", 18)}</g>')
    y = 112; corpo = [prompt(y, L['cmd1'], .5, .9, 'd1')]
    kw = max(largura(k, 'mono', 17) for k, _ in L['info'])
    y += 44
    for i, (k, v) in enumerate(L['info']):
        corpo.append(f'<g class="fade" style="animation-delay:{1.5 + i * .12:.2f}s"><rect x="{x0 + 2}" y="{y - 16}" width="2.5" height="22" fill="{t["a1"]}" opacity=".7"/>'
                     f'{T(k, x0 + 18, y, "mono", 17, t["mut"])}{T(":", x0 + 30 + kw, y, "mono", 17, t["mut"])}{T(v, x0 + 52 + kw, y, "mono", 17)}</g>')
        y += 31
    y += 22; corpo.append(prompt(y, L['cmd2'], 2.9, .6, 'd2'))
    y += 36; st = L['status']
    corpo.append(f'<g class="fade" style="animation-delay:3.7s">{T(st, x0, y, "mono", 17, t["ok"])}</g>'
                 f'<rect class="fade cursor" style="animation-delay:3.7s" x="{x0 + largura(st, "mono", 17) + 6:.1f}" y="{y - 17}" width="11" height="22" rx="1.5" fill="{t["txt"]}"/>')
    barra_esq = texto(L['barra'], 150, 31, 'mono', 14)
    dir_txt = L['barra_dir']; bx = W - 32; partes = []
    for i, seg in enumerate(reversed(dir_txt)):
        w = largura(seg, 'mono', 14); bx -= w
        partes.append(f'<path fill="{t["txt"] if i == 0 else t["mut"]}" d="{texto(seg, bx, 31, "mono", 14)}"/>')
        bx -= 14
        if i < len(dir_txt) - 1: partes.append(f'<rect x="{bx:.1f}" y="18" width="1.3" height="18" fill="{t["borda"]}"/>'); bx -= 14
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{L['aria']}">
<title>{L['aria']}</title>
<defs>
<clipPath id="card"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18"/></clipPath>
<linearGradient id="mask-g" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".25"/><stop offset=".12" stop-color="#fff"/></linearGradient>
<mask id="some"><rect x="{ax}" y="0" width="{aw}" height="{H}" fill="url(#mask-g)"/></mask>
<radialGradient id="brilho" cx="{(ax + scx * esc) / W:.3f}" cy="{(ay + scy * esc * (lh / (CENA.CH * esc))) / H:.3f}" r=".32"><stop offset="0" stop-color="{sol}" stop-opacity="{.13 if tema == 'dark' else .10}"/><stop offset="1" stop-color="{sol}" stop-opacity="0"/></radialGradient>
</defs>
<style>
.fade{{opacity:0;animation:entra .6s ease-out both}}
@keyframes entra{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:none}}}}
.cursor{{animation:entra .1s both,pisca 1.05s steps(1) 3.8s infinite}}
@keyframes pisca{{50%{{opacity:0}}}}
.tw{{animation:tw 3.6s ease-in-out infinite}}
@keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:1}}}}
.fum{{opacity:0;animation:fum 2.4s ease-out infinite}}
@keyframes fum{{0%{{opacity:0;transform:translate(0,0)}}20%{{opacity:.9}}100%{{opacity:0;transform:translate(-26px,-34px)}}}}
.sol{{animation:sol 5s ease-in-out infinite}}
@keyframes sol{{0%,100%{{opacity:.85}}50%{{opacity:1}}}}
.arte{{animation:aparece 1.6s ease-out .2s both}}
@keyframes aparece{{from{{opacity:0}}to{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.fade,.cursor,.tw,.fum,.sol,.arte{{animation:none;opacity:1}}.fum{{opacity:0}}}}
</style>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{t['bg']}"/>
<rect width="{W}" height="{H}" fill="url(#brilho)"/>
<g class="arte" mask="url(#some)" font-family="'JetBrains Mono',Consolas,Menlo,monospace" font-size="{fs:.2f}" style="white-space:pre">
{camada(base, arte)}
<g class="sol">{camada(dourado, sol)}</g>
<g fill="{t['txt']}">{est}</g>
<g fill="{arte}" font-size="{fs * 1.3:.2f}">{fum}</g>
</g>
<rect width="{W}" height="50" fill="{t['panel']}"/>
<rect y="49" width="{W}" height="1.3" fill="{t['borda']}"/>
<circle cx="30" cy="25" r="6.5" fill="#FF5F57"/><circle cx="52" cy="25" r="6.5" fill="#FEBC2E"/><circle cx="74" cy="25" r="6.5" fill="#28C840"/>
<path fill="{t['txt']}" d="{barra_esq}"/>
{''.join(partes)}
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="none" stroke="{t['borda']}" stroke-width="1.5"/>
{''.join(corpo)}
</svg>"""
    salvar(arq, svg)


# ---------------------------------------------------------------- cabeçalho v3: nome grande + trator/DevNexus alternando
def cabecalho_v3(arq, tema, L):
    t = TEMAS[tema]; W, H = 1200, 700; x0 = 56
    sol = '#FBBF24' if tema == 'dark' else '#D97706'
    azul_campo = '#2563EB' if tema == 'dark' else '#93C5FD'
    azul_trator = '#38BDF8' if tema == 'dark' else '#0369A1'
    logo_cor = {'branco': t['txt'], 'azul': '#7DB8FF' if tema == 'dark' else '#2563EB', 'marinho': '#3B82F6' if tema == 'dark' else '#1E3A8A'}
    # ---- arte da direita
    ax, ay, aw, ah = 632, 70, 540, 488
    COLS = 122; cw = aw / COLS; fs = cw / .6; lh = cw * 9 / 5; ROWS = int(ah / lh)
    camadas, geo = CENA.cena_trator(COLS, ROWS)
    import numpy as np
    sil = np.asarray(camadas['silhueta'], dtype=float)
    campo = np.asarray(camadas['campo'], dtype=float) * (sil < 60)          # o trator tapa o campo
    L_campo = CENA.ascii_camada(Image.fromarray(campo.astype('uint8')), COLS, ROWS)
    L_trator = CENA.ascii_camada(camadas['trator'], COLS, ROWS)
    L_sol = CENA.ascii_camada(camadas['sol'], COLS, ROWS)
    def mistura(cima, baixo):                                               # caractere de cima tem prioridade
        return [''.join(b if a == ' ' else ' ' for a, b in zip(la, lb)) for la, lb in zip(cima, baixo)]
    L_campo = mistura(L_trator, mistura(L_sol, L_campo)); L_sol = mistura(L_trator, L_sol)
    def linhas_txt(ls, x, y, larg):
        return ''.join(f'<text x="{x:.1f}" y="{y + (i + 1) * lh:.1f}" textLength="{larg:.1f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{escape(l)}</text>'
                       for i, l in enumerate(ls) if l.strip())
    # logo (só o símbolo), centralizado na área da arte
    LC = 74; Lg, LR = CENA.logo_ascii(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'devnexus-icone.png'), LC, 60)
    lw = LC * cw; lx = ax + aw * .57 - lw / 2; ly = ay + (ah - LR * lh) / 2 - 10
    logo = ''.join(f'<g fill="{logo_cor[k]}">{linhas_txt(v, lx, ly, lw)}</g>' for k, v in Lg.items())
    ocx, ocy = ax + aw * .57, ay + ah / 2
    # fumaça do escapamento
    esc = aw / (COLS * 5)
    fx = ax + (geo['tx'] + geo['cano'][0] * geo['k']) * esc; fy = ay + (geo['base'] - geo['cano'][1] * geo['k']) * esc * (lh / (9 * esc))
    fum = ''.join(f'<text class="fum" x="{fx - 3:.1f}" y="{fy:.1f}" style="animation-delay:{i * .7:.1f}s">{ch}</text>' for i, ch in enumerate('o°o'))
    # grade de commits no canto (degraus)
    grade = []; import random; random.seed(3)
    for r in range(6):
        for c in range(6):
            if c < r - 1: continue
            op = random.choice([.25, .4, .6, 1])
            grade.append(f'<rect class="q" x="{1172 - (6 - c) * 23:.0f}" y="{82 + r * 23}" width="17" height="17" rx="3.5" fill="{t["a1"]}" fill-opacity="{op}" style="animation-delay:{(r + c) * .15:.2f}s"/>')
    # ---- textos (contornos)
    T = lambda txt, x, y, f='mono', tam=18, cor=None, esp=0: f'<path fill="{cor or t["txt"]}" d="{texto(txt, x, y, f, tam, esp)}"/>'
    usr = 'gustavo@devnexus:~$ '; wl = largura('a', 'mono', 20)
    def digita(txt, x, y, tam, f, cor, ini, dur, idc):
        n = len(txt); w1 = largura('a', f, tam)
        ws = ';'.join(f'{w1 * i:.1f}' for i in range(n + 1)); kt = ';'.join(f'{i / n:.3f}' for i in range(n + 1))
        return (f'<clipPath id="{idc}"><rect x="{x}" y="{y - tam - 4}" width="0" height="{tam + 10}"><animate attributeName="width" values="{ws}" keyTimes="{kt}" calcMode="discrete" begin="{ini}s" dur="{dur}s" fill="freeze"/></rect></clipPath>'
                f'<g clip-path="url(#{idc})">{T(txt, x, y, f, tam, cor)}</g>', ws, kt)
    els = []
    # linha 1: whoami
    y = 122; els.append(T(usr, x0, y, 'mono', 20, t['a1']))
    px = x0 + largura(usr, 'mono', 20); d1, ws1, kt1 = digita('whoami', px, y, 20, 'mono', t['txt'], .4, .6, 'd1'); els.append(d1)
    els.append(f'<rect class="sublinhado" x="{px + largura("whoami ", "mono", 20):.1f}" y="{y + 2}" width="12" height="3" fill="{t["txt"]}"/>')
    # nome
    y = 214; nm1, nm2 = L['nome']
    chev = f'<path fill="url(#gn)" d="M{x0} {y - 46}l34 22-34 22v-12l17-10-17-10z"/>'
    xn = x0 + 52
    els.append(f'<g class="fade" style="animation-delay:1.1s">{chev}{T(nm1, xn, y, "xbold", 70, t["txt"], -1.5)}'
               f'<path fill="url(#gn)" d="{texto(nm2, xn + largura(nm1 + " ", "xbold", 70, -1.5), y, "xbold", 70, -1.5)}"/></g>')
    y = 260
    sub, forte = L['sub']
    els.append(f'<g class="fade" style="animation-delay:1.35s">{T(sub, x0, y, "med", 23, t["mut"])}{T(forte, x0 + largura(sub + " ", "med", 23), y, "bold", 23, t["txt"])}</g>')
    els.append(f'<rect class="fade" style="animation-delay:1.5s" x="{x0}" y="288" width="560" height="1.5" fill="url(#div)"/>')
    # linhas de informação com ícones
    y = 336; kw = max(largura(k, 'mono', 19) for _, k, _ in L['info'])
    for i, (ic, k, v) in enumerate(L['info']):
        els.append(f'<g class="fade" style="animation-delay:{1.65 + i * .12:.2f}s">{icone(ic, t["a1"], x0, y - 19, 24, t["bg"])}'
                   f'{T(k, x0 + 44, y, "mono", 19, t["a1"])}{T(":", x0 + 56 + kw, y, "mono", 19, t["mut"])}{T(v, x0 + 80 + kw, y, "mono", 19)}</g>')
        y += 39
    # prompt final + status verde digitado
    y = 600; els.append(f'<g class="fade" style="animation-delay:2.4s">{T(usr, x0, y, "mono", 20, t["a1"])}</g>')
    px = x0 + largura(usr, 'mono', 20); st = L['status']
    d2, ws2, kt2 = digita(st, px, y, 18, 'mono', t['ok'], 2.9, 2.4, 'd2'); els.append(d2)
    xs = ';'.join(f'{px + float(v) + 4:.1f}' for v in ws2.split(';'))
    els.append(f'<rect class="fade cursor" style="animation-delay:2.4s" x="{px + 4:.1f}" y="{y - 19}" width="12" height="24" rx="1.5" fill="{t["ok"]}">'
               f'<animate attributeName="x" values="{xs}" keyTimes="{kt2}" calcMode="discrete" begin="2.9s" dur="2.4s" fill="freeze"/></rect>')
    # chips de baixo
    cx = x0; ychip = 628
    for i, (ic, rot, cor_ic) in enumerate(L['chips']):
        w = largura(rot, 'monob', 17) + 82
        cor = {'a1': t['a1'], 'sol': sol}[cor_ic]
        els.append(f'<g class="fade" style="animation-delay:{3.2 + i * .15:.2f}s"><rect x="{cx}" y="{ychip}" width="{w:.1f}" height="50" rx="25" fill="{t["panel"]}" stroke="url(#gb)" stroke-width="1.6"/>'
                   f'{icone(ic, cor, cx + 22, ychip + 13, 24, t["panel"])}{T(rot, cx + 60, ychip + 31, "monob", 17, t["a1"])}</g>')
        cx += w + 18
    rod = L['rodape']
    els.append(T(rod, W - 40 - largura(rod, 'mono', 16, 2.2), ychip + 31, 'mono', 16, t['mut'], 2.2))
    # barra de título
    barra = [f'<path fill="{t["txt"]}" d="{texto(L["barra"], 150, 35, "mono", 16)}"/>']
    bx = W - 34
    segs = L['barra_dir']
    for i, seg in enumerate(reversed(segs)):
        w = largura(seg, 'mono', 16); bx -= w
        barra.append(f'<path fill="{t["txt"]}" d="{texto(seg, bx, 35, "mono", 16)}"/>'); bx -= 16
        if i < len(segs) - 1: barra.append(f'<rect x="{bx:.1f}" y="20" width="1.3" height="20" fill="{t["borda"]}"/>'); bx -= 16
    barra.append(f'<circle class="vivo" cx="{bx + 6:.1f}" cy="29.5" r="5.5" fill="{t["ok"]}"/>')
    ciclo = 16
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{L['aria']}">
<title>{L['aria']}</title>
<defs>
<clipPath id="card"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="26"/></clipPath>
<linearGradient id="gn" x1="0" x2="1"><stop offset="0" stop-color="{t['a1']}"/><stop offset="1" stop-color="#3B82F6"/></linearGradient>
<linearGradient id="gb" x1="0" x2="1"><stop offset="0" stop-color="{t['a1']}" stop-opacity=".7"/><stop offset="1" stop-color="{t['a2']}" stop-opacity=".7"/></linearGradient>
<linearGradient id="borda" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['a1']}"/><stop offset=".5" stop-color="{t['borda']}"/><stop offset="1" stop-color="{t['a2']}"/></linearGradient>
<linearGradient id="div" x1="0" x2="1"><stop offset="0" stop-color="{t['borda']}"/><stop offset=".15" stop-color="{t['a1']}" stop-opacity=".6"/><stop offset="1" stop-color="{t['borda']}" stop-opacity="0"/></linearGradient>
<linearGradient id="m-g" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".18" stop-color="#fff"/></linearGradient>
<linearGradient id="m-v" x1="0" y1="0" x2="0" y2="1"><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="some"><rect x="{ax - 30}" y="{ay}" width="{aw + 60}" height="{ah}" fill="url(#m-g)"/></mask>
<radialGradient id="brilho" cx="{(ax + geo['sx'] * esc) / W:.3f}" cy="{(ay + geo['hz'] * esc * lh / (9 * esc)) / H:.3f}" r=".28"><stop offset="0" stop-color="{sol}" stop-opacity="{.16 if tema == 'dark' else .12}"/><stop offset="1" stop-color="{sol}" stop-opacity="0"/></radialGradient>
<radialGradient id="luz-logo" cx="{ocx / W:.3f}" cy="{ocy / H:.3f}" r=".26"><stop offset="0" stop-color="#3B82F6" stop-opacity=".22"/><stop offset="1" stop-color="#3B82F6" stop-opacity="0"/></radialGradient>
</defs>
<style>
.fade{{opacity:0;animation:entra .6s ease-out both}}
@keyframes entra{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
.cursor{{animation:entra .1s both,pisca 1.05s steps(1) 5.4s infinite}}
.sublinhado{{animation:pisca 1.05s steps(1) infinite}}
@keyframes pisca{{50%{{opacity:0}}}}
.vivo{{animation:vivo 2s ease-in-out infinite}}
@keyframes vivo{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.q{{animation:q 3.2s ease-in-out infinite}}
@keyframes q{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}
.fum{{opacity:0;animation:fum 2.1s ease-out infinite}}
@keyframes fum{{0%{{opacity:0;transform:translate(0,0)}}25%{{opacity:.9}}100%{{opacity:0;transform:translate(-22px,-30px)}}}}
.sol{{animation:sol 4s ease-in-out infinite}}
@keyframes sol{{0%,100%{{opacity:.8}}50%{{opacity:1}}}}
.cena,.logo{{transform-origin:{ocx:.0f}px {ocy:.0f}px}}
.cena{{animation:cena {ciclo}s ease-in-out infinite}}
@keyframes cena{{0%{{opacity:0;transform:scale(1.04)}}5%,44%{{opacity:1;transform:scale(1)}}50%,100%{{opacity:0;transform:scale(.9)}}}}
.logo{{opacity:0;animation:logo {ciclo}s ease-in-out infinite}}
@keyframes logo{{0%,47%{{opacity:0;transform:scale(.35)}}58%{{opacity:1;transform:scale(1)}}88%{{opacity:1;transform:scale(1.04)}}95%,100%{{opacity:0;transform:scale(1.25)}}}}
@media (prefers-reduced-motion:reduce){{.fade,.cursor,.q,.fum,.sol,.vivo,.cena,.sublinhado{{animation:none;opacity:1}}.logo,.fum{{animation:none;opacity:0}}}}
</style>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{t['bg']}"/>
<rect width="{W}" height="{H}" fill="url(#brilho)"/>
<g mask="url(#some)" font-family="'JetBrains Mono',Consolas,Menlo,monospace" font-size="{fs:.2f}" style="white-space:pre">
<g class="cena">
<g fill="{azul_campo}">{linhas_txt(L_campo, ax, ay, aw)}</g>
<g class="sol" fill="{sol}">{linhas_txt(L_sol, ax, ay, aw)}</g>
<g fill="{azul_trator}">{linhas_txt(L_trator, ax, ay, aw)}</g>
<g fill="{azul_trator}" font-size="{fs * 1.4:.2f}">{fum}</g>
</g>
<g class="logo" font-weight="700"><circle cx="{ocx}" cy="{ocy}" r="300" fill="url(#luz-logo)"/>{logo}</g>
</g>
{''.join(grade)}
<rect width="{W}" height="58" fill="{t['panel']}"/>
<rect y="57" width="{W}" height="1.3" fill="{t['borda']}"/>
<circle cx="34" cy="29.5" r="7.5" fill="#FF5F57"/><circle cx="60" cy="29.5" r="7.5" fill="#FEBC2E"/><circle cx="86" cy="29.5" r="7.5" fill="#28C840"/>
{''.join(barra)}
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="26" fill="none" stroke="url(#borda)" stroke-width="2"/>
{''.join(els)}
</svg>"""
    salvar(arq, svg)

# ---------------------------------------------------------------- cards de projeto (numerados)
def circuito(cor, W):
    """Trilhas de circuito nos cantos do topo do card (detalhe decorativo)."""
    trilhas = [
        [(0, 46), (40, 46), (62, 68), (62, 120)], [(0, 92), (22, 92), (38, 108), (38, 176)], [(0, 150), (14, 150)],
        [(W, 30), (W - 52, 30), (W - 74, 52), (W - 140, 52)], [(W, 70), (W - 30, 70), (W - 48, 88), (W - 48, 150)],
        [(W, 118), (W - 14, 118), (W - 14, 200)], [(W - 96, 0), (W - 96, 14), (W - 112, 30)],
    ]
    out = []
    for tr in trilhas:
        out.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in tr)}" fill="none" stroke="{cor}" stroke-width="1.6" stroke-linejoin="round"/>')
        x, y = tr[-1]; out.append(f'<circle cx="{x}" cy="{y}" r="3.6" fill="none" stroke="{cor}" stroke-width="1.6"/>')
    for x, y in [(110, 24), (128, 24), (W - 170, 120), (W - 170, 138), (W - 188, 138)]:
        out.append(f'<rect x="{x}" y="{y}" width="8" height="8" rx="1.5" fill="{cor}"/>')
    return ''.join(out)

def card_numerado(arq, tema, P, num):
    t = TEMAS[tema]; W, H = 600, ALTURA_CARD; pad = 36; topo = 250
    g = f'<defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="{t["a1"]}"/><stop offset="1" stop-color="{t["a2"]}"/></linearGradient>' \
        f'<linearGradient id="tp" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{t["panel2"]}"/><stop offset="1" stop-color="{t["panel"]}"/></linearGradient>' \
        f'<radialGradient id="lz" cx=".5" cy=".55" r=".5"><stop offset="0" stop-color="{t["a1"]}" stop-opacity=".16"/><stop offset="1" stop-color="{t["a1"]}" stop-opacity="0"/></radialGradient>' \
        f'<pattern id="pt" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{t["grade"]}"/></pattern>' \
        f'<clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22"/></clipPath></defs>'
    els = [f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
           f'<rect width="{W}" height="{topo}" fill="url(#tp)"/><rect width="{W}" height="{topo}" fill="url(#pt)"/>',
           f'<ellipse cx="{W/2}" cy="{topo*.55}" rx="220" ry="{topo*.45}" fill="url(#lz)"/>',
           f'<g opacity="{.9 if tema == "dark" else .8}">{circuito(t["borda"], W)}</g>',
           f'<rect y="{topo}" width="{W}" height="1.5" fill="{t["borda"]}"/></g>',
           f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="none" stroke="{t["borda"]}" stroke-width="1.5"/>']
    # selo numerado
    rot = f'{P["rotulo"]} / {num:02d}'; wr = largura(rot, 'mono', 14) + 30
    els.append(f'<rect x="26" y="26" width="{wr:.1f}" height="34" rx="17" fill="{t["bg"]}" fill-opacity=".6" stroke="{t["borda"]}" stroke-width="1.4"/>'
               f'<path fill="{t["mut"]}" d="{texto(rot, 26 + wr/2, 48, "mono", 14, alinhar="middle")}"/>')
    if P.get('selo'):
        ws = largura(P['selo'], 'monob', 12.5, 1) + 26
        els.append(f'<rect x="{W - 26 - ws:.1f}" y="26" width="{ws:.1f}" height="34" rx="17" fill="url(#g)" fill-opacity=".16" stroke="url(#g)" stroke-width="1.4"/>'
                   f'<path fill="{t["a1"]}" d="{texto(P["selo"], W - 26 - ws/2, 47.5, "monob", 12.5, 1, alinhar="middle")}"/>')
    # ícone grande no centro do topo
    it = 116
    els.append(icone(P['icone'], 'url(#g)', W/2 - it/2, topo/2 - it/2 + 10, it, t['panel']))
    # textos
    y = topo + 62
    els.append(f'<path fill="{t["txt"]}" d="{texto(P["titulo"], pad, y, "monob", 31)}"/>')
    y += 34
    els.append(f'<path fill="{t["a1"]}" d="{texto(P["categoria"], pad, y, "monob", 13, 1.3)}"/>')
    y += 42
    for ln in quebrar(P['desc'], 'mono', 16.5, W - 2*pad):
        els.append(f'<path fill="{t["mut"]}" d="{texto(ln, pad, y, "mono", 16.5)}"/>'); y += 26
    cx = pad
    for ch in P['chips']:
        w = largura(ch, 'mono', 13.5) + 28
        els.append(f'<rect x="{cx}" y="{H-130}" width="{w:.1f}" height="32" rx="16" fill="{t["panel2"]}" stroke="{t["borda"]}" stroke-width="1.2"/>'
                   f'<path fill="{t["txt"]}" d="{texto(ch, cx + w/2, H-109, "mono", 13.5, alinhar="middle")}"/>')
        cx += w + 10
    bt = P['botao'] + '  ->'; wb = largura(bt, 'monob', 15) + 44
    els.append(f'<rect x="{pad}" y="{H-78}" width="{wb:.1f}" height="44" rx="22" fill="url(#g)"/>'
               f'<path fill="{t["bg"]}" d="{texto(bt, pad + wb/2, H-50.5, "monob", 15, alinhar="middle")}"/>')
    salvar(arq, f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{P["titulo"]}"><title>{P["titulo"]}</title>{g}{"".join(els)}</svg>')

# ---------------------------------------------------------------- conteúdo
CAB = {
    'pt': dict(cmd1='cat gustavo.info', cmd2='echo $STATUS', status='em busca de estágio em TI',
               barra='gustavo@devnexus: ~', barra_dir=['~', 'dev', 'narandiba/sp', '06:00'],
               info=[('nome', 'Gustavo Santos'), ('curso', 'ADS · Unoeste (2026–2028)'), ('equipe', 'Scrum Master · DevNexus'),
                     ('linguagens', 'C, JavaScript, HTML, CSS'), ('back-end', 'Node.js, Express, API REST'),
                     ('dados', 'Power BI, Excel, TOTVS PIMS'), ('trabalho', 'Usina Cocal · setor de transporte')],
               aria='Gustavo Santos, estudante de Análise e Desenvolvimento de Sistemas na Unoeste, Scrum Master da DevNexus, em busca de estágio em TI'),
    'en': dict(cmd1='cat gustavo.info', cmd2='echo $STATUS', status='looking for an IT internship',
               barra='gustavo@devnexus: ~', barra_dir=['~', 'dev', 'narandiba/sp', '06:00'],
               info=[('name', 'Gustavo Santos'), ('course', 'Systems Analysis & Dev. · Unoeste'), ('team', 'Scrum Master · DevNexus'),
                     ('languages', 'C, JavaScript, HTML, CSS'), ('back-end', 'Node.js, Express, REST APIs'),
                     ('data', 'Power BI, Excel, TOTVS PIMS'), ('work', 'Usina Cocal · transport sector')],
               aria='Gustavo Santos, Systems Analysis and Development student at Unoeste, Scrum Master at DevNexus, looking for an IT internship'),
}
CAB3 = {
    'pt': dict(nome=('Gustavo', 'Santos'), sub=('Estudante de Análise e Desenvolvimento de Sistemas ·', 'Unoeste'),
               info=[('capelo', 'curso', 'ADS · Unoeste (2026–2028)'), ('pessoas', 'equipe', 'Scrum Master · DevNexus'),
                     ('codigo', 'linguagens', 'C, JavaScript, HTML, CSS'), ('camadas', 'back-end', 'Node.js, Express, API REST'),
                     ('Power BI', 'dados', 'Power BI, Excel, TOTVS PIMS'), ('maleta', 'trabalho', 'Usina Cocal · setor de transporte')],
               status='em busca de estágio em TI • Presidente Prudente e região',
               chips=[('C', 'Linguagem C', 'a1'), ('raio', 'Power BI', 'sol'), ('Scrum', 'Scrum Master', 'a1')],
               rodape='> UM COMMIT DE CADA VEZ', barra='gustavo@devnexus: ~', barra_dir=['dev', 'narandiba/sp', '06:00'],
               aria='Gustavo Santos, estudante de Análise e Desenvolvimento de Sistemas na Unoeste, Scrum Master da DevNexus, em busca de estágio em TI em Presidente Prudente e região'),
    'en': dict(nome=('Gustavo', 'Santos'), sub=('Systems Analysis and Development student ·', 'Unoeste'),
               info=[('capelo', 'course', 'ADS · Unoeste (2026–2028)'), ('pessoas', 'team', 'Scrum Master · DevNexus'),
                     ('codigo', 'languages', 'C, JavaScript, HTML, CSS'), ('camadas', 'back-end', 'Node.js, Express, REST APIs'),
                     ('Power BI', 'data', 'Power BI, Excel, TOTVS PIMS'), ('maleta', 'work', 'Usina Cocal · transport sector')],
               status='looking for an IT internship • Presidente Prudente, Brazil',
               chips=[('C', 'C language', 'a1'), ('raio', 'Power BI', 'sol'), ('Scrum', 'Scrum Master', 'a1')],
               rodape='> ONE COMMIT AT A TIME', barra='gustavo@devnexus: ~', barra_dir=['dev', 'narandiba/sp', '06:00'],
               aria='Gustavo Santos, Systems Analysis and Development student at Unoeste, Scrum Master at DevNexus, looking for an IT internship in Presidente Prudente, Brazil'),
}
PROJ = [
    ('pi1', {
        'pt': dict(rotulo='PROJETO', icone='C', selo='SOLO', titulo='Sistema Desktop · PI 1', categoria='PROJETO INTEGRADOR I · LINGUAGEM C',
                   desc='Escrito sozinho e sem IA, quando a turma só tinha visto vetores e laços — sem struct, sem funções. O sistema inteiro ficou no main, com vetores paralelos. 28 versões em 19 dias.',
                   chips=['C', 'Vetores', '28 versões'], botao='Ver repositório'),
        'en': dict(rotulo='PROJECT', icone='C', selo='SOLO', titulo='Desktop System · PI 1', categoria='CAPSTONE PROJECT I · C LANGUAGE',
                   desc='Written alone and without AI, when the class had only seen arrays and loops — no structs, no functions. The whole system lives in main, with parallel arrays. 28 versions in 19 days.',
                   chips=['C', 'Arrays', '28 versions'], botao='View repository')}),
    ('pi2', {
        'pt': dict(rotulo='PROJETO', icone='binario', selo='EQUIPE', titulo='Sistema Desktop · PI 2', categoria='PROJETO INTEGRADOR II · LINGUAGEM C',
                   desc='Mesmo sistema, agora em equipe e com persistência em arquivos binários: 9 entidades, cálculo de retenção no cancelamento e 7 relatórios com filtros. Nota 10 na avaliação final.',
                   chips=['C', 'Arquivos binários', '7 relatórios'], botao='Ver repositório'),
        'en': dict(rotulo='PROJECT', icone='binario', selo='TEAM', titulo='Desktop System · PI 2', categoria='CAPSTONE PROJECT II · C LANGUAGE',
                   desc='Same system, now as a team and with persistence in binary files: 9 entities, retention fee on cancellation and 7 filtered reports. Final grade 10/10.',
                   chips=['C', 'Binary files', '7 reports'], botao='View repository')}),
    ('website', {
        'pt': dict(rotulo='PROJETO', icone='web', selo='EQUIPE', titulo='Website · PI 2', categoria='PROJETO INTEGRADOR II · WEB',
                   desc='No ar com domínio próprio. Matrícula online com cálculo de plano e CEP via ViaCEP, dashboard de avaliações físicas e acessibilidade com VLibras.',
                   chips=['HTML', 'CSS', 'JavaScript', 'Bootstrap', 'Vercel'], botao='Ver repositório'),
        'en': dict(rotulo='PROJECT', icone='web', selo='TEAM', titulo='Website · PI 2', categoria='CAPSTONE PROJECT II · WEB',
                   desc='Live with its own domain. Online enrollment with plan pricing and address lookup via ViaCEP, fitness assessment dashboard and accessibility with VLibras.',
                   chips=['HTML', 'CSS', 'JavaScript', 'Bootstrap', 'Vercel'], botao='View repository')}),
    ('simulado', {
        'pt': dict(rotulo='PROJETO', icone='trator', selo='SOLO', titulo='Simulado de tratores', categoria='USINA COCAL · PROGRAMA CRESCER+',
                   desc='36 símbolos em ordem aleatória, correção automática e distância de Levenshtein para tolerar erro de digitação. Virou ideia Kaizen aprovada na Cocal.',
                   chips=['JavaScript', 'Levenshtein', 'Kaizen'], botao='Ver no LinkedIn'),
        'en': dict(rotulo='PROJECT', icone='trator', selo='SOLO', titulo='Tractor symbols test', categoria='USINA COCAL · CRESCER+ PROGRAM',
                   desc='36 symbols in random order, automatic grading and Levenshtein distance to tolerate typos. Became an approved Kaizen idea at Cocal.',
                   chips=['JavaScript', 'Levenshtein', 'Kaizen'], botao='View on LinkedIn')}),
]
LINHAS = {
    'linguagens': ['C', 'JavaScript', 'HTML5', 'CSS3', 'Bootstrap'],
    'backend': ['Node.js', 'Express', 'API REST'],
    'ferramentas': ['Git', 'GitHub', 'npm', 'Nodemon', 'Vercel', 'VS Code', 'Postman', 'Figma'],
    'dados': ['Power BI', 'Excel', 'TOTVS PIMS'],
    'metodos': ['Scrum', 'IEEE 830', 'Markdown'],
    'bots': ['BDFD'],
    'proximos': ['Python', 'Java'],
}
BOTOES = {'linkedin': ('LinkedIn', 'LinkedIn'), 'email': ('Gmail', 'E-mail'), 'site': ('web', 'projectalpha.com.br'), 'devnexus': ('GitHub', 'DevNexus')}
ICONES['Gmail'] = si('siGmail')

# mesma altura para todos os cards: cabe o texto mais longo
ALTURA_CARD = 250 + 138 + 26 * max(len(quebrar(P[lg]['desc'], 'mono', 16.5, 528)) for _, P in PROJ for lg in P) + 150
for tema in TEMAS:
    for lg in CAB:
        cabecalho_v3(f'header-{lg}-{tema}.svg', tema, CAB3[lg])
        for i, (k, P) in enumerate(PROJ, 1): card_numerado(f'projeto-{k}-{lg}-{tema}.svg', tema, P[lg], i)
    for k, nomes in LINHAS.items(): linha_icones(f'tec-{k}-{tema}.svg', nomes, tema)
    for k, (ic, rot) in BOTOES.items(): botao(f'btn-{k}-{tema}.svg', ic, rot, tema)
print('ok', len(os.listdir(OUT)))
