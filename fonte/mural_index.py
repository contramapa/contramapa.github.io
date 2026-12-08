# ───────── Início: mural ─────────
import random
random.seed(7)

def ellipse(cx, cy, w, h, title, sub, href, c):
    return (f'<a class="oval {c}" href="{href}" style="left:{cx-w//2}px;top:{cy-h//2}px;width:{w}px;height:{h}px;--c:var(--{c})">'
            f'<span><b>{title}</b><small>{sub}</small></span></a>')

def torn(seed, step=3.5, depth=1.6):
    """Contorno rasgado em % para clip-path: bordas irregulares de papel cortado à mão."""
    r = random.Random(seed); P = []
    t = 0.0
    while t < 100: P.append((t, r.uniform(0, depth))); t += r.uniform(step*.6, step*1.4)
    t = 0.0
    while t < 100: P.append((100 - r.uniform(0, depth), t)); t += r.uniform(step*.6, step*1.4)
    t = 100.0
    while t > 0: P.append((t, 100 - r.uniform(0, depth))); t -= r.uniform(step*.6, step*1.4)
    t = 100.0
    while t > 0: P.append((r.uniform(0, depth), t)); t -= r.uniform(step*.6, step*1.4)
    return 'polygon(' + ','.join(f'{x:.1f}% {y:.1f}%' for x, y in P) + ')'

BACKS = ['#c9a77c', '#e9e2d0', 'var(--amarelo)', '#b8c4cc', 'var(--laranja)', '#d9cfc0']
_cut = [0]
def ph(img, x, y, w, cap, href, pos=None, sq=None, rot=None):
    if sq:
        return (f'<a class="ph sq" href="{href}" style="left:{x}px;top:{y}px;width:{w}px;height:{sq}px" aria-label="{cap}">'
                f'<img src="img/{img}-p.webp" alt="" loading="lazy" style="--o:{pos}"></a>')
    _cut[0] += 1; k = _cut[0]
    rot = rot if rot is not None else random.choice([-3, -2, -1.5, 1.5, 2, 3])
    back = BACKS[k % len(BACKS)]
    return (f'<a class="ph cut" href="{href}" style="left:{x}px;top:{y}px;width:{w}px;--rot:{rot}deg">'
            f'<span class="back" style="background:{back};clip-path:{torn(k*7+1, 5, 2.4)}"></span>'
            f'<span class="face" style="clip-path:{torn(k*7, 3.2, 1.4)}"><img src="img/{img}-p.webp" alt="" loading="lazy"><span>{cap}</span></span></a>')

def word(txt, x, y, rot, cls):
    """Palavra recortada de revista."""
    return f'<span class="mag {cls}" style="left:{x}px;top:{y}px;--rot:{rot}deg;clip-path:{torn(len(txt)*13+x, 6, 3)}">{txt}</span>'

def catmull(pts):
    d = f'M{pts[0][0]},{pts[0][1]}'
    for i in range(len(pts)-1):
        p0 = pts[i-1] if i else pts[i]; p1 = pts[i]; p2 = pts[i+1]; p3 = pts[i+2] if i+2 < len(pts) else p2
        c1 = (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6); c2 = (p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d += f' C{c1[0]:.0f},{c1[1]:.0f} {c2[0]:.0f},{c2[1]:.0f} {p2[0]},{p2[1]}'
    return d

def wander(pts, jit=26, steps=3):
    out = []
    for a, b in zip(pts, pts[1:]):
        out.append(a)
        for k in range(1, steps):
            t = k/steps
            out.append((round(a[0]+(b[0]-a[0])*t+random.uniform(-jit, jit)), round(a[1]+(b[1]-a[1])*t+random.uniform(-jit, jit))))
    out.append(pts[-1]); return out


def yarn(pts, loop_end=False, loop_start=False, sag=0.10, jit=10, c='vermelho'):
    """Fio de lã: curva solta passando pelos pontos, com laçada opcional nas pontas."""
    full = []
    for a, b in zip(pts, pts[1:]):
        d = ((b[0]-a[0])**2 + (b[1]-a[1])**2) ** .5
        full.append(a)
        for t in (.33, .66):
            s_ = sag * d * (1 - abs(.5 - t) * 1.2)
            full.append((round(a[0]+(b[0]-a[0])*t+random.uniform(-jit, jit)), round(a[1]+(b[1]-a[1])*t+s_+random.uniform(-jit, jit))))
    full.append(pts[-1])
    def curl(p, q):
        dx, dy = p[0]-q[0], p[1]-q[1]; L = max(1, (dx*dx+dy*dy) ** .5); ux, uy = dx/L, dy/L; nx, ny = -uy, ux; r = 11
        return [(round(p[0]-ux*18), round(p[1]-uy*18)), (round(p[0]+nx*r), round(p[1]+ny*r)), (round(p[0]+ux*r), round(p[1]+uy*r)),
                (round(p[0]-nx*r), round(p[1]-ny*r)), (round(p[0]-ux*4), round(p[1]-uy*4)), (round(p[0]+ux*6), round(p[1]+uy*6))]
    if loop_end: full = full[:-1] + curl(full[-1], full[-2])
    if loop_start: full = curl(full[0], full[1])[::-1] + full[1:]
    d = catmull(full)
    return f'<g class="yarn" style="--y:var(--{c})"><path class="y0 draw" d="{d}"/><path class="y1" d="{d}"/></g>'

N = []   # nós HTML
W = []   # linhas SVG

# título
N.append('''<div class="n" style="left:80px;top:80px;width:560px">
  <p class="lab" style="color:var(--azul)">Mapas e pensamentos territoriais</p>
  <h1 class="big">Territoriar</h1>
  <p class="hand" style="font-size:27px;line-height:1.25">Território é verbo. Um mural dos mapas que faço e do que eles me fazem pensar: periferização, relações raciais, racismo ambiental e as formas como a cidade se divide.</p>
  <p class="t mute">Arraste para percorrer. Use + e − para aproximar. Passe o cursor nos mapas para ver a cor.</p>
</div>''')

# colagem em grade (7 x 4 células de 96 px)
cells = []
spots = {(0,0):('raca-distritos','15% 40%'),(2,0):('acesso-negras','70% 40%'),(3,0):('empregos-60min','30% 30%'),(5,0):'azul',
         (1,1):('acesso-brancas','50% 50%'),(2,1):('raca-distritos','85% 60%'),(4,1):('empregos-60min','80% 55%'),(6,1):('acesso-negras','20% 70%'),
         (0,2):'vermelho',(1,2):('empregos-60min','55% 85%'),(3,2):('acesso-brancas','80% 40%'),(4,2):('raca-distritos','40% 75%'),(5,2):('acesso-negras','50% 30%'),
         (2,3):('acesso-negras','45% 85%'),(3,3):'amarelo',(4,3):('acesso-brancas','20% 25%'),(6,3):('empregos-60min','65% 40%')}
for r in range(4):
    for c in range(7):
        v = spots.get((c, r))
        if v is None: cells.append('<span></span>')
        elif isinstance(v, str): cells.append(f'<span><i style="--c:var(--{v})"></i></span>')
        else: cells.append(f'<a href="mapas.html" aria-label="Recorte do mapa, célula {chr(65+c)}{r+1}"><img src="img/{v[0]}-p.webp" alt="" loading="lazy" style="--o:{v[1]}"></a>')
N.append(f'<div class="cl" style="left:720px;top:80px;grid-template-columns:repeat(7,96px);grid-template-rows:repeat(4,96px)">{"".join(cells)}</div>')
N.append('<div class="n t mute lab" style="left:720px;top:476px;width:500px">Colagem: recortes dos 4 mapas da Série 1 sobre a grade</div>')

# Séries
N.append(ellipse(1640, 170, 270, 120, 'Séries', '2021 a 2022 · 1 série', 'series.html', 'vermelho'))
N.append(ph('raca-distritos', 1440, 300, 430, 'Mapa 2 · População branca e negra por distrito', 'serie-circuito-inferior.html'))
N.append('''<div class="n" style="left:1940px;top:130px;width:330px">
  <p class="lab"><span class="dot" style="--c:var(--vermelho)"></span>Série 1 · Zona Leste</p>
  <h2 style="font-size:28px;margin-bottom:10px">O circuito inferior da economia urbana da Zona Leste</h2>
  <p class="t">Quatro mapas sobre periferização, economia urbana e relações raciais em São Paulo, a partir de Milton Santos.</p>
  <p class="t"><a href="serie-circuito-inferior.html">Abrir a série</a></p>
</div>''')
W.append(yarn([(1505,170),(1393,170)], loop_end=True, c='vermelho'))
W.append(yarn([(1640,230),(1640,300)], loop_end=True, c='vermelho'))
W.append(yarn([(1775,170),(1940,170)], loop_end=True, c='vermelho'))

# Mapas
N.append(ellipse(560, 700, 230, 110, 'Mapas', '4 mapas · São Paulo', 'mapas.html', 'azul'))
N.append(ph('empregos-60min', 140, 860, 300, 'Empregos em 60 min · Ipea 2019', 'serie-circuito-inferior.html#empregos-60min'))
N.append(ph('acesso-negras', 520, 930, 270, 'Quem chega: pessoas negras', 'serie-circuito-inferior.html#acesso-negras'))
N.append(ph('acesso-brancas', 860, 820, 270, 'Quem chega: pessoas brancas', 'serie-circuito-inferior.html#acesso-negras'))
W.append(yarn([(480,740),(300,860)], loop_end=True, c='azul'))
W.append(yarn([(560,755),(640,930)], loop_end=True, c='azul'))
W.append(yarn([(670,720),(900,820)], loop_end=True, c='azul'))
W.append(yarn([(900,470),(760,560),(600,650)], loop_start=True, c='amarelo'))
N.append('<div class="n t" style="left:180px;top:560px;width:250px"><p class="lab"><span class="dot" style="--c:var(--azul)"></span>Arquivo</p><p>Todos os mapas com fonte, ano e tema. Filtre por relações raciais ou mobilidade.</p></div>')

# Oficinas: percurso numerado
N.append(ellipse(1260, 740, 300, 120, 'Oficinas', 'e disciplinas · 2022 a 2026', 'oficinas.html', 'laranja'))
ofs = OFICINAS[::-1]  # mais antiga primeiro
pts = [(1420, 860), (1580, 990), (1740, 870), (1900, 1000), (2060, 880), (2220, 1010)]
route = wander([(1300, 800)] + pts + [(2330, 1100), (2300, 1250)], jit=22, steps=3)
W.append(f'<g class="yarn" style="--y:var(--laranja)"><path class="y0 draw" d="{catmull(route)}"/><path class="y1" d="{catmull(route)}"/></g>')
for i, ((px, py), o) in enumerate(zip(pts, ofs), 1):
    N.append(f'<span class="pin" style="left:{px}px;top:{py}px">{i}</span>')
    ty = py + 26 if i % 2 else py - 150
    N.append(f'<a class="n t" href="oficinas.html" style="left:{px-70}px;top:{ty}px;width:150px;text-decoration:none"><b class="lab">{o[0]} · {o[2]}</b><br>{o[3]}</a>')
N.append(ph('empregos-60min', 1560, 1110, 150, 'Recorte', 'oficinas.html', pos='40% 40%', sq=110))
N.append(ph('raca-distritos', 2150, 720, 130, 'Recorte', 'oficinas.html', pos='80% 50%', sq=96))

# Reflexões
N.append(ellipse(1780, 1360, 260, 110, 'Reflexões', 'ensaios às quintas', 'reflexoes.html', 'roxo'))
N.append('<div class="note-it" style="left:2010px;top:1300px;width:210px"><b>Primeiro ensaio</b>Sai no Instagram numa quinta, 19h20, e fica guardado aqui.</div>')
W.append(yarn([(1910,1360),(2010,1350)], loop_end=True, c='roxo'))
W.append(yarn([(1560,1225),(1650,1305)], loop_end=True, c='roxo'))

# Sobre
N.append(ellipse(330, 1330, 220, 110, 'Sobre', 'quem faz', 'sobre.html', 'verde'))
N.append(f'''<div class="n" style="left:500px;top:1250px;width:440px">
  <p class="lab"><span class="dot" style="--c:var(--verde)"></span>Luiz Felipe dos Anjos</p>
  <p class="t">Planejador territorial, mestrando em Urbanismo no PPGAU/UFBA, pesquisador associado do Cebrap e cientista de dados do CEDRA. Baseado em Salvador.</p>
  <p class="t"><a href="sobre.html">Conhecer</a> · <a href="{IG}">@territoriar</a></p>
</div>''')
W.append(yarn([(440,1330),(500,1300)], loop_end=True, c='verde'))
W.append(yarn([(290,1110),(330,1275)], loop_start=True, c='verde'))


# manuscritos: recortes da letra do Luiz em papel com fita
def ms(img, x, y, w, rot, alt):
    return (f'<figure class="ms" style="left:{x}px;top:{y}px;width:{w}px;--rot:{rot}deg">'
            f'<img src="img/manuscrito/{img}.png" alt="{alt}" loading="lazy"></figure>')
N.append(ms('o-que-e-tudo', 110, 420, 250, -3, 'Anotação manuscrita: o que é tudo?'))
N.append(ms('dado-aproximacao', 1880, 520, 470, 1.5, 'Anotação manuscrita: o dado geográfico e espacial é uma aproximação da realidade, pois não é tão simples captar toda a complexidade.'))
N.append(ms('fotos-territorializam', 990, 1100, 470, -1.2, 'Anotação manuscrita: como as fotos se conectam e se territorializam?'))
N.append(ms('componentes', 1060, 1200, 330, 2, 'Anotação manuscrita: componentes de um dado espacial. X, onde? A, o quê? T, quando?'))
W.append(yarn([(330,470),(470,660)], loop_start=True, c='amarelo'))
W.append(yarn([(2100,530),(2080,445),(1800,395)], loop_start=True, c='vermelho'))
W.append(yarn([(1000,1110),(980,1060)], loop_start=True, c='azul'))
W.append(yarn([(1390,1300),(1520,1340),(1650,1350)], loop_start=True, c='roxo'))

N.append(word('PERIFERIA', 1150, 520, -4, 'm1'))
N.append(word('zona leste', 1215, 585, 3, 'm2'))
N.append(word('TERRITÓRIO', 640, 1150, 2, 'm3'))
N.append(word('quem chega?', 1120, 1010, -2, 'm4'))
N.append(word('cuidado', 2050, 1440, 4, 'm5'))

# rótulos da grade (colunas A a L, linhas 1 a 8)
G = ''.join(f'<span class="gl" style="left:{c*200+6}px;top:4px">{chr(65+c)}</span>' for c in range(12))
G += ''.join(f'<span class="gl" style="left:6px;top:{r*200+6}px">{r+1}</span>' for r in range(1, 8))

index = f'''<section class="stagewrap" aria-label="Mural do Territoriar">
  <div class="stage" id="stage" tabindex="0" aria-describedby="hint">
    <div class="board">
      {G}
      <svg class="wires" viewBox="0 0 2400 1560" aria-hidden="true"><defs><filter id="fibra" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="2" seed="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.2" xChannelSelector="R" yChannelSelector="G" result="d"/><feDropShadow dx="0" dy="2.5" stdDeviation="1.6" flood-color="#000" flood-opacity=".32"/></filter></defs>{''.join(W)}</svg>
      {''.join(N)}
    </div>
    <div class="xh" aria-hidden="true"><i class="h"></i><i class="v"></i></div>
    <p class="hint" id="hint">Arraste para percorrer o mural</p>
    <p class="coord" id="coord" aria-hidden="true">Célula A1</p>
    <div class="hud"><button type="button" id="z-out" aria-label="Afastar">−</button><button type="button" id="z-in" aria-label="Aproximar">+</button><button type="button" id="z-fit">Ver tudo</button></div>
  </div>
</section>
<section class="band"><div class="wrap">
  <p class="lab mute" style="margin-bottom:12px">Índice do mural</p>
  <div class="links index"><a href="series.html">Séries</a><a href="serie-circuito-inferior.html">Série 1 · Circuito inferior</a><a href="mapas.html">Mapas</a><a href="oficinas.html">Oficinas e disciplinas</a><a href="reflexoes.html">Reflexões</a><a href="sobre.html">Sobre</a><a href="{IG}">Instagram</a></div>
</div></section>'''
page('index.html', 'Territoriar', 'Página inicial em forma de mural: uma grande folha branca quadriculada que se arrasta e aproxima, com recortes de mapas em preto e branco, elipses que nomeiam as seções, linhas finas e um percurso numerado de oficinas. Lembra um painel de referências, um mapa mental ou uma prancha de atlas colada na parede.', 'azul', index)
