"""Cena do cabeçalho em ASCII: nascer do sol no canavial com trator puxando o transbordo."""
import math, random
from PIL import Image, ImageDraw, ImageFilter

COLS, ROWS = 128, 43         # grade de caracteres
CW, CH = 5, 9               # pixels por célula (só para desenhar a cena)
RAMPA = " .'`,:;-~=+*o#%@"   # do escuro para o claro

def cena():
    """Desenho claro sobre fundo escuro: sol nascendo, canavial em fileiras e o trator com o transbordo."""
    import numpy as np
    W, H = COLS * CW, ROWS * CH
    S = 3
    img = Image.new('L', (W * S, H * S), 0)
    d = ImageDraw.Draw(img)
    hz = int(H * S * .55)
    # sol: halo suave + disco + raios
    sx, sr = int(W * S * .80), int(H * S * .16)
    halo = Image.new('L', img.size, 0); dh = ImageDraw.Draw(halo)
    for r in range(int(sr * 2.4), sr, -2):
        dh.ellipse([sx - r, hz - r, sx + r, hz + r], fill=int(70 * (1 - (r - sr) / (sr * 1.4)) ** 2.2))
    img = Image.fromarray(np.maximum(np.asarray(img), np.asarray(halo))); d = ImageDraw.Draw(img)
    d.ellipse([sx - sr, hz - sr, sx + sr, hz + sr], fill=255)
    for i, y in enumerate(range(hz - sr // 3, hz, max(3, sr // 9))):   # faixas escuras no sol (estilo retrô)
        d.rectangle([sx - sr, y, sx + sr, y + 1 + i], fill=0)
    for a in range(-75, 76, 15):
        ang = math.radians(a - 90)
        d.line([(sx + math.cos(ang) * sr * 1.3, hz + math.sin(ang) * sr * 1.3),
                (sx + math.cos(ang) * sr * 1.95, hz + math.sin(ang) * sr * 1.95)], fill=170, width=S * 2)
    d.rectangle([0, hz, W * S, H * S], fill=0)
    # linha do horizonte e canavial distante (pontinhos)
    d.line([(0, hz), (W * S, hz)], fill=150, width=S)
    random.seed(5)
    for x in range(0, W * S, S * 3):
        h = random.randint(2, 7) * S
        d.line([(x, hz), (x + random.randint(-2, 2) * S, hz - h)], fill=90, width=S)
    # fileiras de cana em perspectiva: tufos de folhas que crescem para perto
    for fila in range(-14, 16):
        for k in range(1, 14):
            t = k / 13
            y = hz + (H * S - hz) * t ** 1.6
            x = sx + fila * (6 + 120 * t ** 1.6) * S
            if not (-20 * S < x < W * S + 20 * S): continue
            alt = (3 + 26 * t ** 1.6) * S
            cor = int(70 + 130 * t)
            for f in (-1, -.45, 0, .45, 1):        # folhas em arco
                x2, y2 = x + f * alt * .9, y - alt * (1 - abs(f) * .45)
                d.line([(x, y), ((x + x2) / 2 + f * alt * .15, y - alt * .7), (x2, y2)], fill=cor, width=max(S, int(S * t * 1.4)))
    # estrada de terra na frente
    ey = int(H * S * .80)
    d.rectangle([0, ey, W * S, H * S], fill=0)
    d.line([(0, ey), (W * S, ey)], fill=120, width=S)
    for x in range(0, W * S, 14 * S):
        d.line([(x, ey + 22 * S), (x + 7 * S, ey + 22 * S)], fill=90, width=S)
    # trator + transbordo: contorno claro, preenchimento médio
    tx, base = int(W * S * .36), ey + 16 * S
    k = S * 1.6 * W / 600
    P = lambda x, y: (tx + x * k, base - y * k)
    def poly(pts, f=95, o=235): d.polygon([P(*p) for p in pts], fill=f, outline=o, width=S)
    def roda(cx, cy, r):
        d.ellipse([*P(cx - r, cy + r), *P(cx + r, cy - r)], fill=225)               # pneu claro
        d.ellipse([*P(cx - r * .68, cy + r * .68), *P(cx + r * .68, cy - r * .68)], fill=0)
        d.ellipse([*P(cx - r * .3, cy + r * .3), *P(cx + r * .3, cy - r * .3)], fill=170)   # cubo
    # transbordo carregado de cana
    poly([(-108, 56), (-14, 56), (-20, 22), (-102, 22)], 80)
    for i in range(16):                            # cana empilhada
        x = -104 + i * 6
        d.line([P(x, 56), P(x + 5, 64 + (i % 3) * 2)], fill=200, width=S)
    poly([(-100, 14), (-18, 14), (-18, 22), (-100, 22)], 60)
    poly([(-18, 16), (6, 16), (6, 19), (-18, 19)], 60)
    roda(-78, 13, 13); roda(-46, 13, 13)
    # trator
    poly([(8, 20), (76, 20), (78, 40), (8, 44)], 110)       # capô e chassi
    for i in range(4): d.line([P(66, 26 + i * 4), P(76, 26 + i * 4)], fill=230, width=S)   # grade
    poly([(14, 44), (46, 44), (44, 80), (16, 80)], 30)       # cabine (vidro escuro)
    poly([(10, 80), (50, 80), (50, 86), (10, 86)], 200)      # teto
    d.line([P(30, 44), P(30, 80)], fill=200, width=S)        # coluna
    poly([(62, 40), (65, 40), (65, 64), (62, 64)], 200)      # escapamento
    roda(26, 26, 26); roda(66, 13, 13)
    img = img.filter(ImageFilter.GaussianBlur(S * .5)).resize((W, H), Image.LANCZOS)
    return img, dict(tx=tx / S, base=base / S, k=k / S, cano=(63.5, 64), sx=sx / S, hz=hz / S, sr=sr / S)

def ascii_linhas(img):
    """Cada célula vira um caractere: áreas cheias usam a rampa de brilho;
    traços finos usam a direção do traço (momentos da célula) para escolher - / | \\ _."""
    import numpy as np
    a = np.asarray(img, dtype=float)[:ROWS * CH, :COLS * CW] / 255
    ys, xs = np.mgrid[0:CH, 0:CW]; ys = ys / CH - .5; xs = xs / CW - .5
    linhas = []
    for r in range(ROWS):
        s = ''
        for c in range(COLS):
            cel = a[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW]
            m, mx = cel.mean(), cel.max()
            if mx < .2: s += ' '; continue
            cob = (cel > .45).mean()          # quanto da célula está acesa
            if cob > .55 or mx < .45:          # área cheia ou só brilho difuso: rampa
                v = m ** .8
                s += RAMPA[max(1, min(len(RAMPA) - 1, int(v * len(RAMPA))))]; continue
            w = (cel > .45).astype(float); tot = w.sum()
            cy, cx = (w * ys).sum() / tot, (w * xs).sum() / tot
            sxx = (w * (xs - cx) ** 2).sum() / tot * (CW / CH) ** 2
            syy = (w * (ys - cy) ** 2).sum() / tot
            sxy = (w * (xs - cx) * (ys - cy)).sum() / tot * (CW / CH)
            ang = math.degrees(.5 * math.atan2(2 * sxy, sxx - syy))   # 0 = horizontal
            alongado = abs(sxx - syy) + abs(sxy) > .004
            if not alongado: s += 'o' if cob > .25 else '.'
            elif -22 <= ang <= 22: s += '_' if cy > .2 else '-' if cy > -.25 else '`'
            elif 22 < ang < 68: s += '\\'
            elif -68 < ang < -22: s += '/'
            else: s += '|'
        linhas.append(s)
    return linhas

def estrelas(linhas, n=26, seed=11):
    random.seed(seed); out = []
    for _ in range(n * 4):
        r, c = random.randint(0, int(ROWS * .4)), random.randint(0, COLS - 1)
        if linhas[r][c] in " .'" and len(out) < n: out.append((r, c, random.choice('.+*·')))
    return out

if __name__ == '__main__':
    img, _ = cena(); img.save('/tmp/claude-0/s/185625445648/scratchpad/readme/cena.png')
    for l in ascii_linhas(img): print(l)


# ======================================================================== versão 3 (card do perfil)
# Cena em camadas separadas (campo, trator, sol), para cada uma ter sua cor no SVG.
def _novo(W, H, S):
    img = Image.new('L', (W * S, H * S), 0); return img, ImageDraw.Draw(img)

def cena_trator(cols, rows, cw=5, ch=9):
    """Devolve {camada: imagem} do trator em traço claro, campo em perspectiva tracejado e sol listrado."""
    import numpy as np
    W, H, S = cols * cw, rows * ch, 3
    hz = int(H * S * .50)                                    # horizonte
    sx, sr = int(W * S * .80), int(H * S * .11)              # sol
    # ---- campo: linhas tracejadas saindo do ponto de fuga + horizonte pontilhado
    campo, d = _novo(W, H, S)
    for i in range(-60, 61):
        x_long = sx + i * 34 * S
        for k in range(40):                                  # traços que crescem com a distância
            t0, t1 = k / 40, (k + .55) / 40
            p = lambda t: (sx + (x_long - sx) * t ** 1.5, hz + (H * S - hz) * t ** 1.5)
            d.line([p(t0), p(t1)], fill=int(70 + 160 * t1), width=max(S, int(S * 1.6 * t1)))
    for x in range(0, W * S, 4 * S):                         # pontos do horizonte
        d.ellipse([x, hz - S, x + 2 * S, hz + S], fill=120)
    random.seed(8)                                           # nuvens de pontos no céu
    for _ in range(7):
        cx, cy, rx = random.randint(0, W * S), random.randint(int(hz * .15), int(hz * .8)), random.randint(18, 40) * S
        for j in range(5):
            yy = cy + j * 3 * S - 6 * S; w = rx * (1 - abs(j - 2) / 3)
            for xx in range(int(cx - w), int(cx + w), 4 * S): d.ellipse([xx, yy, xx + S * 1.6, yy + S * 1.6], fill=110)
    # ---- sol: disco listrado + raios
    sol, d = _novo(W, H, S)
    for i, y in enumerate(range(hz - sr, hz, max(4 * S, sr // 6))):
        meia = math.sqrt(max(0, sr ** 2 - (hz - y) ** 2))
        d.rectangle([sx - meia, y, sx + meia, y + max(2 * S, sr // 10)], fill=255)
    for a in range(-80, 81, 10):
        ang = math.radians(a - 90); r1, r2 = sr * 1.25, sr * (1.75 + .35 * (a % 20 == 0))
        d.line([(sx + math.cos(ang) * r1, hz + math.sin(ang) * r1), (sx + math.cos(ang) * r2, hz + math.sin(ang) * r2)], fill=230, width=S * 2)
    for x in range(int(sx - sr * 2.4), int(sx + sr * 2.4), 4 * S):   # horizonte dourado perto do sol
        d.ellipse([x, hz - S, x + 2 * S, hz + S], fill=220)
    # ---- trator (contorno claro, vista lateral, virado para o sol)
    trat, d = _novo(W, H, S)
    base = int(H * S * .84); tx = int(W * S * .12); k = S * W / 600 * 2.3
    P = lambda x, y: (tx + x * k, base - y * k)
    L = lambda pts, w=2.2: d.line([P(*p) for p in pts], fill=255, width=int(S * w), joint='curve')
    def anel(cx, cy, r, w=2.2): d.ellipse([*P(cx - r, cy + r), *P(cx + r, cy - r)], outline=255, width=int(S * w))
    def roda(cx, cy, r):
        anel(cx, cy, r, 2.6); anel(cx, cy, r * .78, 1.4); anel(cx, cy, r * .42, 2); anel(cx, cy, r * .14, 2)
        for a in range(0, 360, 20):                          # garras
            ang = math.radians(a)
            d.line([P(cx + math.cos(ang) * r * .8, cy + math.sin(ang) * r * .8), P(cx + math.cos(ang) * r * 1.06, cy + math.sin(ang) * r * 1.06)], fill=255, width=int(S * 1.6))
    L([(16, 26), (16, 50), (102, 50), (110, 44), (112, 26), (16, 26)])        # chassi/capô
    for i in range(5): L([(98, 30 + i * 4), (110, 30 + i * 4)], 1.2)         # grade
    L([(60, 50), (60, 54), (104, 54), (104, 50)], 1.6)                       # tampa do capô
    L([(20, 50), (24, 104), (64, 104), (66, 50)])                            # cabine
    L([(14, 104), (72, 104), (72, 110), (14, 110), (14, 104)])               # teto
    L([(28, 56), (31, 98), (42, 98), (42, 56), (28, 56)], 1.4)               # vidros
    L([(48, 56), (48, 98), (60, 98), (61, 56), (48, 56)], 1.4)
    L([(84, 54), (84, 84)], 2.6); L([(82, 84), (87, 84)], 2)                 # escapamento
    L([(26, 66), (34, 66)], 1.2)                                             # maçaneta
    roda(30, 32, 32); roda(98, 17, 17)
    L([(-2, 66), (6, 66), (6, 50)], 1.8)                                     # paralama traseiro
    nuvem = (geo := dict(tx=tx / S, base=base / S, k=k / S, cano=(84.5, 86), sx=sx / S, hz=hz / S, sr=sr / S))
    camadas = {}
    for nome, im in (('campo', campo), ('sol', sol), ('trator', trat)):
        camadas[nome] = im.filter(ImageFilter.GaussianBlur(S * .45)).resize((W, H), Image.LANCZOS)
    # o trator tapa o campo atrás dele (silhueta)
    sil, d = _novo(W, H, S)
    d.polygon([P(-2, 0), P(16, 66), P(20, 104), P(72, 110), P(112, 50), P(116, 0)], fill=255)
    for (cx, cy, r) in ((30, 32, 34), (98, 17, 18)): d.ellipse([*P(cx - r, cy + r), *P(cx + r, cy - r)], fill=255)
    camadas['silhueta'] = sil.resize((W, H), Image.LANCZOS)
    return camadas, geo

def ascii_camada(img, cols, rows, cw=5, ch=9, limiar=.2):
    """Mesmo método da v2 (rampa + direção do traço), com grade configurável."""
    global COLS, ROWS, CW, CH
    salvo = (COLS, ROWS, CW, CH); COLS, ROWS, CW, CH = cols, rows, cw, ch
    try: return ascii_linhas(img)
    finally: COLS, ROWS, CW, CH = salvo

def logo_ascii(caminho, cols, rows_max):
    """Logo da DevNexus em ASCII: áreas cheias viram 0 e 1 (binário), separadas por cor."""
    import numpy as np
    im = Image.open(caminho).convert('RGBA')
    asp = im.width / im.height
    rows = min(rows_max, int(round(cols / asp * .6 / .55 * 5 / 9 * 1.8)))   # célula ~ 0,55 de largura/altura
    rows = max(8, int(cols / asp * (5 / 9)))
    a = np.asarray(im.resize((cols * 4, rows * 4), Image.LANCZOS), dtype=float)
    random.seed(4); camadas = {'branco': [], 'azul': [], 'marinho': []}
    for r in range(rows):
        linha = {k: '' for k in camadas}
        for c in range(cols):
            cel = a[r * 4:(r + 1) * 4, c * 4:(c + 1) * 4]; al = cel[..., 3].mean() / 255
            ch = ' '
            if al > .55: ch = random.choice('01')
            elif al > .2: ch = '.'
            cor = None
            if ch != ' ':
                px = cel[cel[..., 3] > 100][:, :3]
                if len(px):
                    rr, gg, bb = px.mean(axis=0)
                    cor = 'branco' if min(rr, gg, bb) > 170 else 'marinho' if bb < 150 else 'azul'
                else: cor = 'azul'
            for k in camadas: linha[k] += ch if k == cor else ' '
        for k in camadas: camadas[k].append(linha[k])
    return camadas, rows
