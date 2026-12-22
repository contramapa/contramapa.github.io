#!/usr/bin/env python3
"""Prévia animada no menu do cabeçalho (pedido do Luiz, 2026-12-10). 🎞️

Ao passar o mouse (ou o foco do teclado) sobre Mapas, Séries ou Oficinas, abre um cartão pequeno
com uma colagem de quadros arredondados (ref. Pinterest 867365209520762404). Em cada quadro as imagens
do que há dentro passam em sequência, com troca suave e um zoom lento, como uma mini vitrine em vídeo.

  • Dados aqui (PREVIA); estilo em assets/menu-previa.css; comportamento em assets/menu-previa.js.
  • Miniaturas leves em img/menu/ (webp, 320 px de largura): rode  python3 fonte/menu_previa.py
    depois de trocar um mapa ou uma foto. build.py só gera as que faltam.
  • Série embargada (fonte/embargo.py): o quadro usa uma miniatura já desfocada na própria imagem
    (sufixo -breve), nunca a nítida. Depois da data o script troca sozinho pela nítida.
  • Celular e telas de toque: nada muda, o menu continua só com os links.
  • Movimento reduzido: imagem parada, sem troca nem zoom.
"""
import html, pathlib, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from embargo import ativo as _emb_ativo, oficina as _of_emb  # noqa: E402

S1 = 'serie-circuito-inferior.html'
S2 = 'serie-limpeza-urbana.html'
LARG = 320          # largura das miniaturas (o quadro maior tem ~330 px de largura na tela)
QUAL = 62           # qualidade webp: cada miniatura fica entre 8 e 25 KB

# Próximas séries, na ordem do calendário de posts (também usadas na página Séries, em build.py: NEXT = PROXIMAS) 🗓️
# QUANDO: dia já definido pelo Luiz ou só o mês previsto. Mudou o calendário (PLANO do artefato), mude aqui também.
# Limpeza urbana parte 2 (14/01) e TCC parte 2 (13/05) não entram: são a Série 2 e a série do TCC.
QUANDO = {
    'TCC: saneamento e racismo ambiental': '23/12',
    'Bacia do Tocantins-Araguaia': '27/12',
    'De Itaquera à cidade': '28/01',
    'Taboão da Serra': 'março',
    'Maricá nas bordas da metrópole': 'março',
    'A questão regional do Acre': '01/04',
    'São Vicente': 'abril',
}
PROXIMAS = list(QUANDO)
# Lista "Em preparação" da página Séries (Luiz, 2026-12-22): os próximos posts na ordem do calendário, com as partes 2
# das séries já abertas. (número da série, título, quando). Dia exato só onde o Luiz confirmou; o resto, só o mês. 🗓️
EM_PREP = [
    (3, 'TCC: saneamento e racismo ambiental, parte 1', '23/12'),
    (8, 'Bacia do Tocantins-Araguaia', '27/12'),
    (2, 'Limpeza urbana, parte 2: a cidade inteira', 'janeiro'),
    (5, 'De Itaquera à cidade', '28/01'),
    (6, 'Taboão da Serra', 'março'),
    (7, 'Maricá nas bordas da metrópole', 'março'),
    (4, 'A questão regional do Acre', '01/04'),
    (9, 'São Vicente', 'abril'),
    (3, 'TCC: saneamento e racismo ambiental, parte 2', '13/05'),
]

# Quadro: rótulo do alto, título, linha de baixo, destino, cor, imagens (caminho em img/, sem .webp),
# série embargada (ou None), largo (ocupa as duas colunas)
# of: oficinas "logo mais" (fonte/embargo.py), com imagens já desfocadas no arquivo (img/oficinas/breve/) 🔒
def Q(k, t, m, href, cor, imgs, emb=None, largo=False, textos=None, of=None):
    return dict(k=k, t=t, m=m, href=href, cor=cor, imgs=imgs, emb=emb, largo=largo, textos=textos, of=of)


B = 'oficinas/breve/'
UFABC = ('opgm20233', 'opu20232', 'opapir20231', 'opmmr20223')


PREVIA = {
    'mapas.html': dict(rotulo='Prévia dos mapas', fim='Ver todos os mapas', quadros=[
        Q('Série 1', 'Raça', '2 mapas · Censo 2022', f'{S1}#raca-negra', 'azul', ['raca-negra', 'raca-branca']),
        Q('Série 1', 'Quem chega', '6 mapas · 30, 60 e 90 min', f'{S1}#acesso-negras-30', 'azul',
          ['acesso-negras-30', 'acesso-negras-60', 'acesso-negras-90']),
        Q('Série 1', 'Empregos', '3 mapas · escolaridade', f'{S1}#empregos-baixa', 'azul',
          ['empregos-baixa', 'empregos-media', 'empregos-alta']),
        Q('Série 2', 'Varrição', '2 mapas · 2021', S2, 'verde', ['varricao-zl2', 'varricao-zo'], emb=S2),
    ]),
    'series.html': dict(rotulo='Prévia das séries', fim='Ver todas as séries', quadros=[
        Q('Série 1', 'Circuito inferior', 'Zona Leste · 11 mapas', S1, 'azul',
          ['bento/plataforma', 'raca-negra', 'campo/zl-foto-1', 'acesso-negras-60']),
        Q('Série 2', 'Limpeza urbana', 'Parte 1 · 2 mapas', S2, 'verde', ['varricao-zl2', 'lu-frequencia', 'varricao-zo'], emb=S2),
        Q('Em preparação', f'{len(PROXIMAS)} séries', 'Lista provisória', 'series.html', 'amarelo', [], largo=True, textos=PROXIMAS),
    ]),
    'oficinas.html': dict(rotulo='Prévia das oficinas', fim='Ver todas as oficinas', quadros=[
        Q('UFBA · 2026.2', 'Chegança', 'Salvador', 'oficinas.html#arqc1820262', 'vermelho',
          [B + 'arqc1820262-03', B + 'arqc1820262-01', B + 'arqc1820262-11'], of='arqc1820262'),
        Q('UFBA · 2026.1', 'Bonocô', 'Mobilidade', 'oficinas.html#arqc1820261', 'laranja', [B + 'arqc1820261-01'], of='arqc1820261'),
        Q('UFABC · 2022 a 2023', 'Quatro oficinas', 'Maceió, Taboão, Maricá, Tocantins', 'oficinas.html', 'roxo',
          [B + 'opgm20233-01', B + 'opu20232-02', B + 'opapir20231-03', B + 'opmmr20223-05'], largo=True, of=UFABC),
    ]),
    # Reflexões ainda sem ensaio publicado: a prévia mostra o formato (caderno, campo) e o aviso
    'reflexoes.html': dict(rotulo='Prévia das reflexões', fim='Ver as reflexões', quadros=[
        Q('Caderno', 'Manuscritos', 'Notas de campo', 'reflexoes.html', 'roxo', ['colagem/nota-g', 'colagem/mental-g']),
        Q('Campo', 'Fotos e vídeo', 'Zona Leste', 'reflexoes.html', 'roxo', ['campo/zl-foto-2', 'colagem/estacao-g', 'colagem/placa-g']),
        Q('Ensaios', 'Logo mais', 'Às quintas, 19h20', 'reflexoes.html', 'roxo', [], largo=True,
          textos=['Primeiro ensaio logo mais', 'O que o mapa mostra', 'E o que ele deixa de fora', 'Leitura de cinco minutos']),
    ]),
    'sobre.html': dict(rotulo='Prévia do sobre', fim='Ver a linha do tempo', quadros=[
        Q('Pesquisa', 'Território e raça', 'Mapas e análise', 'sobre.html', 'verde', ['raca-negra', 'empregos-baixa', 'acesso-negras-60']),
        # oficinas da docência estão "logo mais": o quadro fica só com texto, sem imagem delas
        Q('Docência', 'Tirocínio', 'UFBA · ARQC18', 'sobre.html', 'verde', [],
          textos=['Tirocínio docente', 'ARQC18 · FAUFBA', 'Oficinas logo mais']),
        Q('Linha do tempo', 'lu(i)z dosanjos', 'De 2017 a 2028', 'sobre.html', 'verde', [], largo=True,
          textos=['17 · Técnico em Edificações', '20 · Entra na UFABC', '21 · Iniciação científica', '24 · Planejamento Territorial', '26 · Mestrado em Urbanismo, UFBA']),
    ]),
}


def _mini(nome, breve=False):
    return f'img/menu/{nome.replace("/", "-")}{"-breve" if breve else ""}.webp'


def gerar_miniaturas(tudo=False):
    """Miniaturas leves para o menu. Com tudo=False, só as que faltam. 🖼️"""
    from PIL import Image, ImageFilter
    (RAIZ / 'img' / 'menu').mkdir(exist_ok=True)
    feitas = 0
    for p in PREVIA.values():
        for q in p['quadros']:
            for n in q['imgs']:
                for breve in ([False, True] if q['emb'] else [False]):
                    dst = RAIZ / _mini(n, breve)
                    if dst.exists() and not tudo:
                        continue
                    im = Image.open(RAIZ / 'img' / f'{n}.webp').convert('RGB')
                    im = im.resize((LARG, round(im.height * LARG / im.width)), Image.LANCZOS)
                    if breve:  # desfoque gravado na imagem: a versão do embargo nunca mostra o mapa
                        im = im.resize((40, round(im.height * 40 / im.width)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
                        im = im.resize((LARG, round(LARG * im.height / im.width)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
                    im.save(dst, 'WEBP', quality=QUAL if not breve else 50, method=6)
                    feitas += 1
    if feitas:
        print(f'🖼️  {feitas} miniaturas do menu em img/menu/')


# fotos (campo, oficina, caderno) ganham o banho da cor do post; mapas voltam às próprias cores
def _foto(n):
    return n.startswith(('campo/', 'colagem/', 'bento/plataforma', 'oficinas/cheganca/', 'oficinas/breve/arqc1820262'))


def _of_ativo(q):
    ids = q.get('of') or ()
    ids = (ids,) if isinstance(ids, str) else ids
    return next((e for e in map(_of_emb, ids) if e), None)


def _quadro(q, i):
    e = _emb_ativo(q['emb']) if q['emb'] else _of_ativo(q)
    serie = bool(e and q['emb'])  # série com data: troca a miniatura desfocada pela nítida no horário
    cls = 'pv-q' + (' pv-l' if q['largo'] else '') + (' pv-txt' if q['textos'] else '') + (' pv-emb' if e else '') + (' pv-of' if e and not q['emb'] else '')
    ate = f' data-pv-ate="{e[0]}"' if e and e[0] else ''
    if q['textos']:
        media = ''.join(f'<span class="pv-f{" on" if j == 0 else ""}">{html.escape(t)}</span>' for j, t in enumerate(q['textos']))
    else:
        # src fica vazio até o cartão abrir pela primeira vez (menu-previa.js), para não pesar a página
        media = ''.join(
            f'<img alt="" decoding="async" data-src="{_mini(n, serie)}"' + (f' data-livre="{_mini(n)}"' if serie else '')
            + (' data-foto' if _foto(n) else '')
            + (' class="on"' if j == 0 else '') + '>' for j, n in enumerate(q['imgs'])) + '<span class="pv-tint"></span>'
    selo = f'<span class="pv-selo">{html.escape(e[1].split(" às")[0])}</span>' if e else ''
    return (f'<a class="{cls}" href="{q["href"]}" style="--c:var(--{q["cor"]});--v:var(--viva-{q["cor"]});--i:{i}"{ate}>'
            f'<span class="pv-im" aria-hidden="true">{media}</span>'
            f'<span class="pv-k"><i aria-hidden="true"></i>{html.escape(q["k"])}</span>{selo}'
            f'<span class="pv-b"><b>{html.escape(q["t"])}</b><small>{html.escape(q["m"])}</small></span></a>')


def nav_html(nav, cur):
    """Links do menu; os que têm prévia ganham o cartão logo depois do link."""
    out = []
    for h, t in nav:
        a = f'<a href="{h}"{" aria-current=\"page\"" if h == cur else ""}>{t}</a>'
        p = PREVIA.get(h)
        if not p:
            out.append(a)
            continue
        pid = 'pv-' + h.split('.')[0]
        quadros = ''.join(_quadro(q, i) for i, q in enumerate(p['quadros']))
        out.append(f'<span class="nv" data-pv>{a}'
                   f'<span class="pv" id="{pid}" role="group" aria-label="{p["rotulo"]}">'
                   f'<span class="pv-g">{quadros}</span>'
                   f'<a class="pv-fim" href="{h}" style="--i:{len(p["quadros"])}">{p["fim"]}<span aria-hidden="true">→</span></a></span></span>')
    return ''.join(out)


if __name__ == '__main__':
    gerar_miniaturas(tudo=True)
