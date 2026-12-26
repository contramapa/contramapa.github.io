#!/usr/bin/env python3
"""Gera as páginas do site contramapa (v3, estilo editorial claro). 🗺️"""
import pathlib, html, datetime

OUT = pathlib.Path(__file__).resolve().parent.parent
import menu_previa  # prévia animada no menu (Mapas, Séries, Oficinas) 🎞️
NAV = [('mapas.html', 'Mapas'), ('series.html', 'Séries'), ('oficinas.html', 'Oficinas'),
       ('reflexoes.html', 'Reflexões'), ('sobre.html', 'Sobre')]
IG = 'https://www.instagram.com/contramapa/'
IG_AT = '@contramapa'
# Perfis oficiais do contramapa (pedido do Luiz, 2026-12-08). Ícones simples em traço, cor do texto. 🔗
_SV = '<svg class="ri" width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{}</svg>'
REDES = [
    ('Instagram', IG, '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".6" fill="currentColor"/>'),
    ('Substack', 'https://contramapa.substack.com/', '<path d="M5 4.5h14M5 8.5h14"/><path d="M5 12.5h14v8l-7-4-7 4z"/>'),
    ('SpatialNode', 'https://spatialnode.net/contramapa/about', '<circle cx="6" cy="7" r="2.3"/><circle cx="18" cy="6" r="2.3"/><circle cx="12" cy="18" r="2.3"/><path d="M8.2 7.6 15.8 6.4M7.2 9 11 16M16.9 8.1 13 16"/>'),
    ('Threads', 'https://www.threads.com/@contramapa', '<path d="M16.5 11.2c-.3-3-2.2-4.2-4.4-4.2-2.6 0-4.6 1.9-4.6 5s2 5 4.8 5c2.9 0 4.9-1.6 4.9-4.1 0-2.2-1.8-3.3-4-3.3-1.9 0-3.1.9-3.1 2.3 0 1.3 1.1 2 2.4 2 2.2 0 3.3-1.9 3.3-4.6"/><path d="M20 12c0 5-3.4 8.5-8 8.5S4 17 4 12s3.4-8.5 8-8.5c3.5 0 6 1.9 7.2 4.6"/>'),
    ('Facebook', 'https://www.facebook.com/profile.php?id=61597077341651', '<path d="M14.5 21v-7.5h2.7l.4-3.2h-3.1V8.4c0-.9.3-1.6 1.6-1.6h1.7V4a20 20 0 0 0-2.5-.1c-2.5 0-4.1 1.5-4.1 4.2v2.3H8.5v3.2h2.7V21"/>'),
    ('TikTok', 'https://www.tiktok.com/@contramapa', '<path d="M13.5 3.5v11.8a3.6 3.6 0 1 1-3.6-3.6"/><path d="M13.5 3.5c.4 2.7 2.3 4.5 5 4.7"/>'),
    ('X', 'https://x.com/contramapaa', '<path d="M4.5 4.5 19.5 19.5M19.5 4.5l-5.9 5.9M10.4 13.6l-5.9 5.9"/>'),
    ('LinkedIn', 'https://www.linkedin.com/company/145582948/', '<rect x="3.5" y="3.5" width="17" height="17" rx="3"/><path d="M8 10.5V16M8 7.6v.1M11.5 16v-5.5M11.5 13c0-1.6 1-2.6 2.3-2.6s2.2.9 2.2 2.6V16"/>'),
    ('Pinterest', 'https://br.pinterest.com/contramapaa/', '<circle cx="12" cy="12" r="8.5"/><path d="M11.6 10.4 9.8 19.6"/><path d="M10.2 14.6c-1.2-.9-1.6-2.3-1.2-3.7.6-2 2.5-3.2 4.6-2.9 2.1.3 3.4 2 3.1 4.1-.3 2.3-1.9 3.8-3.7 3.6-1-.1-1.6-.8-1.5-1.8"/>'),
]


# Botão "Redes sociais" do cabeçalho (pedido do Luiz, 2026-12-10): abre uma lista suspensa com os perfis,
# no hover (mouse) ou no clique/toque. Ordem da lista e itens "logo mais". Comportamento em assets/site.js. 🌐
RS_ORDEM = ['Instagram', 'Threads', 'Facebook', 'TikTok', 'X', 'LinkedIn', 'Pinterest', 'SpatialNode', 'Substack']
RS_BREVE = set()  # Substack saiu do "logo mais" em 2026-12-14, com o primeiro ensaio publicado
_CHEV = '<svg class="rs-chev" width="10" height="10" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 3.8 5 6.8 8 3.8" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def redes_menu_html():
    r = {n: (u, i) for n, u, i in REDES}
    itens = ''.join(
        f'<li role="none" style="--i:{k}"><a role="menuitem" tabindex="-1" href="{r[n][0]}" rel="me noopener" target="_blank"'
        f'{" class=\"is-breve\"" if n in RS_BREVE else ""}>'
        f'<span class="rs-ic">{_SV.format(r[n][1])}</span><span class="rs-n">{n}</span>'
        + ('<span class="rs-tag">logo mais</span>' if n in RS_BREVE else '')
        + '<span class="rs-go" aria-hidden="true">↗</span></a></li>'
        for k, n in enumerate(RS_ORDEM))
    return (f'<div class="rs c-azul" data-rs>'  # cor sem JS; site.js troca para a cor do post mais recente (POSTS_COR)
            f'<button class="pill-a rs-b" type="button" aria-haspopup="menu" aria-expanded="false" aria-controls="rs-m" id="rs-b">'
            f'<span>Redes sociais</span>{_CHEV}</button>'
            f'<ul class="rs-m" id="rs-m" role="menu" aria-labelledby="rs-b">{itens}</ul></div>')


def redes_html(cls):
    return f'<ul class="{cls}" aria-label="contramapa nas redes">' + ''.join(
        f'<li><a href="{u}" rel="me noopener" target="_blank">{_SV.format(i)}<span>{n}</span></a></li>' for n, u, i in REDES) + '</ul>'


# Onde cada série foi publicada (pedido do Luiz, 2026-12-09): todos os lugares, sem favorecer um só.
# O Instagram é a origem do post e aparece maior. Para acrescentar o link de um post quando ele sair,
# preencha "post" (vale mais que "url", que é o perfil). "breve": True mostra o lugar como "Logo mais". ✏️
_DOC = '<path d="M7 3.5h7l4 4v13H7z"/><path d="M14 3.5v4h4M9.5 12h6M9.5 15h6M9.5 18h4"/>'
_ICON = {n: i for n, _, i in REDES}
PUB_S1 = [
    dict(nome='Instagram', tipo='Carrossel', quando='10/12/2026, 19h20', url=IG, post=None,
         texto='O post de origem: mapas, campo, manuscritos e fragmentos de texto num carrossel só.'),
    dict(nome='SpatialNode', tipo='Artigo', quando='08/12/2026', url='https://spatialnode.net/articles/o-que-a-economia-urbana-esconde-a-zona-leste-expoe76da66'),
    dict(nome='Substack', tipo='Ensaio', quando='14/12/2026', url='https://contramapa.substack.com/',
         post='https://contramapa.substack.com/p/o-que-a-economia-urbana-esconde-a'),
    dict(nome='Boletim Campineiro de Geografia', tipo='Artigo científico', quando='2023', url='https://doi.org/10.54446/bcg.v13i2.3016',
         det='v. 13, n. 2. DOI 10.54446/bcg.v13i2.3016', icon=_DOC),
    dict(nome='XX ENANPUR', tipo='Anais', quando='Belém, 2023', url='https://anpur.org.br/wp-content/uploads/2023/10/st12-16.pdf',
         det='Sessão Temática 12', icon=_DOC),
    dict(nome='Facebook', tipo='Post', quando='a partir de 10/12', url='https://www.facebook.com/profile.php?id=61597077341651', post=None),
    dict(nome='Threads', tipo='Post', quando='a partir de 10/12', url='https://www.threads.com/@contramapa', post=None),
    dict(nome='X', tipo='Post', quando='a partir de 10/12', url='https://x.com/contramapaa', post=None),
    dict(nome='TikTok', tipo='Carrossel', quando='a partir de 10/12', url='https://www.tiktok.com/@contramapa', post=None),
    dict(nome='LinkedIn', tipo='Post', quando='a partir de 10/12', url='https://www.linkedin.com/company/145582948/', post=None),
    dict(nome='Pinterest', tipo='Pins', quando='a partir de 10/12', url='https://br.pinterest.com/contramapaa/', post=None),
]
# Série 2 (limpeza urbana, parte 1): acrescente as outras redes quando saírem. 🧹
PUB_S2 = [
    dict(nome='Instagram', tipo='Carrossel', quando='21/12/2026, 20h40', url=IG, post=None,
         texto='O post de origem: mapas, gráficos, fotos e fragmentos de texto num carrossel só.'),
    dict(nome='Substack', tipo='Ensaio', quando='21/12/2026', url='https://contramapa.substack.com/',
         post='https://contramapa.substack.com/p/onde-a-varricao-nao-chega'),
    dict(nome='LinkedIn', tipo='Documento', quando='21/12/2026', url='https://www.linkedin.com/company/145582948/',
         post='https://www.linkedin.com/feed/update/urn:li:ugcPost:7540938255219929088'),
]


def _pub_link(p):
    return p.get('post') or p['url']


# Colagem "bento" da capa da Série 1: cartões separados, que trocam de lugar e de tamanho em loop (assets/site.js). 🧩
# Posição inicial (sem JS ou com movimento reduzido) = primeiro arranjo de BENTO_L em site.js. (x, y, w, h) numa grade 10 x 6.
# Cada cartão leva ao item correspondente na página da Série 1.
_S1 = 'serie-circuito-inferior.html'
BENTO_T = [  # (arquivo, posição do recorte, link, rótulo, x, y, w, h)
    ('img/bento/plataforma.webp', '60% 50%', f'{_S1}#campo-plataforma', 'Vídeo de campo: plataforma de trem na Zona Leste', 0, 0, 6, 6),
    ('img/bento/mapa-acesso.webp', '72% 42%', f'{_S1}#acesso-negras-60', 'Mapa: quantas pessoas negras chegam em 60 minutos', 6, 0, 4, 4),
    ('img/campo/zl-foto-2.webp', '50% 55%', f'{_S1}#campo-estacao', 'Foto de campo: acesso a estação de trem', 6, 4, 2, 2),
    ('img/campo/zl-foto-1.webp', '50% 30%', f'{_S1}#campo-placa', 'Foto de campo: placa da linha 3766', 8, 4, 2, 2),
]
# Colagem da Série 2 (pedido do Luiz, 2026-12-22): mesmo efeito da Série 1, com a foto dos garis, os mapas e o gráfico. 🧹
_S2 = 'serie-limpeza-urbana.html'
BENTO_T2 = [
    ('img/bento/garis.webp', '50% 30%', _S2, 'Foto: garis da Limpurb em Salvador', 0, 0, 6, 6),
    ('img/varricao-zl2-p.webp', '45% 40%', f'{_S2}#varricao-zl2', 'Mapa: onde a varrição não chega, recorte da Zona Leste', 6, 0, 4, 4),
    ('img/lu-raca-s.webp', '50% 55%', f'{_S2}#lu-raca', 'Gráfico: no entorno de quem é negro, mais ruas sem varrição', 6, 4, 2, 2),
    ('img/varricao-zo-s.webp', '50% 45%', f'{_S2}#varricao-zo', 'Mapa: Zona Oeste, quase toda rua é varrida', 8, 4, 2, 2),
]
_IG_SV = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.3" cy="6.7" r="1.1" fill="currentColor"/></svg>'


def bento_html(ig, ig_txt, cards=None):
    """Cartões da colagem. Mouse em cima (ou toque/foco) abre um pop-up com duas opções:
    ver o item na página da série ou ver o post no Instagram. 🧩"""
    def card(f, op, hr, lb, x, y, w, h):
        return (f'<div class="bt" tabindex="0" role="group" aria-label="{lb}" style="--x:{x};--y:{y};--w:{w};--h:{h}">'
                f'<img src="{f}" alt="" loading="lazy" style="object-position:{op}">'
                f'<span class="bt-pop"><span class="bt-lb">{lb}</span>'
                f'<a class="bt-a" href="{hr}" aria-label="Ver na série: {lb}"><i class="t-l">Ver na série</i><i class="t-s">Série</i> <span aria-hidden="true">→</span></a>'
                f'<a class="bt-a bt-ig" href="{ig}" target="_blank" rel="noopener" aria-label="{ig_txt} (abre o Instagram)">{_IG_SV}<i class="t-l">{ig_txt}</i> <span aria-hidden="true">↗</span></a>'
                f'</span></div>')
    return ''.join(card(*t) for t in (cards or BENTO_T))


def pasta_html(resto, card, hid):
    """Pilha "Também em" (pedido do Luiz, 2026-12-10, troca a pasta do PR 36): três cartões translúcidos empilhados
    atrás, cada um com o começo de um lugar onde a série saiu, e um cartão branco na frente com título, contagem
    e botão redondo com seta. Ao abrir, os cartões dos outros lugares saem de dentro da pilha (site.js). 🗂️"""
    pid = f'{hid}-pasta'
    n = len(resto)
    def lugar(p):
        quando = 'logo mais' if p.get('breve') else (p.get('quando') or '')
        return (f'<span class="pf-pl"><span class="pf-pt">{p["nome"]}</span>'
                f'<span class="pf-pd">{p["tipo"]}{" · " + quando if quando else ""}</span></span>')
    def previa(k, par):
        # cada cartão translúcido mostra 2 lugares lado a lado (pedido do Luiz, 2026-12-10)
        return f'<i class="pf-p" style="--i:{k}">{"".join(lugar(p) for p in par)}</i>'
    # o cartão mais próximo da frente (--i:2) mostra os 2 primeiros lugares; os de trás aparecem ao passar o mouse
    pares = [resto[j:j + 2] for j in range(0, min(6, len(resto)), 2)]
    papeis = ''.join(previa(2 - k, par) for k, par in reversed(list(enumerate(pares))))
    seta = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 6l6 6-6 6"/></svg>'
    return (f'<div class="pf c-azul rv" data-pc data-pf>'
            f'<button class="pf-b" type="button" aria-expanded="false" aria-controls="{pid}" aria-label="Também em: {n} lugares. Abrir a lista">'
            f'<span class="pf-pilha" aria-hidden="true">{papeis}</span>'
            f'<span class="pf-frente" aria-hidden="true">'
            f'<span class="pf-t">Também em…</span>'
            f'<span class="pf-n">{n} lugares</span>'
            f'<span class="pf-mais">{seta}</span>'
            f'</span></button>'
            f'<div class="pf-ls" id="{pid}" role="region" aria-label="Também em: {n} lugares">'
            f'<ul class="pubs">{"".join(card(p) for p in resto)}</ul></div></div>')


def onde_html(pubs, img, titulo, lede, serie_href=None, hid='onde-t', cor='azul', bento=True, cards=None):
    """Bloco "Onde foi publicado": o primeiro lugar (Instagram) em destaque, os demais iguais entre si. 📍"""
    d, resto = pubs[0], pubs[1:]
    ver = 'Ver o post no' if d.get('post') else 'Ver no'
    serie = f'<a class="novo-s" href="{serie_href}">Ver os mapas da série</a>' if serie_href else ''
    def card(p):
        ic = _SV.format(p.get('icon') or _ICON.get(p['nome'], _DOC))
        quando = 'Logo mais' if p.get('breve') else p['quando']
        det = f'<span class="pub-d">{p["det"]}</span>' if p.get('det') else ''
        cls = ' is-breve' if p.get('breve') else ''
        # cartão em forma de pasta: aba com ícone e tipo, pílula no canto com a data, corpo com o nome 🗂️
        return (f'<li><a class="pub{cls}" href="{_pub_link(p)}" target="_blank" rel="noopener">'
                f'<span class="pub-aba">{ic}<span class="pub-t lab" title="{p["tipo"]}">{p["tipo"]}</span></span>'
                + (f'<span class="pub-q lab">{quando}</span>' if quando else '')
                + f'<span class="pub-c"><span class="pub-n">{p["nome"]}</span>{det}'
                f'<span class="pub-go" aria-hidden="true">↗</span></span></a></li>')
    # a colagem (bento) é da Série 1; as outras séries mostram uma imagem só 🖼️
    mosaico = (f'<div class="novo-m bento rv" role="group" aria-label="Colagem da série: em cada cartão, ver o item na página da série ou o post no Instagram">{bento_html(_pub_link(d), "Ver o post" if d.get("post") else "Ver no Instagram", cards)}</div>'
               if bento else f'<a class="novo-m rv" style="align-self:start" href="{_pub_link(pubs[1] if len(pubs) > 1 else d)}" target="_blank" rel="noopener"><img src="{img}" alt="" loading="lazy"></a>')
    return f'''<section class="onde c-{cor}" aria-labelledby="{hid}">
  <div class="novo">
    {mosaico}
    <div class="novo-x">
      <p class="lab novo-k rv"><i class="ns" aria-hidden="true"></i>Onde foi publicado · {d['nome']} · {d['quando']}</p>
      <h2 class="novo-t rv" id="{hid}">{titulo}</h2>
      <p class="novo-l rv">{lede}</p>
      <div class="novo-a rv"><a class="pill-a" href="{_pub_link(d)}" target="_blank" rel="noopener">{_SV.format(_ICON['Instagram'])}{ver} {d['nome']} ↗</a>{serie}</div>
      {pasta_html(resto, card, hid)}
    </div>
  </div>
</section>'''


# paleta: primárias, secundárias e terciárias (entre primária e secundária vizinhas na roda)
CORES = ['azul', 'vermelho', 'amarelo', 'laranja', 'roxo', 'verde',
         'vermelho-laranja', 'amarelo-laranja', 'amarelo-verde', 'azul-verde', 'azul-roxo', 'vermelho-roxo']
SW = ''.join(f'<i style="background:var(--{c})"></i>' for c in CORES)


# Prévia ao compartilhar o link (WhatsApp, Instagram, Facebook, X, LinkedIn, Telegram): Open Graph + Twitter Card. 🔗
# As URLs precisam ser absolutas. Imagens 1200x630 geradas por fonte/og.py (img/og/*.jpg, menos de 300 KB).
BASE = 'https://contramapa.github.io/'
DESC_PADRAO = 'Mapas e pensamentos territoriais de lu(i)z dosanjos: séries cartográficas, oficinas e ensaios sobre território, raça e cidade.'
OG = {  # arquivo: (descrição, imagem em img/og/)
    'index.html': (DESC_PADRAO, 'contramapa.jpg'),
    'mapas.html': ('Arquivo de mapas do contramapa, com fonte e ano: raça, empregos, acesso por transporte e varrição de ruas em São Paulo.', 'contramapa.jpg'),
    'series.html': ('Cada pesquisa vira uma série: mapas, fotos de campo, fragmentos de texto e manuscritos reunidos numa página só.', 'contramapa.jpg'),
    'serie-circuito-inferior.html': ('Série 1: 11 mapas sobre raça, empregos e acesso por transporte na Zona Leste de São Paulo, com leituras, comparador e referências.', 'serie-circuito-inferior.jpg'),
    'serie-limpeza-urbana.html': ('Série 2, parte 1: onde a varrição de ruas não chega num recorte da Zona Leste e como isso se compara à Zona Oeste de São Paulo.', 'serie-limpeza-urbana.jpg'),
    'oficinas.html': ('Oficinas de planejamento territorial e de prática territorial: diagnósticos, mapas, policy brief e materiais pedagógicos (UFABC e UFBA).', 'contramapa.jpg'),
    'reflexoes.html': ('Ensaios que acompanham os mapas: o que o mapa mostra, e o que ele deixa de fora.', 'contramapa.jpg'),
    'sobre.html': ('Luiz Felipe dos Anjos: planejamento territorial, geoprocessamento, estudos territoriais e relações raciais.', 'contramapa.jpg'),
}


def og_tags(file, title):
    desc, img = OG.get(file, (DESC_PADRAO, 'contramapa.jpg'))
    e = _emb_ativo(file)
    if e:  # prévia sem o mapa até a data de liberação
        desc = f'{e[1]}. {desc}'
    breve = img.replace('.jpg', '-breve.jpg')
    if any(_emb_ativo(f) for f in EMB) and (OUT / 'img' / 'og' / breve).exists():  # cartão com recortes da série desfocados
        img = breve
    url = BASE + ('' if file == 'index.html' else file)
    if file == 'index.html':
        title = 'contramapa · mapas e pensamentos territoriais'
    e = lambda v: html.escape(v, quote=True)
    return f'''<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="contramapa">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}img/og/{img}">
<meta property="og:image:secure_url" content="{BASE}img/og/{img}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}: cartão do contramapa com mapas recortados sobre fundo claro.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@contramapaa">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{BASE}img/og/{img}">
<meta name="twitter:image:alt" content="{e(title)}: cartão do contramapa com mapas recortados sobre fundo claro.">'''


menu_previa.gerar_miniaturas()

# versão dos arquivos de estilo e script, para o navegador não usar cópia antiga depois de uma mudança 🔄
import hashlib
VER = hashlib.sha1(b''.join((OUT / 'assets' / f).read_bytes() for f in ('site.css', 'site.js', 'image-compare.js', 'ascii-wake.js', 'menu-previa.css', 'menu-previa.js', 'recursos.css', 'recursos.js', 'series-fila.css', 'series-fila.js'))).hexdigest()[:8]


def page(file, title, search, color, body, current=None, lb=False, js=(), css=()):
    cur = current or file
    nav = menu_previa.nav_html(NAV, cur)
    dialog = ('<dialog id="lb" aria-label="Mapa ampliado"><div class="lb"><img id="lb-img" src="" alt=""></div>'
              '<button class="lb-close" type="button" id="lb-close">Fechar</button></dialog>') if lb else ''
    doc = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="claude:search" content="{html.escape(search)}">
{og_tags(file, title)}
<meta name="robots" content="noindex, nofollow, noarchive, noimageindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Work+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">
<!-- Graphie (Adobe Fonts, kit akp1maz) -->
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<link rel="preconnect" href="https://p.typekit.net" crossorigin>
<link rel="stylesheet" href="https://use.typekit.net/akp1maz.css">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="contramapa: séries" href="feed.xml">
<script>/* versão preta (alternativa): ?tema=preta liga, ?tema=clara volta; botão no cabeçalho */try{{var t=new URLSearchParams(location.search).get("tema");if(t)localStorage.setItem("tema",t);if(localStorage.getItem("tema")==="preta")document.documentElement.dataset.tema="preta"}}catch(e){{}}</script>
<script>/* paleta suave é a padrão; ?paleta=viva mostra a viva antiga, ?paleta=suave volta */try{{var q=new URLSearchParams(location.search).get("paleta");if(q)localStorage.setItem("paleta",q);if(localStorage.getItem("paleta")==="viva")document.documentElement.dataset.paleta="viva"}}catch(e){{}}</script>
<link rel="stylesheet" href="assets/site.css?v={VER}">
<noscript><style>.rv{{opacity:1;transform:none}}</style></noscript>
<link rel="stylesheet" href="assets/menu-previa.css?v={VER}">
<link rel="stylesheet" href="assets/recursos.css?v={VER}">
{''.join(f'<link rel="stylesheet" href="assets/{c}?v={VER}">' + chr(10) for c in css)}</head>
<body class="c-{color}">
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
<header class="top">
  <a class="brand" href="index.html"><i class="ns" aria-hidden="true"></i>contramapa</a>
  <span class="clock lab" aria-hidden="true">Salvador / São Paulo · <b id="clock">--:--:--</b> (BRT)</span>
  <nav class="nav" aria-label="Seções">{nav}</nav>
  <button class="tema-b" type="button" aria-pressed="false" aria-label="Versão preta" title="Versão preta"><i aria-hidden="true"></i></button>
  {redes_menu_html()}
</header>
<main id="conteudo" tabindex="-1">
{body}
</main>
<footer class="foot">
  <p class="foot-big">c<span class="o-ns">o</span>ntramapa</p>
  <p class="foot-sym lab"><i class="ns" aria-hidden="true"></i>Ananse Ntontan, a teia de Ananse: símbolo adinkra da sabedoria, da criatividade e das tramas que ligam lugares e pessoas.</p>
  <div class="foot-row lab">
    <span>Mapas e pensamentos territoriais de <span class="sig">lu(i)z dosanjos</span></span>
    <span class="sw" aria-hidden="true">{SW}</span>
    <a href="{IG}">{IG_AT}</a>
    <a href="feed.xml">RSS</a>
  </div>
  {redes_html('redes foot-redes lab')}
</footer>
{dialog}
{''.join(f'<script src="assets/{j}?v={VER}"></script>' + chr(10) for j in js)}<script src="assets/ascii-wake.js?v={VER}"></script>
<script src="assets/site.js?v={VER}"></script>
<script src="assets/menu-previa.js?v={VER}"></script>
<script src="assets/recursos.js?v={VER}"></script>
</body>
</html>
'''
    (OUT / file).write_text(doc, encoding='utf-8')
    print('✅', file)


FONTE_IBGE, FONTE_IPEA = 'IBGE, Censo Demográfico 2022', 'Ipea, Acesso a Oportunidades 2019'
FONTE_IPEA_POP = 'Ipea, Acesso a Oportunidades 2019 (população do Censo 2010)'
MAPS = [
    dict(id='raca-negra', g='raca', ix='Onde vive a população negra', t='Onde vive a população negra paulistana', d='Proporção de pessoas pretas e pardas nos 96 distritos do município de São Paulo, com a Zona Leste em destaque, sobre imagem de satélite em preto e branco.', f=FONTE_IBGE, tags='raca',
         alt='Mapa de São Paulo por distrito sobre satélite em preto e branco, com a proporção de pessoas pretas e pardas em tons de azul vivo. As faixas mais altas, de 50 a 65%, ficam nos extremos leste, sul e norte; a Zona Leste aparece contornada em preto.'),
    dict(id='raca-branca', g='raca', ix='Onde vive a população branca', t='Onde vive a população branca paulistana', d='Proporção de pessoas brancas nos 96 distritos do município de São Paulo, na mesma base, na mesma grade e na mesma escala de seis faixas do mapa da população negra. O azul mais suave só identifica o grupo: cada faixa tem a mesma claridade nos dois mapas.', f=FONTE_IBGE, tags='raca',
         alt='Mapa de São Paulo por distrito sobre satélite em preto e branco, com a proporção de pessoas brancas em tons de azul suave, acinzentado. As faixas mais altas, acima de 80%, cobrem o centro expandido e o vetor sudoeste.'),
]
for k, nome in [('baixa', 'baixa'), ('media', 'média'), ('alta', 'alta')]:
    MAPS.append(dict(id=f'empregos-{k}', g='empregos', ix=f'Empregos de {nome} escolaridade', t=f'Empregos de {nome} escolaridade a uma hora de distância',
        d=f'Vínculos formais de {nome} escolaridade que se alcançam em até 60 minutos de transporte público, por hexágono H3.', f=FONTE_IPEA, tags='mobilidade',
        alt=f'Mapa de São Paulo em grade hexagonal sobre satélite em preto e branco, com os empregos formais de {nome} escolaridade alcançáveis em até 60 minutos de transporte público, em tons de azul concentrados no centro e nos eixos de transporte.'))
for pop in ['negras', 'brancas']:
    for tm in [30, 60, 90]:
        MAPS.append(dict(id=f'acesso-{pop}-{tm}', g='acesso', ix=f'Pessoas {pop} em {tm} min', t=f'Quantas pessoas {pop} chegam aqui em {tm} minutos',
            d=f'Pessoas {pop} que alcançam cada hexágono em até {tm} minutos de transporte público. Mesma escala para pessoas negras e brancas, de até 100 mil a 6,5 milhões: pessoas negras em azul vivo, pessoas brancas em azul suave, com a mesma claridade em cada faixa.', f=FONTE_IPEA_POP, tags='raca mobilidade',
            alt=f'Mapa de São Paulo em grade hexagonal sobre satélite em preto e branco, com a quantidade de pessoas {pop} que chegam a cada hexágono em até {tm} minutos de transporte público, em tons de azul {"vivo" if pop == "negras" else "suave"}.'))
for m in MAPS:
    m.update(ano='2022' if m['g'] == 'raca' else '2019', w=1275, h=1594)
HOME_MAPS = ['raca-negra', 'raca-branca', 'empregos-baixa', 'acesso-negras-90', 'acesso-brancas-90']
HOME_MAPS2 = ['varricao-zl2', 'varricao-zo', 'lu-frequencia', 'lu-raca', 'lu-empregos']
M = {x['id']: x for x in MAPS}

# ───────── Legenda em texto, link, baixar e "como citar" de cada mapa (2026-12-10) 🧭 ─────────
# Faixas e cores lidas das próprias pranchas (amostra do quadradinho da legenda). Mapa novo: acrescente aqui.
_VIVO = ['#112C59', '#1E4A9B', '#316FDC', '#8CB0EB', '#C9D8F8', '#F3F1ED']   # população negra / pessoas negras / empregos
_SUAVE = ['#212F48', '#3B4E77', '#5775A9', '#A0AFD1', '#CFD9E6', '#F3F1ED']  # população branca / pessoas brancas
_ACESSO = ['4 a 6,5 milhões', '2,5 a 4 milhões', '1,5 a 2,5 milhões', '500 mil a 1,5 milhão', '100 a 500 mil', 'até 100 mil']
_PCT = ['mais de 80%', '65 a 80%', '50 a 65%', '35 a 50%', '20 a 35%', 'até 20%']
LEG = {
    'raca-negra': ('Pessoas pretas e pardas no distrito, em %', _PCT, _VIVO),
    'raca-branca': ('Pessoas brancas no distrito, em %', _PCT, _SUAVE),
    'empregos-baixa': ('Empregos formais alcançáveis em até 60 minutos, em milhares',
                       ['379 a 454', '303 a 379', '227 a 303', '151 a 227', '76 a 151', 'até 76'], _VIVO),
    'empregos-media': ('Empregos formais alcançáveis em até 60 minutos, em milhares',
                       ['1.232 a 1.479', '986 a 1.232', '739 a 986', '493 a 739', '246 a 493', 'até 246'], _VIVO),
    'empregos-alta': ('Empregos formais alcançáveis em até 60 minutos, em milhares',
                      ['684 a 820', '547 a 684', '410 a 547', '273 a 410', '137 a 273', 'até 137'], _VIVO),
}
for _pop, _cores in [('negras', _VIVO), ('brancas', _SUAVE)]:
    for _tm in [30, 60, 90]:
        LEG[f'acesso-{_pop}-{_tm}'] = (f'Pessoas {_pop} que chegam ao hexágono em até {_tm} minutos', _ACESSO, _cores)

SITE = 'https://contramapa.github.io/'
ANO_SITE = 2026


def citacao(mid, href):
    """Referência ABNT (NBR 6023) de um mapa do site. A data de acesso entra no clique, pelo site.js. 📚"""
    m = M[mid]
    tipo = 'gráfico' if m.get('g') == 'grafico' else 'mapa'
    return (f'ANJOS, Luiz Felipe dos. {m["t"]}. [S. l.]: contramapa, {ANO_SITE}. 1 {tipo}, color. '
            f'Fonte dos dados: {m["f"]}. Disponível em: {SITE}{href}#{mid}. Acesso em:')


def leg_html(mid):
    if mid not in LEG:
        return ''
    tit, faixas, cores = LEG[mid]
    linhas = ''.join(f'<tr><td><i style="background:{c}" aria-hidden="true"></i>{f}</td></tr>' for f, c in zip(faixas, cores))
    return (f'<details class="mt-d"><summary>Ler o mapa em texto</summary>'
            f'<p>{M[mid]["alt"]}</p>'
            f'<table class="mt-t"><caption>{tit}, da faixa mais alta para a mais baixa</caption><tbody>{linhas}</tbody></table>'
            f'<p class="mute">Fonte: {M[mid]["f"]}.</p></details>')


def map_tools(mid, href):
    """Barra de ferramentas abaixo de cada prancha: copiar link, baixar, como citar, legenda em texto."""
    ref = html.escape(citacao(mid, href))
    return (f'<div class="mt lab" data-mt="{mid}">'
            f'<button type="button" class="mt-b" data-link="{href}#{mid}">Copiar link</button>'
            f'<a class="mt-b" href="img/{mid}.webp" download="contramapa-{mid}.webp">Baixar {"gráfico" if M[mid].get("g") == "grafico" else "mapa"}</a>'
            f'<details class="mt-d"><summary>Como citar</summary><p class="mt-ref" data-ref="{ref}">{ref} <span class="mt-hoje"></span></p>'
            f'<button type="button" class="mt-b" data-copiar>Copiar referência</button></details>'
            f'{leg_html(mid)}<span class="mt-ok" role="status" aria-live="polite"></span></div>')

# ───────── Série 2: limpeza urbana, parte 1 (IC UFABC 2022 a 2023, pedido do Luiz em 2026-12-08) 🧹 ─────────
S2 = 'serie-limpeza-urbana.html'

# Embargo: série ainda não publicada nas redes fica desfocada, com selo, até a data (fonte/embargo.py). ⏳
from embargo import ativo as _emb_ativo, oficina as _of_emb
EMB = {S2: _emb_ativo(S2)}


def emb(href):
    pg, _, ancora = href.partition('#')
    if pg == 'oficinas.html' and ancora:  # oficina "logo mais", sem data (fonte/embargo.py) 🔒
        return _of_emb(ancora)
    return EMB.get(pg)


def emb_cls(href):
    e = emb(href)
    if not e:
        return ''
    return ' emb emb-img' if href.startswith('oficinas.html#') else ' emb'  # oficinas: desfoque só nas imagens


def emb_at(href):
    e = emb(href)
    return f' data-ate="{e[0]}"' if e and e[0] else ''  # sem data: o desfoque só sai num novo build


def selo(href):
    e = emb(href)
    if not e:
        return ''
    # "Logo mais · 15/12 às 19h20" vira duas linhas, para caber inteiro em cartão estreito 📏
    linhas = ''.join(f'<span>{t}</span>' for t in e[1].split(' · '))
    return f'<span class="emb-selo" aria-label="{e[1]}"><i aria-hidden="true"></i><span class="emb-t">{linhas}</span></span>'
FONTE_VARR = 'Prefeitura de São Paulo, SELIMP/AMLURB 2021; CEM 2020'
MAPS2 = [
    dict(id='varricao-zl2', g='mapa', ix='Varrição no recorte da Zona Leste', t='Onde a varrição não chega', f=FONTE_VARR, tags='limpeza',
         d='Frequência de varrição manual por logradouro em São Miguel, Itaim Paulista, Guaianases e Cidade Tiradentes, sobre satélite em preto e branco.',
         alt='Mapa de um recorte da Zona Leste de São Paulo (São Miguel, Itaim Paulista, Guaianases e Cidade Tiradentes) sobre satélite em preto e branco, com as ruas em branco e cinza conforme a frequência de varrição e, em verde, as ruas fora do plano de varrição, mais comuns nas bordas do território.'),
    dict(id='varricao-zo', g='mapa', ix='Varrição na Zona Oeste', t='Na Zona Oeste, quase toda rua é varrida', f=FONTE_VARR, tags='limpeza',
         d='Frequência de varrição manual por logradouro no Butantã, na Lapa e em Pinheiros, com vias expressas e acessos separados das ruas sem varrição.',
         alt='Mapa da Zona Oeste de São Paulo sobre satélite em preto e branco, com quase todas as ruas em branco ou cinza claro e poucas ruas em verde, sem varrição, concentradas em campus e parques.'),
    dict(id='lu-frequencia', g='grafico', ix='Uma rua em cada dez', t='No recorte da Zona Leste, uma rua em cada dez fica sem varrição', f=FONTE_VARR, tags='limpeza',
         d='Extensão de ruas e avenidas por frequência de varrição, em %, sem vias expressas, acessos, viadutos, túneis, pontes e rodovias.',
         alt='Gráfico de barras empilhadas: no recorte da Zona Leste, 26,4% das ruas têm varrição diária, 40,2% bissemanal, 23,2% alternada e 10,2% nenhuma; na Zona Oeste, 28,1% diária, 66,0% bissemanal e 5,9% nenhuma.'),
    dict(id='lu-raca', g='grafico', ix='Raça e varrição', t='Pessoas negras moram perto de mais ruas sem varrição', f='SELIMP/AMLURB 2021; IBGE, Censo 2010, via Ipea', tags='limpeza raca',
         d='Parcela das ruas do entorno de moradia sem varrição, em %, média por grupo racial, por hexágono H3.',
         alt='Gráfico de barras: no recorte da Zona Leste, 10,8% para pessoas negras e 9,2% para brancas; na Zona Oeste, 9,2% e 5,0%; nas duas regiões, 10,4% e 6,8%.'),
    dict(id='lu-empregos', g='grafico', ix='Empregos a 30, 60 e 90 min', t='Do recorte da Zona Leste, o trabalho fica mais longe', f=FONTE_IPEA, tags='limpeza mobilidade',
         d='Empregos acessíveis por transporte público, em média por morador, em 30, 60 e 90 minutos.',
         alt='Gráfico de colunas: em 30 minutos, 18 mil empregos no recorte da Zona Leste contra 148 mil na Zona Oeste; em 60 minutos, 162 mil contra 1,29 milhão; em 90 minutos, 927 mil contra 2,60 milhões.'),
]
for m in MAPS2:
    m.update(ano='2021', w=1275, h=1594, serie='Série 2', href=f'{S2}#{m["id"]}')
    M[m['id']] = m

# Oficinas "logo mais" (fonte/embargo.py): o resumo real fica fora do repositório (oficinas_privado.py,
# na pasta do projeto site-oficinas-originais/). Ao liberar, troque RESUMO_BREVE pelo texto de lá. 🔒
# Texto provisório (pedido do Luiz, 2026-12-10): o nome do adinkra da marca repetido, em cinza claro.
ANANSE = 'Ananse Ntontan'
RESUMO_BREVE = ', '.join([ANANSE] * 6) + '.'
# período, título, código, território, instituição, filtro, resumo, etiquetas, cor, nome curto
OFICINAS = [
    ('2026.2', 'Oficina Chegança e Assembleia de Conceitos Vivos', 'ARQC18', 'FAUFBA, Salvador (BA)', 'Tirocínio docente, UFBA', 'ufba',
     RESUMO_BREVE, ['Co-docência'], 'vermelho', 'Salvador'),
    ('2026.1', 'Oficina Vida Urbana, Transporte e Mobilidade', 'ARQC18', 'Avenida Bonocô e arredores, Salvador (BA)', 'Tirocínio docente, UFBA', 'ufba',
     RESUMO_BREVE, ['Intraurbana', 'Co-docência'], 'laranja', 'Bonocô'),
    ('2023.3', 'Oficina de Planejamento e Governança Metropolitana', 'OPGM', 'Região Metropolitana de Maceió (AL)', 'Graduação, UFABC', 'ufabc',
     RESUMO_BREVE, ['Metropolitana', 'Em equipe'], 'azul', 'Maceió'),
    ('2023.2', 'Oficina de Planejamento Urbano', 'OPU', 'Taboão da Serra (SP)', 'Graduação, UFABC', 'ufabc',
     RESUMO_BREVE, ['Urbana municipal', 'Em equipe'], 'amarelo', 'Taboão'),
    ('2023.1', 'Oficina de Planejamento de Áreas Periurbanas, Interioranas e Rurais', 'OPAPIR', 'Maricá (RJ)', 'Graduação, UFABC', 'ufabc',
     RESUMO_BREVE, ['Periurbana e rural', 'Em equipe'], 'verde', 'Maricá'),
    ('2022.3', 'Oficina de Planejamento Macro e Mesorregional', 'OPMMR', 'Bacia do Tocantins-Araguaia e estado do Tocantins', 'Graduação, UFABC', 'ufabc',
     RESUMO_BREVE, ['Macro e mesorregional', 'Em equipe'], 'roxo', 'Tocantins'),
]


def mimg(mid, pos='50% 50%', big=False, lazy=True):
    """Imagem de mapa com srcset (imagens responsivas, 2026-12-10): o navegador escolhe
    entre -s (480 px), -p (900 px) e o original pelo tamanho na tela. 📐"""
    m = M[mid]
    src = f'img/{mid}.webp' if big else f'img/{mid}-p.webp'
    w, h = (m['w'], m['h']) if big else (900, round(900 * m['h'] / m['w']))
    if big:
        srcset = f'img/{mid}-p.webp 900w, img/{mid}.webp {m["w"]}w'
        sizes = '(max-width: 900px) 92vw, 620px'
    else:
        srcset = f'img/{mid}-s.webp 480w, img/{mid}-p.webp 900w'
        sizes = ('auto, ' if lazy else '') + '(max-width: 760px) 60vw, 420px'
    return (f'<img src="{src}" srcset="{srcset}" sizes="{sizes}" width="{w}" height="{h}" alt="{m["alt"]}"'
            f'{" loading=\"lazy\"" if lazy else ""} style="object-position:{pos}">')


def cmp_html(a, b, label, cap, cid):
    """Comparador deslizante (assets/image-compare.js, adaptado do Bencho, MIT):
    mapa a (população branca) à esquerda, b (população negra) à direita. ↔️"""
    def im(mid, cls):
        m = M[mid]
        return (f'<img class="{cls}" src="img/{mid}-p.webp" srcset="img/{mid}-p.webp 900w, img/{mid}.webp {m["w"]}w" '
                f'sizes="(max-width: 760px) 92vw, 620px" width="900" height="{round(900 * m["h"] / m["w"])}" '
                f'loading="lazy" draggable="false" alt="{m["alt"]}">')
    return f'''<figure class="cmp-fig">
        <div class="cmp" id="{cid}" data-image-compare data-tag-a="população branca" data-tag-b="população negra" role="slider" tabindex="0"
          aria-label="{label}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50" aria-valuetext="50% população branca, 50% população negra" aria-describedby="{cid}-cap">
          <!-- the edit underneath, drifting a little with the line (contramapa: população negra, sem deslocamento) -->
          {im(b, 'cmp-img cmp-after')}
          <!-- the raw shot on top, cut off at the line (contramapa: população branca) -->
          <div class="cmp-before">{im(a, 'cmp-img')}</div>
          <span class="cmp-tag">população branca</span><span class="cmp-tag cmp-right">população negra</span>
          <svg class="cmp-line" aria-hidden="true"><path d=""/></svg>
          <span class="cmp-grip"><span class="cmp-knob"><svg width="16" height="10" viewBox="0 0 16 10" aria-hidden="true"><path d="M5 1 1 5l4 4M11 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span></span>
        </div>
        <figcaption class="lab" id="{cid}-cap"><span>{cap}</span><span>Arraste a linha ou use as setas</span></figcaption></figure>'''


def tile(code, color, sub=''):
    return f'<span class="tile" style="--t:var(--{color})"><b>{code}</b>{f"<small>{sub}</small>" if sub else ""}</span>'


def ms(name, alt):
    return f'<span class="paper"><img src="img/manuscrito/{name}.png" alt="{alt}" loading="lazy"></span>'


# ───────── componente: índice (linhas com imagem que cresce no centro da tela) ─────────
# cor de destaque de cada série: sublinhado, seta e contorno da linha do índice seguem a série, não a página 🎨
COR_SERIE = {'serie-circuito-inferior.html': 'azul', S2: 'verde'}


# data e hora em que cada série saiu (ou vai sair) nas redes: o índice do início põe primeiro o que já saiu,
# do mais recente ao mais antigo, e depois o que ainda vem (pedido do Luiz, 2026-12-13) 🗓️
# série nova: acrescente aqui a data do post (a mesma de POSTS_COR em assets/site.js). Sem data = "logo mais", vai para o fim.
from embargo import EMBARGO as _EMBARGO
PUB = {'serie-circuito-inferior.html': '2026-12-10T19:20:00-03:00',
       **{pg: e[0] for pg, e in _EMBARGO.items() if e[0]}}


def pub(href):
    return PUB.get(href.split('#')[0], '')


def ix_row(n, left, right, name, media, href, tags='', cor=None):
    cor = cor or COR_SERIE.get(href.split('#')[0])
    return (f'<a class="ix-row rv{emb_cls(href)}{f" c-{cor}" if cor else ""}" href="{href}"{emb_at(href)}{f" data-pub=\"{pub(href)}\"" if pub(href) else ""}{f" data-t=\"{tags}\"" if tags else ""}>'
            f'<span class="ix-side"><span class="lab ix-l"><b class="ix-n">{n:02d}</b>{left}</span>'
            f'<span class="ix-name"><span>{name}</span></span><span class="ix-go lab">Abrir →</span></span>'
            f'<span class="ix-m">{media}{selo(href)}</span><span class="lab ix-r">{right}</span></a>')


def album_html(ids):
    """Álbum fluido (ref. "Fluid Album Viewer", Framer University; pedido do Luiz 2026-12-11):
    grade de mapas; ao tocar num, ele cresce e os outros se rearrumam com movimento (FLIP em site.js). 🖼️"""
    out = []
    for i, mid in enumerate(ids, 1):
        m = M[mid]
        href = m.get('href', f'serie-circuito-inferior.html#{mid}')
        out.append(f'<figure class="al-i{emb_cls(href)}" data-t="{m["tags"]}"{emb_at(href)}>'
                   f'<button class="al-b" type="button" aria-expanded="false" aria-label="Abrir no álbum: {m["t"]}">{mimg(mid)}{selo(href)}</button>'
                   f'<figcaption class="al-c"><p class="lab"><b>{i:02d}</b> · {m["ano"]} · {m.get("serie", "Série 1")}</p>'
                   f'<h3>{m["t"]}</h3>{"" if emb(href) else f"<p class=al-d>{m[chr(100)]}</p>"}<p class="lab mute">Fonte: {m["f"]}</p>'
                   f'<p class="al-ac"><a class="pill-a" href="{href}">Ver na série →</a>'
                   f'<button class="al-x lab" type="button">Fechar</button></p></figcaption></figure>')
    return ''.join(out)


def map_rows(start=1, ids=None):
    ms = [M[i] for i in ids] if ids else MAPS
    return ''.join(ix_row(i, f'{m["ano"]} · São Paulo', m.get('serie', 'Série 1'), m['ix'], mimg(m['id'], '40% 40%'), m.get('href', f'serie-circuito-inferior.html#{m["id"]}'), m['tags'])
                   for i, m in enumerate(ms, start))


def of_rows(start=1, tags=True):
    return ''.join(ix_row(i, f'{o[0]} · {o[4].split(",")[-1].strip()}', o[2], o[9], tile(o[2], o[8], o[3]), 'oficinas.html#' + o[2].lower() + o[0].replace('.', ''), o[5] if tags else '', cor=o[8])
                   for i, o in enumerate(OFICINAS, start))




# ───────── índice do início em pilhas de fotos (ref. pin "sky log" do Luiz, 2026-12-13) 🗂️ ─────────
# Cada série é uma linha: rótulo à esquerda e as imagens empilhadas, um pouco giradas, com borda branca e sombra.
# Tocar/clicar abre a série: as imagens saem da pilha e se espalham com legenda; as outras linhas ficam compactas.
# A ordem segue a publicação (PUB), refeita no navegador quando uma data passa (site.js). Sem JS: tudo aberto.
GIRO = (-3, 2.2, -1.4, 3, -2.2, 1.6)


def _dm(iso):
    t = datetime.datetime.fromisoformat(iso)
    return f'{t.day:02d}/{t.month:02d}' + (f' às {t.hour}h{t.minute:02d}' if t > datetime.datetime.now(datetime.timezone.utc) else '')


def lg_grupo(gid, nome, curto, kick, texto, href, itens, cor, data):
    e = emb(href) if href != 'oficinas.html' else ('', 'Logo mais')
    cls = (' emb' if e and href != 'oficinas.html' else '') + (' emb-img' if href == 'oficinas.html' else '')
    lis = ''.join(f'<li class="lg-i" style="--g:{GIRO[i % len(GIRO)]}deg"><a href="{h}" tabindex="-1">'
                  f'<span class="lg-f">{media}</span><span class="lg-cap lab"><b class="ix-n">{0:02d}</b><span>{t}</span></span></a></li>'
                  for i, (h, t, media) in enumerate(itens))
    selo_t = f'<span class="lg-selo lab"><i aria-hidden="true"></i>{e[1]}</span>' if e else ''
    return (f'<article class="lg-g c-{cor}{cls}" id="ix-{gid}" data-curto="{curto}"{f" data-pub=\"{data}\"" if data else ""}'
            f'{f" data-ate=\"{e[0]}\"" if e and e[0] else ""}>'
            f'<button class="lg-h" type="button" aria-expanded="false" aria-controls="lg-s-{gid}">'
            f'<span class="lg-k lab">{kick}</span><span class="lg-t">{nome}</span>'
            f'<span class="lg-n lab">{len(itens):02d} itens</span>{selo_t}</button>'
            f'<ol class="lg-st" id="lg-s-{gid}">{lis}</ol>'
            f'<div class="lg-x"><p class="lg-d">{texto}</p><a class="pill-a" href="{href}">Abrir {"as oficinas" if href == "oficinas.html" else "a série"} →</a></div></article>')


def lg_html():
    s1 = 'serie-circuito-inferior.html'
    grupos = {
        'S1': lg_grupo('s1', 'O circuito inferior da economia urbana da Zona Leste', 'Série 1', f'Série 1 · {_dm(PUB[s1])}',
                       BOOKS[s1]['text'][0], s1,
                       [(M[i].get('href', f'{s1}#{i}'), M[i]['ix'], mimg(i, '40% 40%')) for i in HOME_MAPS], 'azul', PUB[s1]),
        'S2': lg_grupo('s2', 'Onde a varrição não chega', 'Série 2', f'Série 2 · {_dm(PUB[S2])}', BOOKS[S2]['text'][0], S2,
                       [(M[i]['href'], M[i]['ix'], mimg(i, '40% 40%')) for i in HOME_MAPS2], 'verde', PUB[S2]),
        'OF': lg_grupo('of', 'Oficinas de planejamento', 'Oficinas', 'Oficinas · sem data',
                       'Seis oficinas de planejamento territorial, da escala do bairro à da bacia, feitas na graduação na UFABC e no tirocínio docente na UFBA.',
                       'oficinas.html',
                       [('oficinas.html#' + o[2].lower() + o[0].replace('.', ''), o[9], tile(o[2], o[8], o[3])) for o in OFICINAS], 'laranja', ''),
    }
    agora = datetime.datetime.now(datetime.timezone.utc)

    def chave(k):
        d = {'S1': PUB[s1], 'S2': PUB[S2]}.get(k, '')
        if not d:
            return (2, 0)
        t = datetime.datetime.fromisoformat(d)
        return (0, -t.timestamp()) if t <= agora else (1, t.timestamp())
    out = ''.join(grupos[k] for k in sorted(grupos, key=chave))
    n = iter(range(1, 999))
    return _re.sub(r'<b class="ix-n">00</b>', lambda _: f'<b class="ix-n">{next(n):02d}</b>', out)

import re as _re
def osw(t):
    """Troca o primeiro 'o' do título pelo Ananse Ntontan (a letra fica para leitores de tela e para o espaçamento)."""
    # .nw mantém a palavra inteira na mesma linha: o símbolo é inline-block e deixaria "d|os" quebrar no celular
    return _re.sub(r'(\w*?)([oO])(\w*)', r'<span class="nw">\1<span class="o-ns">\2</span>\3</span>', t, count=1)

def head(kick, title, lede, count=None):
    sup = f'<sup>({count:02d})</sup>' if count is not None else ''
    return (f'<section class="phead"><p class="lab kick rv">{kick}</p>'
            f'<h1 class="huge rv"><span class="ovh">{osw(title)}</span>{sup}</h1>'
            f'<p class="lede rv">{lede}</p></section>')



import json
READ = {
    'raca': 'Lado a lado, os dois mapas mostram a cidade dividida: a população branca se concentra no centro expandido e no vetor sudoeste, enquanto as faixas mais altas de população negra ficam nas bordas, no extremo leste, no extremo sul e em parte da zona norte.',
    'empregos': 'Nos três níveis de escolaridade, o que se alcança em uma hora se concentra no centro e nos eixos de metrô e trem. O extremo leste fica nas faixas mais baixas em todos os casos.',
    'acesso': 'Com a mesma escala, a comparação fica direta: em 90 minutos, a faixa mais alta de pessoas brancas cobre todo o centro expandido e avança sobre a Zona Leste, enquanto a de pessoas negras fica restrita a um núcleo estreito.',
}
BOOKS = {}
for i, m in enumerate(MAPS, 1):
    BOOKS[f'serie-circuito-inferior.html#{m["id"]}'] = dict(n=f'{i:02d}', c='azul', kick=f'Série 1 · {m["ano"]} · São Paulo', t=m['t'],
        media=f'<img src="img/{m["id"]}-p.webp" alt="{m["alt"]}">', paper=True, text=[m['d'], READ[m['g']]],
        meta=[('Fonte', m['f']), ('Série', 'Circuito inferior da Zona Leste')], go='Abrir na série')
BOOKS['serie-circuito-inferior.html'] = dict(n='S1', c='azul', kick='Série 1 · 2021 a 2022', t='O circuito inferior da economia urbana da Zona Leste',
    media='<img src="img/raca-negra-p.webp" alt="Mapa da população negra por distrito em São Paulo.">', paper=True,
    text=['Onze mapas sobre como a periferização paulistana marca os usos do território, a partir da teoria dos dois circuitos da economia urbana, de Milton Santos, e das expressões espaciais das relações raciais.'],
    meta=[('Origem', 'Iniciação científica, UFABC'), ('Publicado', 'Instagram, SpatialNode, Substack, Boletim Campineiro de Geografia (2023) e XX ENANPUR (2023)')], go='Abrir a série')
for i, m in enumerate(MAPS2, 1):
    BOOKS[m['href']] = dict(n=f'{i:02d}', c='verde', kick=f'Série 2 · {m["ano"]} · São Paulo', t=m['t'],
        media=f'<img src="img/{m["id"]}-p.webp" alt="{m["alt"]}">', paper=True, text=[m['d']],
        meta=[('Fonte', m['f']), ('Série', 'Limpeza urbana, parte 1')], go='Abrir na série', emb=emb(S2))
BOOKS[S2] = dict(n='S2', c='verde', kick='Série 2 · 2022 a 2023', t='Onde a varrição não chega',
    media='<img src="img/varricao-zl2-p.webp" alt="Mapa da varrição no recorte da Zona Leste.">', paper=True,
    text=['Dois mapas e três gráficos sobre a varrição de ruas em São Paulo, comparando um recorte da Zona Leste com a Zona Oeste, e sobre quem mora perto das ruas sem varrição.'],
    meta=[('Origem', 'Iniciação científica, UFABC'), ('Orientação', 'Thais Tartalha do Nascimento Lombardi')], go='Abrir a série', emb=emb(S2))
for o in OFICINAS:
    BOOKS['oficinas.html#' + o[2].lower() + o[0].replace('.', '')] = dict(n=o[0], c=o[8], kick=f'{o[0]} · {o[4]}', t=o[1],
        media=tile(o[2], o[8], o[3]), paper=False, text=[o[6]], meta=[('Território', o[3]), ('Formato', ', '.join(o[7]))], go='Ver nas oficinas',
        emb=(_of_emb(o[2].lower() + o[0].replace('.', '')) or None) and ('', 'Logo mais', 'img'))
BOOKS_JSON = json.dumps(BOOKS, ensure_ascii=False).replace('</', '<\\/')
# Inscrição: a publicação tem endereço próprio desde 2026-12-14 (contramapa.substack.com). O botão leva à página
# de inscrição. Para trocar por um campo de e-mail que assina direto, ponha o endereço em SUBSTACK_PUB. ✉️
SUBSTACK_PUB = None
SUBSTACK_PERFIL = 'https://contramapa.substack.com/subscribe'


def assine_html():
    if SUBSTACK_PUB:
        acao = (f'<form class="as-f" action="{SUBSTACK_PUB}/api/v1/free?nojs=true" method="post" target="_blank">'
                '<label class="lab" for="as-e">Seu e-mail</label>'
                '<input id="as-e" type="email" name="email" required autocomplete="email" placeholder="nome@exemplo.com">'
                '<button class="pill-a" type="submit">Assinar</button></form>')
    else:
        acao = f'<a class="pill-a" href="{SUBSTACK_PERFIL}">Assinar no Substack</a>'
    return f'''<section class="assine rv" aria-labelledby="as-t">
  <div><p class="lab">Por e-mail</p><h2 id="as-t">Os mapas chegam por e-mail</h2></div>
  <div><p>Cada série vai ganhar um texto mais longo no Substack, com o que não coube no carrossel: o método, as dúvidas, o que o campo mostrou. Já estão lá o do circuito inferior da Zona Leste e o da varrição de ruas.</p>
  <div class="as-a">{acao}<a class="as-rss lab" href="feed.xml">Prefere leitor de feed? Assine o RSS</a></div></div>
</section>'''


BOOK_HTML = f'''<div class="book" id="book" hidden>
  <div class="book-bg" data-close></div>
  <div class="book-obj" role="dialog" aria-modal="true" aria-labelledby="bk-t">
    <div class="bk-page bk-r">
      <p class="lab bk-kick" id="bk-kick"></p><h2 id="bk-t"></h2>
      <div class="bk-text" id="bk-text"></div><dl class="bk-meta" id="bk-meta"></dl>
      <a class="pill-a bk-go" id="bk-go" href="#">Abrir</a>
    </div>
    <div class="bk-cover">
      <div class="bk-front"><span class="lab"><span class="nm">contramapa</span> · livreto</span><i class="ns bk-ns" aria-hidden="true"></i><b id="bk-n"></b><span class="bk-ct" id="bk-ct"></span></div>
      <div class="bk-back bk-page bk-l"><div class="bk-media" id="bk-media"></div><span class="lab bk-fol"><span class="nm">contramapa</span></span></div>
    </div>
  </div>
  <button class="lb-close bk-x" type="button" data-close>Fechar</button>
</div>
<script type="application/json" id="books">{BOOKS_JSON}</script>'''

# Faixa de campo (pedido do Luiz, 2026-12-22): fotos e vídeos de campo de cada série numa faixa só, fundo escuro.
# A caixa cresce até a tela toda e, rolando mais, a mídia do post seguinte entra por cima numa cortina; a do post mais
# recente (PUB) fica por último e é a que sobra na tela. Série nova com campo: acrescente em FILM_L. 🎞️
FILM_L = [
    ('serie-circuito-inferior.html', '<video src="video/campo-zl.mp4" poster="video/campo-zl.webp" muted loop playsinline preload="none" aria-label="Vídeo de campo: plataforma de trem na Zona Leste de São Paulo, com o trem chegando."></video>',
     'a uma hora', 'do centro', 'Campo · Zona Leste de São Paulo'),
    (S2, '<img src="img/campo/garis-salvador.webp" srcset="img/campo/garis-salvador-s.webp 1080w, img/campo/garis-salvador.webp 2160w" sizes="100vw" loading="lazy" alt="Montagem com duas fotos de garis da Limpurb varrendo uma calçada cheia de papel em Salvador, repetidas em grade, em duotone verde.">',
     'onde a varrição', 'não chega', 'Garis da Limpurb · Salvador, BA · Foto: Apollo Gustavo (@_aphotto), direção @apollo_gsc'),
]
FILM_L = sorted((l for l in FILM_L if not emb(l[0])), key=lambda l: PUB.get(l[0], ''))
FILM = ('<section class="film" aria-label="Campo das séries" style="--n:%d">\n  <div class="film-pin">\n    <div class="film-box">%s</div>\n%s\n  </div>\n</section>' % (
    len(FILM_L),
    ''.join(f'<div class="film-l" data-l="{i}">{m}</div>' for i, (_, m, *_r) in enumerate(FILM_L)),
    '\n'.join(f'    <p class="film-w film-w1" data-l="{i}" aria-hidden="true">{a}</p>\n    <p class="film-w film-w2" data-l="{i}" aria-hidden="true">{b}</p>\n    <p class="film-c lab" data-l="{i}">{c}</p>'
              for i, (_, _m, a, b, c) in enumerate(FILM_L))))

# ═════════ Início ═════════
STRIP = [
    ('Raça', mimg('raca-negra', '35% 35%'), 'serie-circuito-inferior.html#raca-negra', 'w2'),
    ('Maceió', tile('OPGM', 'azul'), 'oficinas.html#opgm20233', 'w1'),
    ('Varrição', mimg('varricao-zl2', '40% 45%'), S2 + '#varricao-zl2', 'w2'),
    ('Empregos', mimg('empregos-baixa', '30% 40%'), 'serie-circuito-inferior.html#empregos-baixa', 'w1'),
    ('Caderno', ms('o-que-e-tudo', 'Recorte manuscrito do caderno de campo.'), 'sobre.html', 'w2'),
    ('Quem chega', mimg('acesso-negras-90', '35% 40%'), 'serie-circuito-inferior.html#acesso-negras-90', 'w1'),
    ('Taboão', tile('OPU', 'amarelo'), 'oficinas.html#opu20232', 'w1'),
    ('Raça e varrição', mimg('lu-raca', '50% 50%'), S2 + '#lu-raca', 'w1'),
    ('Zona Leste', mimg('raca-branca', '60% 30%'), 'serie-circuito-inferior.html', 'w1'),
    ('Salvador', tile('ARQC18', 'vermelho'), 'oficinas.html#arqc1820262', 'w1'),
    ('Quem chega', mimg('acesso-brancas-90', '35% 40%'), 'serie-circuito-inferior.html#acesso-brancas-90', 'w1'),
    ('Caderno', ms('componentes', 'Recorte manuscrito sobre os componentes do território.'), 'sobre.html', 'w2'),
    ('Itaquera', '<img src="img/campo/zl-foto-2.webp" alt="Acesso a estação de trem na Zona Leste, em duotone azul." loading="lazy">', 'serie-circuito-inferior.html#campo', 'w2'),
    ('Maricá', tile('OPAPIR', 'verde'), 'oficinas.html#opapir20231', 'w1'),
    ('Zona Oeste', mimg('varricao-zo', '50% 45%'), S2 + '#varricao-zo', 'w1'),
    ('Empregos', mimg('empregos-alta', '30% 40%'), 'serie-circuito-inferior.html#empregos-alta', 'w1'),
    ('Tocantins', tile('OPMMR', 'roxo'), 'oficinas.html#opmmr20223', 'w1'),
]
def post_cor(h, media):
    """Cor do post ligado ao cartão: série 1 azul, série 2 verde, oficina na cor da própria capa;
    o resto (caderno, sobre) fica sem, e o site usa a do post mais recente (--post)."""
    if h.startswith('serie-circuito-inferior'): return 'azul'
    if h.startswith(S2.split('#')[0]): return 'verde'
    m = _re.search(r'--t:var\(--([a-z-]+)\)', media)
    return m.group(1) if m else ''

# Varal (pedido do Luiz, 2026-12-14): a faixa que corria em laço virou um varal de roldana. Cada cartão fica preso por
# pregador(es) na cor do post (dois nos largos), pende do fio e balança com o vento; arrastar, deslizar ou rolar na
# horizontal puxa o varal e as fotos correm pelo fio com inércia (assets/varal.js). Sem JS ou com reduced-motion:
# faixa parada com rolagem lateral. 🧺
def pregadores(c):
    return ''.join(f'<i class="pg pg{k}" aria-hidden="true"></i>' for k in ((1, 2) if c == 'w2' else (0,)))
strip = ''.join(f'<a class="st {c}{emb_cls(h)}" href="{h}"{emb_at(h)} data-name="{n}"{f" data-cor=\"{post_cor(h, media)}\"" if post_cor(h, media) else ""}>{pregadores(c)}<span class="st-c">{media}{selo(h)}</span></a>' for n, media, h, c in STRIP)

# Mostra (pedido do Luiz, 2026-12-12): as imagens vêm sozinhas para a frente, num laço de tempo, sem depender da rolagem.
# Ao fundo ficam em preto e branco e desfocadas; perto da frente ganham cor e nitidez (site.js). Série embargada segue
# desfocada mesmo na frente (.emb). Mais cartões, menores. z = ordem no laço (o JS reparte a profundidade). 🎞️
DEPTH = [  # x(vw), y(vh), largura base (px), conteúdo, link, legenda
    (-26, -14, 200, f'<span class="dc-img">{mimg("raca-negra")}</span>', 'serie-circuito-inferior.html#raca-negra', 'Onde vive a população negra'),
    (22, 16, 180, f'<span class="dc-img">{mimg("varricao-zl2")}</span>', S2 + '#varricao-zl2', 'Onde a varrição não chega'),
    (28, -24, 130, '<span class="dc-type"><small class="lab">Lora · Work Sans · Graphie</small><b>Aa</b></span>', 'sobre.html', 'Sobre o contramapa'),
    (-30, 20, 170, f'<span class="dc-img">{mimg("raca-branca")}</span>', 'serie-circuito-inferior.html#raca-branca', 'Onde vive a população branca'),
    (4, -26, 120, '<span class="dc-pill">Zona Leste</span>', 'serie-circuito-inferior.html', 'Série 1'),
    (34, 4, 170, f'<span class="dc-img">{mimg("empregos-alta")}</span>', 'serie-circuito-inferior.html#empregos-alta', 'Empregos de alta escolaridade'),
    (-8, 24, 120, '<span class="dc-img"><img src="img/campo/zl-foto-1.webp" alt="Placa de ônibus da linha 3766, em duotone azul." loading="lazy"></span>', 'serie-circuito-inferior.html#campo', 'Campo na Zona Leste'),
    (-34, -2, 170, f'<span class="dc-img">{mimg("acesso-negras-30")}</span>', 'serie-circuito-inferior.html#acesso-negras-30', 'Pessoas negras em 30 min'),
    (14, -14, 120, '<span class="dc-pill">Limpeza urbana</span>', S2, 'Série 2'),
    (30, 22, 160, f'<span class="dc-img">{mimg("empregos-baixa")}</span>', 'serie-circuito-inferior.html#empregos-baixa', 'Empregos de baixa escolaridade'),
    (-20, -26, 200, ms('dado-aproximacao', 'Recorte manuscrito: o dado como aproximação.'), 'reflexoes.html', 'Caderno'),
    (-2, 10, 170, f'<span class="dc-img">{mimg("acesso-negras-60")}</span>', 'serie-circuito-inferior.html#acesso-negras-60', 'Pessoas negras em 60 min'),
    (36, -16, 130, f'<span class="dc-sw">{SW}</span>', 'mapas.html', 'Todos os mapas'),
    (-30, 14, 170, f'<span class="dc-img">{mimg("lu-raca")}</span>', S2 + '#lu-raca', 'Raça e varrição'),
    (18, 24, 170, f'<span class="dc-img">{mimg("acesso-brancas-60")}</span>', 'serie-circuito-inferior.html#acesso-brancas-60', 'Pessoas brancas em 60 min'),
    (-14, -18, 120, '<span class="dc-pill dc-pill2">30 · 60 · 90 min</span>', 'serie-circuito-inferior.html#acesso-negras-30', 'Tempo de viagem'),
    (26, -8, 170, f'<span class="dc-img">{mimg("varricao-zo")}</span>', S2 + '#varricao-zo', 'Varrição na Zona Oeste'),
    (-36, 24, 120, '<span class="dc-img"><img src="img/campo/zl-foto-2.webp" alt="Acesso a estação de trem na Zona Leste, em duotone azul." loading="lazy"></span>', 'serie-circuito-inferior.html#campo', 'Campo na Zona Leste'),
    (6, -22, 170, f'<span class="dc-img">{mimg("empregos-media")}</span>', 'serie-circuito-inferior.html#empregos-media', 'Empregos de média escolaridade'),
    (-24, 4, 170, f'<span class="dc-img">{mimg("acesso-negras-90")}</span>', 'serie-circuito-inferior.html#acesso-negras-90', 'Pessoas negras em 90 min'),
    (32, 14, 200, ms('fotos-territorializam', 'Recorte manuscrito: as fotos territorializam.'), 'reflexoes.html', 'Caderno'),
    (-6, -6, 170, f'<span class="dc-img">{mimg("acesso-brancas-90")}</span>', 'serie-circuito-inferior.html#acesso-brancas-90', 'Pessoas brancas em 90 min'),
    (20, -26, 170, f'<span class="dc-img">{mimg("lu-frequencia")}</span>', S2 + '#lu-frequencia', 'Uma rua em cada dez'),
    (-32, -20, 170, f'<span class="dc-img">{mimg("acesso-brancas-30")}</span>', 'serie-circuito-inferior.html#acesso-brancas-30', 'Pessoas brancas em 30 min'),
]
depth = ''.join(f'<a class="dc{emb_cls(h)}" href="{h}"{emb_at(h)} data-i="{i}" style="--x:{x}vw;--y:{y}vh;--w:{w}" aria-label="{cap}">{c}{selo(h)}<span class="dc-cap lab">{cap} →</span></a>' for i, (x, y, w, c, h, cap) in enumerate(DEPTH))

COLAGEM = [  # recorte, cor do duotone, destino, rótulo, altura relativa
    ('caixa', 'azul', 'serie-circuito-inferior.html#campo', 'Caixa-d’água ao entardecer, Zona Leste', 92),
    ('mapa', 'vermelho', 'serie-circuito-inferior.html#raca-negra', 'Mapa da população negra por distrito', 100),
    ('mental', 'amarelo', 'reflexoes.html', 'Caderno: estrutura teórico-metodológica', 78),
    ('placa', 'laranja', 'serie-circuito-inferior.html#campo', 'Placa da linha 3766, COHAB II e Metrô Itaquera', 96),
    ('nota', 'roxo', 'reflexoes.html', 'Caderno: a Zona Leste não é precária por acaso', 70),
    ('estacao', 'verde', 'serie-circuito-inferior.html#campo', 'Acesso à estação, com mural ao fundo', 84),
]
colagem = ''.join(f'<a class="cx rv" href="{h}" style="--ch:{a}%;--c:var(--{c})" aria-label="{t}"><img class="cx-g" src="img/colagem/{k}-g.webp" alt="" loading="eager">'
                  f'<span class="cx-w"><img class="cx-d" src="img/colagem/{k}-d.webp" alt=""></span><span class="cx-cap lab">{t}</span></a>' for k, c, h, t, a in COLAGEM)

ONDE_HOME = onde_html(PUB_S1, 'img/serie1-destaque.webp', 'O que a economia urbana esconde, a Zona Leste expõe',
    'Série 1. Mapas, campo e anotações sobre periferização, economia urbana e relações raciais na Zona Leste de São Paulo. O que fica a uma hora de distância de quem mora ali?',
    serie_href='serie-circuito-inferior.html', hid='novo-t')
# Carrossel de séries no "Onde foi publicado" do início (pedido do Luiz, 2026-12-22): abre no post mais recente (PUB)
# e as setas passam para os antigos. Série nova: acrescente a dupla (página, bloco) em ONDE_L. 🎠
ONDE_L = [('serie-circuito-inferior.html', ONDE_HOME),
          (S2, onde_html(PUB_S2, 'img/og/serie-limpeza-urbana.jpg', 'Onde a varrição não chega',
              'Série 2. Mapas e gráficos sobre a varrição de ruas num recorte da Zona Leste e na Zona Oeste de São Paulo, cruzada com quem mora em cada rua.',
              serie_href=S2, hid='novo-t2', cor='verde', cards=BENTO_T2))]
ONDE_L = sorted((o for o in ONDE_L if not emb(o[0])), key=lambda o: PUB.get(o[0], ''), reverse=True)
def _oc_nome(h):
    return {'serie-circuito-inferior.html': 'Série 1', S2: 'Série 2'}.get(h, '')
ONDE_HOME = ONDE_L[0][1] if len(ONDE_L) == 1 else (
    '<div class="onde-car" data-oc>\n<div class="oc-track">'
    + ''.join(f'<div class="oc-s{" on" if i == 0 else ""}" data-i="{i}" data-nome="{_oc_nome(h)}"{"" if i == 0 else " inert"}>{b}</div>' for i, (h, b) in enumerate(ONDE_L))
    + '</div>\n<div class="oc-nav" role="group" aria-label="Séries publicadas">'
    '<button class="oc-b" type="button" data-d="-1" aria-label="Post mais recente" disabled>‹ <span>Mais recente</span></button>'
    f'<span class="oc-n lab" aria-live="polite">1 / {len(ONDE_L)} · {_oc_nome(ONDE_L[0][0])}</span>'
    '<button class="oc-b" type="button" data-d="1" aria-label="Post anterior"><span>Anterior</span> ›</button></div>\n</div>')
# ───────── Séries em fila (início): números grandes em linha; o ativo abre ao lado (ref. pin "Evrone Website", Behance, pedido do Luiz 2026-12-11) 🔢 ─────────
# Publicadas primeiro (com link), depois as próximas (NEXT), em cinza e sem link. Série 2 respeita o embargo (fonte/embargo.py). ⏳
def series_fila_html():
    pub = [
        ('serie-circuito-inferior.html', 'azul', 'Série 1 · 2021 a 2022 · UFABC', 'O circuito inferior da economia urbana da Zona Leste',
         BOOKS['serie-circuito-inferior.html']['text'][0], f'{len(MAPS)} mapas · fotos e vídeo de campo'),
        (S2, 'verde', 'Série 2 · 2022 a 2023 · UFABC', 'Onde a varrição não chega', BOOKS[S2]['text'][0], '2 mapas · 3 gráficos'),
    ]
    itens = []
    for i, (h, c, k, t, d, m) in enumerate(pub, 1):
        e = emb(h)
        aviso = (f'<p class="sx-emb lab" data-ate="{e[0]}"><i class="ns" aria-hidden="true"></i>{e[1]}</p>' if e and e[0] else '')
        itens.append(dict(n=i, c=c, k=k, t=t, d=d, m=m, h=h, aviso=aviso))
    for i, t in enumerate(menu_previa.PROXIMAS, len(pub) + 1):
        itens.append(dict(n=i, c=None, k='Em preparação', t=t, d=f'Logo mais · {menu_previa.QUANDO[t]}. A partir do material da graduação.', m='', h=None, aviso=''))
    lis = []
    for it in itens:
        n, c = it['n'], it['c']
        cls = f' c-{c}' if c else ' sx-prox'
        link = (f'<a class="pill-a sx-go" href="{it["h"]}">Abrir a série <span aria-hidden="true">→</span></a>' if it['h'] else '')
        meta = f'<p class="sx-m lab">{it["m"]}</p>' if it['m'] else ''
        lis.append(f'<li class="sx-i{cls}" style="--i:{n - 1}">'
                   f'<button class="sx-n" type="button" id="sx-b{n}" aria-expanded="false" aria-controls="sx-p{n}" aria-label="{n}: {html.escape(it["t"])}">{n}</button>'
                   f'<div class="sx-p" id="sx-p{n}" role="region" aria-labelledby="sx-b{n}"><div class="sx-in">'
                   f'<p class="sx-k lab">{it["k"]}</p><h3 class="sx-t">{it["t"]}</h3><p class="sx-d">{it["d"]}</p>{meta}{it["aviso"]}{link}'
                   f'</div></div></li>')
    return f'''<section class="ix-wrap sx-wrap" aria-labelledby="sx-h">
  <div class="ix-head"><h2 class="huge2 rv" id="sx-h">Séries<sup>({len(pub):02d})</sup></h2><p class="lab rv">Cada pesquisa vira uma série: mapas, fotos de campo e fragmentos de texto. Toque num número para abrir. <a href="series.html">Todas as séries</a></p></div>
  <div class="sx" data-sx><ol class="sx-track">{''.join(lis)}</ol></div>
</section>'''


index = f'''<section class="hero">
  <div class="strip varal" aria-label="Trabalhos, num varal: arraste para os lados"><svg class="vr-fio" aria-hidden="true" preserveAspectRatio="none"><path/></svg><div class="track">{strip}</div></div>
  <div class="colagem">{colagem}</div>
  <h1 class="hero-t" aria-label="contramapa"><span id="hero-t" class="is-base">c<span class="o-ns">o</span>ntramapa</span></h1>
  <div class="hero-f lab">
    <span>Mapas e pensamentos territoriais</span>
    <span><span class="sig">lu(i)z dosanjos</span> · Salvador e São Paulo</span>
    <span class="scroll-cue"><i class="ns ns-spin" aria-hidden="true"></i>Rolar</span>
  </div>
</section>

{ONDE_HOME}

{series_fila_html()}

<section class="depth" aria-label="Mostra de trabalhos">
  <div class="depth-pin">
    <div class="scene">{depth}</div>
    <p class="depth-l"><span>M<span class="o-ns">o</span>stra</span><sup>({len(DEPTH):02d})</sup></p>
    <p class="depth-r lab">Mapas, cadernos e cores do <span class="nm">contramapa</span>.<br>As imagens vêm sozinhas. Toque numa para trazê-la à frente.</p>
  </div>
</section>

{FILM}

<section class="ix-wrap lg-wrap" id="indice">
  <div class="ix-head lg-head"><h2 class="huge2 rv"><button class="lg-volta lab" type="button" hidden>‹ Índice</button><span class="lg-ht">Índice</span><sup>({len(HOME_MAPS2)+len(HOME_MAPS)+len(OFICINAS):02d})</sup></h2><p class="lab rv">Primeiro o que já saiu, do mais recente ao mais antigo. Depois, o que vem logo mais. Toque numa série para abrir.</p></div>
  <div class="lg" data-ordem>{lg_html()}</div>
</section>

<section class="about-strip">
  <p class="lab rv">Quem faz</p>
  <p class="big-quote rv">Planejador territorial, mestrando em Urbanismo na UFBA. Pesquiso desigualdades territoriais, segregação-racialização e racismo ambiental em cidades brasileiras.</p>
  <a class="pill-a rv" href="sobre.html">Linha do tempo</a>
</section>
''' + assine_html() + BOOK_HTML
page('index.html', 'contramapa', 'Página inicial editorial e clara de um site de mapas: varal de miniaturas que balançam ao vento, com um título gigante que muda conforme o item, séries em fila de números grandes que se abrem ao lado, mostra de cartões flutuando em profundidade e índice com imagens que crescem no centro da tela.', 'azul', index, js=('series-fila.js', 'varal.js'), css=('series-fila.css', 'varal.css'))

# ═════════ Mapas ═════════
mapas = head('Arquivo', 'Mapas', 'Todos os mapas publicados, com fonte e ano. Toque num mapa para abrir a série a que ele pertence; ali ele aparece ampliado e com a leitura.', len(MAPS) + 2) + f'''
<section class="ix-wrap">
  <div class="chips" data-for="mlist" data-count="mcount" role="group" aria-label="Filtrar por tema">
    <button type="button" data-f="todos">Todos</button><button type="button" data-f="raca">Relações raciais</button><button type="button" data-f="mobilidade">Mobilidade e acesso</button><button type="button" data-f="limpeza">Limpeza urbana</button>
    <label class="busca"><span class="lab">Buscar</span><input type="search" placeholder="raça, emprego, varrição…" autocomplete="off" aria-label="Buscar mapa pelo nome"></label>
    <span class="lab mute" id="mcount" aria-live="polite"></span>
    <span class="vistas" role="group" aria-label="Ver como"><button type="button" data-vista="lista" aria-pressed="true">Lista</button><button type="button" data-vista="album" aria-pressed="false">Álbum</button></span>
  </div>
  <div id="mlist">
    <div class="ix vista" data-v="lista">{map_rows()}{map_rows(len(MAPS) + 1, [m['id'] for m in MAPS2[:2]])}</div>
    <div class="album vista" data-v="album" hidden>{album_html([m['id'] for m in MAPS] + [m['id'] for m in MAPS2[:2]])}</div>
  </div>
  <p class="note">Quando entrarem mapas de outras pesquisas (TCC, Acre, Itaquera, Taboão da Serra, Maricá, Tocantins, São Vicente), eles aparecem aqui com novos filtros.</p>
</section>'''
page('mapas.html', 'Mapas · contramapa', 'Arquivo de mapas em lista editorial: cada linha tem ano, série e uma miniatura que cresce ao passar pelo centro da tela, com o título grande atravessando a linha. Filtro por tema.', 'vermelho', mapas)

# ═════════ Séries ═════════
NEXT = menu_previa.PROXIMAS  # lista em fonte/menu_previa.py (a prévia do menu também usa)
series = head('Pesquisas', 'Séries', 'Cada pesquisa vira uma série: mapas, fotos de campo, fragmentos de texto e manuscritos reunidos numa página só.', 2) + f'''
<section class="ix-wrap">
  <div class="ix">{ix_row(1, '2021 a 2022 · UFABC', f'{len(MAPS)} mapas', 'Circuito inferior', mimg('raca-negra'), 'serie-circuito-inferior.html')}{ix_row(2, '2022 a 2023 · UFABC', '2 mapas · 3 gráficos', 'Limpeza urbana', mimg('varricao-zl2'), S2)}</div>
  <div class="soon rv"><p class="lab">Em preparação</p><ul>{''.join(f'<li><span class="lab">{n:02d}</span>{t} <span class="lab">· {q}</span></li>' for n, t, q in menu_previa.EM_PREP)}</ul>
  <p class="note">Na ordem do calendário de posts. O número é o da série: as partes 2 voltam às séries já abertas. Datas de janeiro em diante ainda podem mudar.</p></div>
</section>'''
page('series.html', 'Séries · contramapa', 'Lista das séries cartográficas do site em formato de índice editorial, com uma série publicada e a lista das próximas.', 'amarelo', series)

# ═════════ Série 1 ═════════
ONDE_S1 = onde_html(PUB_S1, 'img/serie1-destaque.webp', 'Onde esta série foi publicada',
    'A mesma pesquisa circula em vários lugares: o carrossel no Instagram, que é a origem do post, o artigo no SpatialNode, o ensaio no Substack, o artigo científico e os anais, e as outras redes do contramapa.', hid='onde-s1')
PLATES = [(m['id'], m['t'], {'raca': 'Prancha 1 · Raça', 'empregos': 'Prancha 2 · Empregos', 'acesso': 'Prancha 3 · Quem chega'}[m['g']]) for m in MAPS]
ed = ''.join(f'<figure class="ed-fig" id="{mid}" data-title="{t}" data-k="{k}">'
             f'<div class="plate" tabindex="0" role="button" aria-label="Ampliar: {M[mid]["t"]}" data-src="img/{mid}.webp">{mimg(mid, big=True, lazy=i > 0)}</div>'
             f'<figcaption class="lab"><span>{M[mid]["t"]}</span><span>Fonte: {M[mid]["f"]}</span></figcaption>{map_tools(mid, "serie-circuito-inferior.html")}</figure>'
             for i, (mid, t, k) in enumerate(PLATES))
serie = f'''<section class="phead">
  <p class="lab kick rv">Série 1 · Economia urbana e relações raciais</p>
  <h1 class="huge-s rv"><span class="o-ns">O</span> circuito inferior da economia urbana da Zona Leste</h1>
  <p class="lede rv">Onze mapas sobre como a periferização paulistana marca os usos do território. A leitura parte da teoria dos dois circuitos da economia urbana, de Milton Santos, e das expressões espaciais das relações raciais em São Paulo.</p>
  <dl class="facts rv">
    <div><dt class="lab">Origem</dt><dd>Iniciação científica, UFABC, 2021 a 2022</dd></div>
    <div><dt class="lab">Orientação</dt><dd>Prof. Dr. André Pasti</dd></div>
    <div><dt class="lab">Apresentado</dt><dd>XX ENANPUR, Belém, 2023</dd></div>
    <div><dt class="lab">Publicado</dt><dd>Boletim Campineiro de Geografia, v. 13, n. 2, 2023</dd></div>
  </dl>
</section>

{ONDE_S1}

<section class="ed" aria-label="Pranchas">
  <div class="ed-side ed-l"><div class="ed-stick"><p class="lab" id="ed-k">{PLATES[0][2]}</p><h2 id="ed-t">{PLATES[0][1]}</h2></div></div>
  <div class="ed-col">{ed}</div>
  <div class="ed-side ed-r"><div class="ed-stick"><p class="ed-n"><span id="ed-n">01</span><small>/{len(PLATES):02d}</small></p><p class="lab">Toque numa prancha para ampliar</p></div></div>
</section>

<section class="reads">
  <article class="read-a rv" id="leitura-raca">
    <p class="lab num">Prancha 1</p>
    <h2>Onde vive a população negra paulistana</h2>
    <div class="read-b">
      <p>Os dois mapas usam o mesmo recorte de distritos e a mesma base de satélite. A população branca se concentra no centro expandido e no vetor sudoeste. A população negra é maioria relativa nas bordas: extremo leste, extremo sul e parte da zona norte.</p>
      {cmp_html('raca-branca', 'raca-negra', 'Comparar mapas de raça: população branca à esquerda, população negra à direita', 'Proporção por distrito, Censo 2022 · mesma escala · branca (azul suave) à esquerda, negra (azul vivo) à direita', 'cmp-raca')}
      <p class="read">A Zona Leste aparece dividida: os distritos mais próximos do centro seguem o padrão do centro expandido, enquanto os mais distantes passam de 50% de população negra no Censo de 2022.</p>
      <div class="legend"><span><i style="background:linear-gradient(90deg,#f3f1ee,#c9d8f5,#8eb0ec,#2f6fdb,#1f4a99,#122b5c)"></i>População negra: azul vivo</span><span><i style="background:linear-gradient(90deg,#f3f1ee,#d0d8e6,#9fb0ce,#5675a9,#394f75,#212e46)"></i>População branca: azul suave</span></div>
      <p class="lab mute" style="margin-top:10px">Mesma escala e mesma claridade em cada faixa nos mapas de pessoas brancas e negras: o tom suave só identifica o grupo, não indica valor menor.</p>
    </div>
  </article>
  <article class="read-a rv" id="leitura-empregos">
    <p class="lab num">Prancha 2</p>
    <h2>Os empregos formais ficam a uma hora do centro, não da periferia</h2>
    <div class="read-b">
      <p>Cada hexágono mostra quantos vínculos formais de emprego uma pessoa alcança em até 60 minutos de transporte público, separados por escolaridade exigida.</p>
      <p class="read">Nos três níveis, o que se alcança em uma hora se concentra no centro e nos eixos de metrô e trem. O extremo leste fica nas faixas mais baixas em todos os casos.</p>
      <p class="lab mute">Empregos (em milhares): baixa até 454 · média até 1.479 · alta até 820</p>
    </div>
  </article>
  <article class="read-a rv" id="leitura-acesso">
    <p class="lab num">Prancha 3</p>
    <h2>Quem chega a cada lugar da cidade</h2>
    <div class="read-b">
      <p>Aqui o olhar se inverte: cada hexágono mostra quantas pessoas conseguem chegar até ele em 30, 60 e 90 minutos de transporte público. Arraste a linha para comparar e escolha o tempo de viagem.</p>
      <div class="seg" role="group" aria-label="Tempo de viagem">
        <button type="button" data-tm="30" aria-pressed="false">30 min</button>
        <button type="button" data-tm="60" aria-pressed="false">60 min</button>
        <button type="button" data-tm="90" aria-pressed="true">90 min</button>
      </div>
      {cmp_html('acesso-brancas-90', 'acesso-negras-90', 'Comparar mapas de acesso: pessoas brancas à esquerda, pessoas negras à direita', 'Até 90 minutos · mesma escala, de 100 mil a 6,5 milhões de pessoas · brancas em azul suave, negras em azul vivo · população do Censo 2010', 'cmp-acesso')}
      <p class="read">Na mesma escala, a mancha de pessoas brancas cresce mais rápido: em 90 minutos a faixa mais alta cobre todo o centro expandido e avança sobre a Zona Leste mais próxima do centro.</p>
      <p class="read">Com a mesma escala dos mapas de pessoas brancas, as faixas mais altas de pessoas negras ficam restritas a um núcleo estreito do centro e aos eixos de trilho, mesmo em 90 minutos.</p>
    </div>
  </article>
</section>

<section class="campo stk" id="campo"><!-- sticky avançado (ref. "Advanced Sticky Scroll", Framer University): site.js liga .stk-on 📌 -->
<div class="stk-pin">
  <div class="campo-h"><p class="lab">Campo · Zona Leste</p><h2 class="huge2 rv">Na <span class="nw">plataf<span class="o-ns">o</span>rma</span></h2></div>
  <div class="campo-g">
    <figure class="campo-v rv" id="campo-plataforma"><video src="video/campo-zl.mp4" poster="video/campo-zl.webp" muted loop playsinline preload="none" aria-label="Vídeo de campo em duotone azul: plataforma de trem na Zona Leste de São Paulo, com o trem chegando."></video>
    <figcaption class="lab"><span>Plataforma de trem, Zona Leste</span><span>Vídeo: <span class="sig">lu(i)z dosanjos</span></span></figcaption></figure>
    <figure class="campo-f campo-f1 rv" id="campo-placa"><div class="plate" tabindex="0" role="button" aria-label="Ampliar foto da placa de ônibus" data-src="img/campo/zl-foto-1.webp"><img src="img/campo/zl-foto-1.webp" width="424" height="908" loading="lazy" alt="Foto em duotone azul de uma placa de ponto de ônibus da linha 3766, COHAB II e Metrô Itaquera, com a lista de ruas do itinerário."></div>
    <figcaption class="lab"><span>Linha 3766, COHAB II e Metrô Itaquera</span></figcaption></figure>
    <figure class="campo-f campo-f2 rv" id="campo-estacao"><div class="plate" tabindex="0" role="button" aria-label="Ampliar foto da estação" data-src="img/campo/zl-foto-2.webp"><img src="img/campo/zl-foto-2.webp" width="1210" height="908" loading="lazy" alt="Foto em duotone azul do acesso a uma estação de trem na Zona Leste, com escadas rolantes e um mural com rostos e texto ao fundo."></div>
    <figcaption class="lab"><span>Acesso à estação, com mural ao fundo</span><span>Fotos: <span class="sig">lu(i)z dosanjos</span></span></figcaption></figure>
  </div>
</div>
</section>

<section class="refs">
  <p class="lab">Referências</p>
  <ol>
    <li>ANJOS, Luiz Felipe dos. Aproximações entre periferização, economia urbana e relações raciais no território da Zona Leste de São Paulo. <i>Boletim Campineiro de Geografia</i>, v. 13, n. 2, p. 311 a 327, 2023. <a href="https://doi.org/10.54446/bcg.v13i2.3016">doi.org/10.54446/bcg.v13i2.3016</a></li>
    <li>ANJOS, Luiz Felipe dos. O circuito inferior da economia urbana da Zona Leste: nexos entre periferização e as relações raciais no território paulistano. In: <i>XX ENANPUR</i>, Sessão Temática 12, Belém, 2023. <a href="https://anpur.org.br/wp-content/uploads/2023/10/st12-16.pdf">Texto completo (PDF)</a></li>
    <li>SANTOS, Milton. <i>O espaço dividido: os dois circuitos da economia urbana dos países subdesenvolvidos</i>. Rio de Janeiro: Francisco Alves, 1979.</li>
  </ol>
  <p class="note">Rascunho: os textos de leitura de cada prancha descrevem o que os mapas mostram e ainda serão revistos pelo autor.</p>
</section>''' + assine_html()

page('serie-circuito-inferior.html', 'Circuito inferior, Zona Leste · contramapa', 'Página de série cartográfica em estilo de portfólio editorial: pranchas de mapas empilhadas numa coluna central, com o título da prancha à esquerda e o contador à direita mudando ao rolar, seguidas das leituras, de um comparador e das referências.', 'azul', serie, current='series.html', lb=True, js=('image-compare.js',))

# ═════════ Série 2 · Limpeza urbana, parte 1 ═════════ 🧹
PL2 = [(m['id'], m['t'], {'mapa': 'Prancha 1 · Varrição', 'grafico': 'Prancha 2 · Quem mora ali'}[m['g']]) for m in MAPS2]
ed2 = ''.join(f'<figure class="ed-fig{emb_cls(S2)}" id="{mid}"{emb_at(S2)} data-title="{t}" data-k="{k}">'
              f'<div class="plate" tabindex="0" role="button" aria-label="Ampliar: {M[mid]["t"]}" data-src="img/{mid}.webp">{mimg(mid, big=True, lazy=i > 0)}{selo(S2)}</div>'
              f'<figcaption class="lab"><span>{M[mid]["t"]}</span><span>Fonte: {M[mid]["f"]}</span></figcaption>'
              f'{"" if emb(S2) else map_tools(mid, S2)}</figure>'  # embargo: ferramentas só entram no build depois da estreia 🔒
              for i, (mid, t, k) in enumerate(PL2))
aviso2 = (f'<p class="emb-aviso rv"{emb_at(S2)}><b><i aria-hidden="true"></i>{emb(S2)[1]}</b>'
          '<span>Esta série sai nas redes na data acima. Até lá, mapas, gráficos e leituras ficam desfocados; no horário, a página se abre sozinha.</span></p>') if emb(S2) else ''
ONDE_S2 = onde_html(PUB_S2, 'img/og/serie-limpeza-urbana.jpg', 'Onde esta série foi publicada',
    'O carrossel no Instagram é a origem do post. No Substack, o ensaio traz a leitura completa, com o método e as perguntas para a parte 2.', hid='onde-s2', cor='verde', cards=BENTO_T2) if not emb(S2) else ''
serie2 = f'''<section class="phead">
  <p class="lab kick rv">Série 2 · Dinâmicas sociodemográficas da limpeza urbana · parte 1 de 2</p>
  <h1 class="huge-s rv"><span class="nw"><span class="o-ns">O</span>nde</span> a varrição não chega</h1>
  <p class="lede rv">Em 2021, a Prefeitura de São Paulo definia, rua por rua, quantas vezes cada logradouro seria varrido. Cruzei esse cadastro com quem mora em cada lugar, comparando um recorte da Zona Leste (São Miguel, Itaim Paulista, Guaianases e Cidade Tiradentes) com a Zona Oeste (Butantã, Lapa e Pinheiros).</p>
  <dl class="facts rv">
    <div><dt class="lab">Origem</dt><dd>Iniciação científica, UFABC, 2022 a 2023</dd></div>
    <div><dt class="lab">Orientação</dt><dd>Thais Tartalha do Nascimento Lombardi</dd></div>
    <div><dt class="lab">Apresentado</dt><dd>Resumo expandido, ABEP, 2023</dd></div>
  </dl>
  {aviso2}
</section>

{ONDE_S2}

<section class="ed{emb_cls(S2)}"{emb_at(S2)} aria-label="Pranchas">
  <div class="ed-side ed-l"><div class="ed-stick"><p class="lab" id="ed-k">{PL2[0][2]}</p><h2 id="ed-t">{PL2[0][1]}</h2></div></div>
  <div class="ed-col">{ed2}</div>
  <div class="ed-side ed-r"><div class="ed-stick"><p class="ed-n"><span id="ed-n">01</span><small>/{len(PL2):02d}</small></p>{f'<p class="lab"{emb_at(S2)} data-depois="Toque numa prancha para ampliar">Ampliar fica disponível na estreia</p>' if emb(S2) else '<p class="lab">Toque numa prancha para ampliar</p>'}</div></div>
</section>

<section class="reads{emb_cls(S2)}"{emb_at(S2)}>
  <article class="read-a rv" id="leitura-varricao">
    <p class="lab num">Prancha 1</p>
    <h2>Uma rua em cada dez</h2>
    <div class="read-b">
      <p>Em verde estão as ruas que não constam no plano de varrição da Prefeitura. Sem registro no plano, não há varrição programada. No recorte da Zona Leste são 143 km, 10,2% das ruas varríveis. Na Zona Oeste, 111 km, 5,9%.</p>
      <p class="read">A frequência também muda: na Zona Oeste não existe varrição em dias alternados. No recorte da Zona Leste, são 326 km de ruas varridas assim. Boa parte das ruas sem varrição fica nas bordas do território, longe das avenidas principais.</p>
      <div class="legend"><span><i style="background:var(--verde)"></i>Mesmo verde em todos os mapas e gráficos da série: ruas sem varrição e população negra</span></div>
    </div>
  </article>
  <article class="read-a rv" id="leitura-raca">
    <p class="lab num">Prancha 2</p>
    <h2>A rua sem varrição, o emprego longe e a cor de quem mora ali</h2>
    <div class="read-b">
      <p>O recorte da Zona Leste tem 1,2 milhão de moradores: 52,8% negros, renda média de R$ 468 por pessoa. A Zona Oeste tem 1 milhão: 19,1% negros, R$ 2.667 (IBGE, Censo 2010).</p>
      <p class="read">Na média, quem é negro mora perto de mais ruas sem varrição do que quem é branco, inclusive na Zona Oeste: 9,2% contra 5,0%. E do recorte da Zona Leste se alcançam, em uma hora de transporte público, 162 mil empregos; da Zona Oeste, 1,29 milhão.</p>
      <p class="lab mute">Método: em cada hexágono H3 (cerca de 0,1 km²), a parcela da extensão de ruas sem varrição; média ponderada pela população negra (pretos e pardos) e pela branca</p>
    </div>
  </article>
  <article class="read-a rv" id="pergunta">
    <p class="lab num">A pergunta que fica</p>
    <h2>Por que a rua ficou fora do plano?</h2>
    <div class="read-b">
      <p>Se a rua não está no plano, a vassoura não passa por ela. Por que essas ruas ficaram de fora? E as ruas que nem nome têm?</p>
      <p class="read">A parte 2 leva a análise para a cidade inteira, comparando as regiões e olhando para as ruas sem nome.</p>
    </div>
  </article>
</section>

<section class="refs">
  <p class="lab">Referências e dados</p>
  <ol>
    <li>ANJOS, Luiz Felipe dos. As dinâmicas sociodemográficas e a limpeza urbana no município de São Paulo. Relatório final de iniciação científica, UFABC, 2023. Orientação: Thais Tartalha do Nascimento Lombardi.</li>
    <li>PREFEITURA DE SÃO PAULO. SELIMP/AMLURB. Frequência de varrição manual por logradouro, 2021. Logradouros: Centro de Estudos da Metrópole (CEM), 2020.</li>
    <li>PEREIRA, Rafael H. M. et al. Projeto Acesso a Oportunidades. Brasília: Ipea, 2022 (dados de 2019, com população do Censo 2010).</li>
    <li>HOGAN, Daniel Joseph. Mobilidade populacional, sustentabilidade ambiental e vulnerabilidade social. <i>Revista Brasileira de Estudos de População</i>, v. 22, n. 2, p. 323 a 338, 2005.</li>
    <li>SANTOS, Milton. <i>A natureza do espaço: técnica e tempo, razão e emoção</i>. 4. ed. São Paulo: Edusp, 2006.</li>
    <li>ANJOS, Luiz Felipe dos. Onde a varrição não chega. <i>contramapa</i>, Substack, 21 dez. 2026. <a href="https://contramapa.substack.com/p/onde-a-varricao-nao-chega">Ensaio completo</a></li>
  </ol>
  <p class="note">Sem varrição: rua que não consta no plano de varrição da Prefeitura; sem registro no plano, entende-se que não há varrição programada. Sem vias expressas, acessos, viadutos, túneis, pontes e rodovias, que não recebem varrição manual. Mapas, gráficos e texto: <span class="sig">lu(i)z dosanjos</span>.</p>
</section>''' + assine_html()

page(S2, 'Limpeza urbana, parte 1 · contramapa', 'Página de série cartográfica em estilo de portfólio editorial, na cor verde: dois mapas e três gráficos sobre a varrição de ruas num recorte da Zona Leste e na Zona Oeste de São Paulo, seguidos das leituras, da pergunta que abre a parte 2 e das referências.', 'verde', serie2, current='series.html', lb=True)


# ═════════ Oficinas ═════════

# ───────── galerias das oficinas: (arquivo em img/oficinas/<pasta>/, título, alt, largura, altura) ─────────
# Só oficinas liberadas entram aqui, com os dados reais (copiar de oficinas_privado.py ao liberar). 🔒
OF_GAL = {}
OF_BREVE = {  # oficina: (largura, altura, tipo genérico) de cada item; imagens desfocadas em img/oficinas/breve/<oficina>-NN.webp
    'arqc1820262': [(577, 433, 'Produção da turma'), (577, 433, 'Produção da turma'), (433, 577, 'Produção da turma'), (433, 577, 'Produção da turma'), (433, 577, 'Produção da turma'), (577, 433, 'Produção da turma'), (577, 433, 'Produção da turma'), (577, 433, 'Produção da turma'), (577, 433, 'Produção da turma'), (577, 433, 'Produção da turma'), (577, 433, 'Produção da turma'), (577, 433, 'Produção da turma'), (577, 433, 'Produção da turma'), (577, 433, 'Produção da turma'), (577, 433, 'Produção da turma'), (433, 577, 'Produção da turma')],
    'arqc1820261': [(1242, 1755, 'Roteiro')],
    'opgm20233': [(1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1013, 'Capa'), (1800, 1013, 'Capa')],
    'opu20232': [(1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa')],
    'opapir20231': [(1240, 1755, 'Capa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa')],
    'opmmr20223': [(1800, 1273, 'Mapa'), (1800, 1273, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1272, 'Mapa'), (1800, 1273, 'Mapa'), (1800, 1273, 'Mapa'), (1800, 1273, 'Mapa')],
}


def of_gal(oid):
    """Estante: cada mapa ou documento vira uma lombada que abre mostrando a capa e a ficha."""
    o = next(x for x in OFICINAS if x[2].lower() + x[0].replace('.', '') == oid)
    cor = o[8]
    breve = _of_emb(oid)
    if breve and oid in OF_BREVE:  # logo mais: lombadas de pé, mas só com imagem desfocada e ficha provisória 🔒
        pasta = 'breve'
        items = [(f'{oid}-{n:02d}', ANANSE, ', '.join([ANANSE] * 3) + '.', w, h)
                 for n, (w, h, tp) in enumerate(OF_BREVE[oid], 1)]
        tipos = [tp for w, h, tp in OF_BREVE[oid]]
    elif oid in OF_GAL:
        pasta, items = OF_GAL[oid]
    else:
        return ''
    import random
    r = random.Random(oid)
    books = []
    for n, (f, t, a, w, h) in enumerate(items, 1):
        estilo = ['cor', 'papel', 'img'][(n + len(oid)) % 3]
        bw = r.choice([40, 46, 52, 58, 64])
        bh = r.choice([84, 88, 92, 96, 100])
        tipo = tipos[n - 1] if breve else ('Capa' if f.startswith('capa') else ('Roteiro' if f == 'roteiro' else ('Produção da turma' if pasta == 'cheganca' else 'Mapa')))
        src_p = f'img/oficinas/{pasta}/{f}' + ('' if breve else '-p')  # a versão desfocada tem um arquivo só
        src_g = f'img/oficinas/{pasta}/{f}'
        books.append(
            f'<div class="bk bk-{estilo}" style="--bw:{bw}px;--bh:{bh}%;--c:var(--{cor});--pos:{r.randint(10, 90)}%">'
            f'<button class="bk-sp" type="button" aria-expanded="false" aria-label="Abrir: {html.escape(t)}">'
            f'<span class="bk-tx" style="background-image:url({src_p}.webp)"></span>'
            f'<b class="bk-ti">{html.escape(t)}</b><i class="bk-no">{n:02d}</i></button>'
            f'<div class="bk-op">'
            f'<div class="plate bk-cv" role="button" tabindex="-1" data-src="{src_g}.webp" aria-label="Ampliar: {html.escape(t)}">'
            f'<img src="{src_p}.webp" width="{w}" height="{h}" alt="{html.escape(a)}" loading="lazy"></div>'
            f'<div class="bk-inf"><p class="lab">{o[2]} · {o[0]} · {n:02d}/{len(items):02d}</p><h4>{html.escape(t)}</h4><p>{html.escape(a)}</p>'
            f'<dl><div><dt>Tipo</dt><dd>{tipo}</dd></div><div><dt>Território</dt><dd>{html.escape(o[3])}</dd></div><div><dt>Instituição</dt><dd>{html.escape(o[4])}</dd></div></dl>'
            f'<p class="bk-act"><button type="button" class="pill-a bk-zoom">Ampliar</button><button type="button" class="bk-cl">Fechar</button></p></div></div></div>')
    dica = 'as lombadas abrem desfocadas até a estreia' if breve else 'passe o mouse e clique numa lombada para abrir'
    return (f'<div class="og shelf"><p class="lab og-h">Estante · {len(items):02d} <span class="mute">{dica}</span></p>'
            f'<div class="sh"><div class="sh-row">{"".join(books)}</div></div></div>')

AVISO_OF = ('<p class="emb-aviso rv"><b><i aria-hidden="true"></i>Logo mais</b>'
            '<span>As oficinas saem nas redes ao longo dos próximos posts, ainda sem data. Até lá, a estante fica de pé, '
            'mas as imagens aparecem desfocadas.</span></p>') if any(_of_emb(k) for k in OF_BREVE) else ''
orows = ''.join(
    f'<article class="of rv{emb_cls("oficinas.html#" + o[2].lower() + o[0].replace(".", ""))}" id="{o[2].lower()}{o[0].replace(".", "")}" data-t="{o[5]}">'
    f'<div class="of-tile">{tile(o[2], o[8])}{selo("oficinas.html#" + o[2].lower() + o[0].replace(".", ""))}</div>'
    f'<div class="of-a"><p class="lab">{o[0]} · {o[4]}</p><h3>{o[1]}</h3><p class="mute">{o[3]}</p></div>'
    f'<div class="of-b"><p{" class=ph" if o[6] == RESUMO_BREVE else ""}>{o[6]}</p><p>{"".join(f"<span class=tag>{t}</span>" for t in o[7])}</p></div>'
    f'{of_gal(o[2].lower() + o[0].replace(".", ""))}</article>' for o in OFICINAS)
oficinas = head('Ensino e prática', 'Oficinas', 'Diagnósticos, mapas, policy brief, minuta de plano diretor e materiais pedagógicos. As oficinas da graduação em Planejamento Territorial (UFABC) e as de prática territorial no tirocínio docente (UFBA).', len(OFICINAS)) + f'''
<section class="ix-wrap">
  {AVISO_OF}
  <div class="chips" data-for="olist" data-count="ocount" role="group" aria-label="Filtrar por instituição">
    <button type="button" data-f="todos">Todas</button><button type="button" data-f="ufba">UFBA · tirocínio</button><button type="button" data-f="ufabc">UFABC · graduação</button>
    <span class="lab mute" id="ocount" aria-live="polite"></span>
  </div>
  <div class="ofs" id="olist">{orows}</div>
</section>'''
page('oficinas.html', 'Oficinas · contramapa', 'Lista editorial de oficinas de planejamento territorial e de componentes de ensino, cada uma com um bloco de cor e código, período, território, instituição e resumo, filtrável por instituição.', 'laranja', oficinas, lb=True)

# ═════════ Reflexões ═════════
# Ensaios publicados no Substack, do mais recente ao mais antigo. Ensaio novo: acrescente uma linha no topo
# (data, título, texto, endereço no Substack, id do mapa da miniatura, página da série). ✍️
ENSAIOS = [
    ('21/12/2026', 'Onde a varrição não chega',
     'No plano de varrição da Prefeitura de São Paulo, em 2021, 10,2% das ruas de um recorte da Zona Leste ficavam sem varrição programada. Na Zona Oeste, eram 5,9%. O ensaio pergunta quem mora perto dessas ruas.',
     'https://contramapa.substack.com/p/onde-a-varricao-nao-chega', 'varricao-zl2', S2),
    ('14/12/2026', 'O que a economia urbana esconde, a Zona Leste expõe',
     'Milton Santos chamou de circuito inferior a economia que a cidade faz com pouco capital e muito trabalho. O ensaio parte desse conceito para ler a Zona Leste de São Paulo: a raça de quem mora ali e o tempo que se leva até o emprego.',
     'https://contramapa.substack.com/p/o-que-a-economia-urbana-esconde-a', 'raca-negra', 'serie-circuito-inferior.html'),
]
ens = ''.join(
    f'<article class="of en rv"><a class="en-i" href="{url}" tabindex="-1" aria-hidden="true">{mimg(mid)}</a>'
    f'<div class="of-a"><p class="lab">Ensaio · {quando}</p><h2><a href="{url}">{tit}</a></h2></div>'
    f'<div class="of-b"><p>{txt}</p><p class="en-l"><a class="pill-a" href="{url}">Ler no Substack</a><a class="lab" href="{serie}">Ver os mapas da série</a></p></div></article>'
    for quando, tit, txt, url, mid, serie in ENSAIOS)
reflexoes = head('Ensaios', 'Reflexões', 'Ensaios que acompanham os mapas. Técnicos e autorais ao mesmo tempo: o que o mapa mostra, e o que ele deixa de fora.', len(ENSAIOS)) + f'''
<section class="ix-wrap">
  <div class="soon en-ab rv"><p class="big-quote">Cada série de mapas ganha um ensaio, publicado no Substack.</p>
  <p>É lá que entra o que não coube no carrossel: o método, as dúvidas, o que o campo mostrou. <a href="{SUBSTACK_PERFIL}">Assine para receber os próximos por e-mail</a>.</p></div>
  <div class="ofs ens">{ens}</div>
</section>'''
page('reflexoes.html', 'Reflexões · contramapa', 'Ensaios do contramapa publicados no Substack, um para cada série de mapas, com link para o texto completo e para os mapas da série.', 'roxo', reflexoes)

# ═════════ Sobre (linha do tempo da formação) ═════════
TL = [  # ano (2 dígitos), texto, detalhe, mídia opcional
    ('17', 'Começa o técnico em Edificações', 'ETEC Júlio de Mesquita, de 2017 a 2019.', None),
    ('19', 'Conclui o técnico em Edificações', 'ETEC Júlio de Mesquita.', None),
    ('20', 'Entra na UFABC', 'Bacharelado Interdisciplinar em Ciências e Humanidades e Bacharelado em Planejamento Territorial.', None),
    ('21', 'Iniciação científica sobre o circuito inferior da Zona Leste', 'UFABC, 2021 a 2022, com orientação do Prof. Dr. André Pasti. Origem da Série 1.', mimg('raca-negra')),
    ('23', 'Conclui Ciências e Humanidades', 'UFABC. No mesmo ano, apresenta a pesquisa no XX ENANPUR e publica no Boletim Campineiro de Geografia.', None),
    ('24', 'Conclui Planejamento Territorial', 'UFABC. TCC sobre saneamento e o não-viver da população negra na Macrometrópole Paulista.', mimg('empregos-baixa', '35% 40%')),
    ('26', 'Mestrado em Urbanismo', 'PPGAU, Universidade Federal da Bahia, Salvador, de 2026 a 2028. Tirocínio docente em ARQC18.', tile('UFBA', 'verde', 'PPGAU')),
    ('28', 'Previsão de defesa', 'Dissertação sobre cidades médias paulistas.', None),
]
tl = ''.join(f'<div class="tl-row rv"><p class="tl-y">{y}</p><div class="tl-t"><h3>{t}</h3><p>{d}</p></div>'
             f'{f"<div class=tl-m>{m}</div>" if m else ""}</div>' for y, t, d, m in TL)
sobre = head('Quem faz', 'Luiz Felipe dos Anjos', 'Planejamento territorial, geoprocessamento, estudos territoriais e relações raciais.') + f'''
<section class="bio">
  <div class="bio-a">
    <p>Sou planejador territorial, mestrando em Urbanismo no PPGAU/UFBA, pesquisador associado do Núcleo de Desenvolvimento do Cebrap e cientista de dados do CEDRA (Centro de Estudos e Dados sobre Desigualdades Raciais). Minha trajetória combina pesquisa aplicada, planejamento urbano e territorial e análise de dados espaciais, com passagens pela Prefeitura de São Paulo (SEPLAN e SMUL), pela Arcadis e pelo AdaptaBrasil (INPE/MCTI).</p>
    <p>Pesquiso desigualdades territoriais, segregação-racialização e racismo ambiental em cidades brasileiras, articulando métodos quantitativos (estatística espacial, indicadores, sensoriamento remoto) e qualitativos (análise documental, entrevistas, audiovisual). Baseado em Salvador, Bahia.</p>
  </div>
  <div class="bio-b">
    <div><p class="lab">Filiações</p><p>UFBA · mestrado em Urbanismo, PPGAU<br>Cebrap · pesquisador associado, NuDes<br>CEDRA · cientista de dados</p></div>
    <div><p class="lab">Ferramentas</p><p>QGIS, R, Python, Google Earth Engine, MapBiomas, grade H3, bases do IBGE, RAIS e DataSUS</p></div>
    <div><p class="lab"><span class="nm">contramapa</span> nas redes</p>{redes_html('redes sobre-redes')}</div>
    <div class="links"><a href="https://lattes.cnpq.br/4761078181559718">Lattes</a><a href="https://orcid.org/0009-0000-9254-6120">ORCID</a><a href="https://github.com/lu-i-zfeanjoss">GitHub</a></div>
  </div>
</section>

<section class="tl" aria-label="Linha do tempo da formação">
  <p class="lab tl-k">Formação · linha do tempo</p>
  <div class="tl-grid">
    <div class="tl-c" aria-hidden="true"><span>20</span></div>
    <div class="tl-rows">{tl}</div>
  </div>
</section>

<section class="about-strip">
  <p class="lab rv">Por que contramapa</p>
  <p class="big-quote rv">Um contramapa lê o território pelo avesso do mapa oficial: mostra quem fica de fora, o que não entra na legenda e o que se disputa no chão. A página junta os mapas que produzo em pesquisa com o que fica de fora deles.</p>
</section>'''
page('sobre.html', 'Sobre · contramapa', 'Página de apresentação do autor com biografia, filiações e uma linha do tempo da formação acadêmica em que o século fica fixo e os anos grandes passam ao rolar.', 'verde', sobre)
# ═════════ Feed RSS das séries (2026-12-10) 📡 ═════════
# Só entra série já publicada nas redes: a Série 2 aparece no primeiro build depois da estreia (embargo).
from email.utils import format_datetime
from datetime import datetime, timezone, timedelta
_BRT = timezone(timedelta(hours=-3))
FEED = [
    ('serie-circuito-inferior.html', 'Série 1 · O circuito inferior da economia urbana da Zona Leste', datetime(2026, 12, 10, 19, 20, tzinfo=_BRT),
     'Onze mapas sobre como a periferização paulistana marca os usos do território, com fotos de campo e anotações da pesquisa.', 'img/og/serie-circuito-inferior.jpg'),
    (S2, 'Série 2 · Onde a varrição não chega (parte 1)', datetime(2026, 12, 21, 20, 40, tzinfo=_BRT),
     'O plano de varrição de 2021 cruzado com quem mora em cada rua, num recorte da Zona Leste e na Zona Oeste de São Paulo.', 'img/og/serie-limpeza-urbana.jpg'),
]
_itens = []
for href, tit, quando, desc, img in FEED:
    if emb(href):
        continue
    _itens.append(f'''  <item>
    <title>{html.escape(tit)}</title>
    <link>{SITE}{href}</link>
    <guid isPermaLink="true">{SITE}{href}</guid>
    <pubDate>{format_datetime(quando)}</pubDate>
    <description>{html.escape(desc)}</description>
    <enclosure url="{SITE}{img}" type="image/jpeg" length="{(OUT / img).stat().st_size if (OUT / img).exists() else 0}"/>
  </item>''')
(OUT / 'feed.xml').write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>contramapa</title>
  <link>{SITE}</link>
  <atom:link href="{SITE}feed.xml" rel="self" type="application/rss+xml"/>
  <description>Mapas e pensamentos territoriais de lu(i)z dosanjos.</description>
  <language>pt-BR</language>
{chr(10).join(_itens)}
</channel>
</rss>
''', encoding='utf-8')
print('✅ feed.xml', len(_itens), 'série(s)')
print('🏁 site gerado')
