#!/usr/bin/env python3
"""Gera as imagens de compartilhamento (Open Graph, 1200x630) do site contramapa. 🖼️

Uso: python3 fonte/og.py  (precisa de Playwright com Chromium e de Pillow)
Saída: img/og/*.jpg, abaixo de 300 KB para o WhatsApp mostrar a prévia grande.
Fontes: Lora e Work Sans (Google Fonts, baixadas para fonte/.cache-fontes, fora do git).
Graphie (Adobe Fonts) não roda fora do navegador do site, então os rótulos usam Work Sans.
"""
import base64, io, os, pathlib, urllib.request
from PIL import Image
from playwright.sync_api import sync_playwright
from embargo import EMBARGO, IMAGENS, ativo

# imagens de séries ainda embargadas: na prévia aparecem desfocadas, num cartão à parte (nome-breve.jpg) ⏳
EMB_IMG = {f'img/{i}.webp': EMBARGO[pg][1] for pg, ids in IMAGENS.items() if ativo(pg) for i in ids}

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'img' / 'og'
CACHE = ROOT / 'fonte' / '.cache-fontes'
FONTES = {
    'lora500.ttf': 'https://fonts.gstatic.com/s/lora/v37/0QI6MX1D_JOuGQbT0gvTJPa787wsuyJG.ttf',
    'ws400.ttf': 'https://fonts.gstatic.com/s/worksans/v24/QGY_z_wNahGAdqQ43RhVcIgYT2Xz5u32K0nXNig.ttf',
    'ws500.ttf': 'https://fonts.gstatic.com/s/worksans/v24/QGY_z_wNahGAdqQ43RhVcIgYT2Xz5u32K3vXNig.ttf',
}
CORES = {'azul': '#2F6FDB', 'vermelho': '#E2402A', 'amarelo': '#F2C230', 'laranja': '#E5996B', 'roxo': '#8A5CC7',
         'verde': '#3FA66B', 'vermelho-laranja': '#EA692C', 'amarelo-laranja': '#EBA447', 'amarelo-verde': '#A2BF40',
         'azul-verde': '#31949B', 'azul-roxo': '#5240BF', 'vermelho-roxo': '#C4458D'}

# nome do arquivo, cor de destaque, rótulo, título (None = marca grande), linha de apoio, recortes (imagem, x, y, largura, giro)
CARTOES = [
    ('contramapa', 'azul', 'Mapas e pensamentos territoriais', None,
     'Séries cartográficas, oficinas e ensaios sobre território, raça e cidade.',
     [('img/colagem/estacao-g.webp', 830, 330, 220, 6), ('img/raca-negra.webp', 680, 40, 265, -5),
      ('img/varricao-zl2.webp', 925, 66, 250, 4), ('img/colagem/nota-g.webp', 680, 410, 240, -3)]),
    ('serie-circuito-inferior', 'azul', 'Série 1 · Economia urbana, 2021 a 2022',
     'O circuito inferior da economia urbana da Zona Leste',
     '11 mapas sobre raça, empregos e acesso por transporte em São Paulo.',
     [('img/empregos-baixa.webp', 905, 70, 270, 5), ('img/raca-negra.webp', 680, 40, 290, -4),
      ('img/colagem/estacao-g.webp', 820, 360, 240, -2)]),
    ('serie-limpeza-urbana', 'verde', 'Série 2 · Limpeza urbana, parte 1',
     'Onde a varrição não chega',
     'A varrição de ruas num recorte da Zona Leste e na Zona Oeste de São Paulo.',
     [('img/varricao-zo.webp', 905, 70, 270, 5), ('img/varricao-zl2.webp', 680, 40, 290, -4)]),
]

MOLDE = '''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><style>
@font-face{{font-family:Lora;font-weight:500;src:url("{cache}/lora500.ttf")}}
@font-face{{font-family:"Work Sans";font-weight:400;src:url("{cache}/ws400.ttf")}}
@font-face{{font-family:"Work Sans";font-weight:500;src:url("{cache}/ws500.ttf")}}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;overflow:hidden;background:#EEEDE9;color:#161616;position:relative;font-family:"Work Sans"}}
.grade{{position:absolute;inset:0;background-image:linear-gradient(rgba(22,22,22,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(22,22,22,.07) 1px,transparent 1px);background-size:60px 60px}}
.rec{{position:absolute;background:#F9F8F5;padding:10px;border-radius:14px;box-shadow:0 14px 34px rgba(22,22,22,.16)}}
.rec img{{display:block;width:100%;border-radius:6px}}
.txt{{position:absolute;left:64px;top:60px;bottom:56px;width:{tw}px;display:flex;flex-direction:column}}
.lab{{font-size:19px;font-weight:500;letter-spacing:.14em;text-transform:uppercase;color:#66655F;display:flex;align-items:center;gap:12px}}
.lab i{{width:14px;height:14px;border-radius:50%;background:{cor};flex:none}}
.marca{{white-space:nowrap;font-family:Lora;font-weight:500;font-size:104px;line-height:1;letter-spacing:-.02em;margin-top:auto}}
.o{{display:inline-block;width:.66em;height:.66em;background:{cor};-webkit-mask:url("{ns}") center/contain no-repeat;vertical-align:-.04em;margin:0 .02em}}
h1{{font-family:Lora;font-weight:500;font-size:62px;line-height:1.06;letter-spacing:-.01em;margin-top:auto}}
p.apoio{{font-size:25px;line-height:1.35;color:#161616;margin-top:22px;max-width:540px}}
.pe{{margin-top:auto;display:flex;align-items:center;gap:16px;font-size:20px;color:#66655F}}
.pe b{{font-weight:500;color:#161616;display:flex;align-items:center;gap:10px}}
.pe b .o{{width:22px;height:22px;vertical-align:0}}
.faixa{{position:absolute;left:0;right:0;bottom:0;height:10px;display:flex}}
.faixa i{{flex:1}}
.rec.emb{{overflow:hidden}}.rec.emb img{{filter:blur(16px) saturate(.85);transform:scale(1.08)}}
.selo{{position:absolute;z-index:3;display:flex;align-items:center;gap:12px;padding:16px 22px;border-radius:16px;background:rgba(249,248,245,.72);
  backdrop-filter:blur(14px);border:1.5px solid rgba(63,166,107,.6);box-shadow:0 18px 40px -18px rgba(0,0,0,.35);
  font-size:22px;font-weight:500;letter-spacing:.08em;text-transform:uppercase;white-space:nowrap}}
.selo i{{width:14px;height:14px;border-radius:50%;background:#3FA66B;box-shadow:0 0 0 6px rgba(63,166,107,.22)}}
</style></head><body><div class="grade"></div>{recortes}
<div class="txt"><p class="lab"><i></i>{rotulo}</p>{titulo}<p class="apoio">{apoio}</p>
<div class="pe">{pe}<span>contramapa.github.io</span></div></div>
<div class="faixa">{faixa}</div></body></html>'''


def fontes():
    CACHE.mkdir(exist_ok=True)
    for nome, url in FONTES.items():
        if not (CACHE / nome).exists():
            (CACHE / nome).write_bytes(urllib.request.urlopen(url).read())


def gerar():
    fontes()
    OUT.mkdir(parents=True, exist_ok=True)
    sw = ''.join(f'<i style="background:{c}"></i>' for c in CORES.values())
    ns = 'data:image/svg+xml;base64,' + base64.b64encode((ROOT / 'assets' / 'ananse.svg').read_bytes()).decode()
    with sync_playwright() as p:
        exe = os.environ.get('CHROMIUM')  # ex.: /opt/pw-browsers/chromium
        nav = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        pg = nav.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=1)
        fila = [(n, c, r, t, a, recs, False) for n, c, r, t, a, recs in CARTOES]
        fila += [(n + '-breve', c, r, t, a, recs, True) for n, c, r, t, a, recs in CARTOES if any(s in EMB_IMG for s, *_ in recs)]
        for nome, cor, rotulo, titulo, apoio, recs, breve in fila:
            recortes = ''.join(f'<div class="rec{" emb" if breve and src in EMB_IMG else ""}" style="left:{x}px;top:{y}px;width:{w}px;rotate:{g}deg">'
                               f'<img src="{ROOT / src}"></div>' for src, x, y, w, g in recs)
            if breve and all(src in EMB_IMG for src, *_ in recs):  # cartão só da série: selo no centro dos recortes desfocados
                bx = [(x, y, w) for src, x, y, w, g in recs if src in EMB_IMG]
                cx = sum(x + w / 2 for x, y, w in bx) / len(bx)
                recortes += f'<div class="selo" style="left:{cx:.0f}px;top:250px;translate:-50% 0"><i></i>{EMB_IMG[next(s for s, *_ in recs if s in EMB_IMG)]}</div>'
            if titulo:
                tit = f'<h1>{titulo}</h1>'
                pe = '<b><i class="o"></i>contramapa</b>'
            else:
                tit = '<p class="marca">c<i class="o"></i>ntramapa</p>'
                pe = '<b>lu(i)z dosanjos</b>'
            doc = MOLDE.format(cache=CACHE.as_uri(), root=ROOT.as_uri(), cor=CORES[cor], tw=580,
                               recortes=recortes, rotulo=rotulo, titulo=tit, apoio=apoio, pe=pe, ns=ns,
                               faixa=sw if not titulo else f'<i style="background:{CORES[cor]}"></i>')
            tmp = OUT / f'_{nome}.html'
            tmp.write_text(doc, encoding='utf-8')
            pg.goto(tmp.as_uri())
            pg.wait_for_load_state('networkidle')
            pg.evaluate('document.fonts.ready')
            png = pg.screenshot(type='png')
            tmp.unlink()
            im = Image.open(io.BytesIO(png)).convert('RGB')
            for q in (86, 80, 74, 68):
                buf = io.BytesIO()
                im.save(buf, 'JPEG', quality=q, optimize=True, progressive=True)
                if buf.tell() < 300_000:
                    break
            (OUT / f'{nome}.jpg').write_bytes(buf.getvalue())
            print(f'✅ img/og/{nome}.jpg  {buf.tell() // 1024} KB (qualidade {q})')
        nav.close()


if __name__ == '__main__':
    gerar()
