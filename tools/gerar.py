"""Gera as imagens SVG do README do perfil (cabeçalho animado, ícones, botões e cards)."""
import json, os, subprocess, base64, sys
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
for(const k of ["siC","siJavascript","siHtml5","siCss","siBootstrap","siGit","siGithub","siVercel","siPostman","siFigma","siDiscord","siPython","siOpenjdk","siGmail","siMarkdown"]) o[k]=s[k].path;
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

# ---------------------------------------------------------------- conteúdo
CAB = {
    'pt': dict(nome='Gustavo Santos', sub='Estudante de Análise e Desenvolvimento de Sistemas · Unoeste',
               status='Em busca de estágio em TI · Presidente Prudente e região',
               chips=['C', 'Front-end', 'Power BI', 'Scrum Master'], barra='gustavotsu777@github: ~',
               grade='um commit de cada vez', aria='Gustavo Santos, estudante de Análise e Desenvolvimento de Sistemas na Unoeste, em busca de estágio em TI'),
    'en': dict(nome='Gustavo Santos', sub='Systems Analysis and Development student · Unoeste',
               status='Looking for an IT internship · Presidente Prudente, Brazil',
               chips=['C', 'Front-end', 'Power BI', 'Scrum Master'], barra='gustavotsu777@github: ~',
               grade='one commit at a time', aria='Gustavo Santos, Systems Analysis and Development student at Unoeste, looking for an IT internship'),
}
PROJ = {
    'desktop': {
        'pt': dict(icone='terminal', sobre='PROJECT ALPHA · DEVNEXUS', onde='Projeto Integrador · Unoeste', titulo='Sistema Desktop',
                   desc='Gestão interna da academia em linguagem C, com os dados gravados em arquivos binários.', chips=['C', 'Arquivos binários', '7 relatórios']),
        'en': dict(icone='terminal', sobre='PROJECT ALPHA · DEVNEXUS', onde='Capstone project · Unoeste', titulo='Desktop System',
                   desc='Internal management system for the gym, written in C with data stored in binary files.', chips=['C', 'Binary files', '7 reports']),
    },
    'website': {
        'pt': dict(icone='web', sobre='PROJECT ALPHA · DEVNEXUS', onde='projectalpha.com.br', titulo='Website',
                   desc='Site da academia com matrícula online, dashboard de avaliações físicas e acessibilidade.', chips=['HTML', 'CSS', 'JavaScript', 'Bootstrap', 'Vercel']),
        'en': dict(icone='web', sobre='PROJECT ALPHA · DEVNEXUS', onde='projectalpha.com.br', titulo='Website',
                   desc='Gym website with online enrollment, a fitness assessment dashboard and accessibility.', chips=['HTML', 'CSS', 'JavaScript', 'Bootstrap', 'Vercel']),
    },
    'simulado': {
        'pt': dict(icone='trator', sobre='USINA COCAL · KAIZEN', onde='Programa Crescer+ (PMOA)', titulo='Simulado de simbologia de tratores',
                   desc='Simulado web para a turma estudar os 36 símbolos dos painéis, com correção automática.', chips=['JavaScript', 'Levenshtein', 'Kaizen']),
        'en': dict(icone='trator', sobre='USINA COCAL · KAIZEN', onde='Crescer+ program (PMOA)', titulo='Tractor symbols practice test',
                   desc='Web practice test for the class to study the 36 dashboard symbols, with automatic grading.', chips=['JavaScript', 'Levenshtein', 'Kaizen']),
    },
}
LINHAS = {
    'linguagens': ['C', 'JavaScript', 'HTML5', 'CSS3', 'Bootstrap'],
    'ferramentas': ['Git', 'GitHub', 'Vercel', 'VS Code', 'Postman', 'Figma'],
    'dados': ['Power BI', 'Excel', 'TOTVS PIMS'],
    'metodos': ['Scrum', 'IEEE 830', 'Markdown'],
    'bots': ['BDFD'],
    'proximos': ['Python', 'Java'],
}
BOTOES = {'linkedin': ('LinkedIn', 'LinkedIn'), 'email': ('Gmail', 'E-mail'), 'site': ('web', 'projectalpha.com.br'), 'devnexus': ('GitHub', 'DevNexus')}
ICONES['Gmail'] = si('siGmail')

for tema in TEMAS:
    for lg in CAB:
        cabecalho(f'header-{lg}-{tema}.svg', tema, CAB[lg])
        for k, P in PROJ.items(): card(f'projeto-{k}-{lg}-{tema}.svg', tema, P[lg])
    for k, nomes in LINHAS.items(): linha_icones(f'tec-{k}-{tema}.svg', nomes, tema)
    for k, (ic, rot) in BOTOES.items(): botao(f'btn-{k}-{tema}.svg', ic, rot, tema)
print('ok', len(os.listdir(OUT)))
