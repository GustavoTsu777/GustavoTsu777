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
