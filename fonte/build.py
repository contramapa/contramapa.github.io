#!/usr/bin/env python3
"""Gera as páginas do site Territoriar a partir de um molde comum. 🗺️"""
import pathlib, html

OUT = pathlib.Path(__file__).resolve().parent.parent
NAV = [('index.html', 'Início'), ('mapas.html', 'Mapas'), ('series.html', 'Séries'),
       ('oficinas.html', 'Oficinas'), ('reflexoes.html', 'Reflexões'), ('sobre.html', 'Sobre')]
IG = 'https://www.instagram.com/territoriar/'

def page(file, title, search, color, body, current=None, lb=False):
    cur = current or file
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == cur else ""}>{t}</a>' for h, t in NAV)
    dialog = ('<dialog id="lb" aria-label="Mapa ampliado"><div class="lb"><img id="lb-img" src="" alt=""></div>'
              '<button class="lb-close" type="button" id="lb-close">Fechar</button></dialog>') if lb else ''
    doc = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="claude:search" content="{html.escape(search)}">
<meta name="description" content="Territoriar: mapas e pensamentos territoriais de Luiz Felipe dos Anjos.">
<meta name="robots" content="noindex, nofollow, noarchive, noimageindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,500;0,600;1,500&family=Work+Sans:wght@400;500;600&family=Dawning+of+a+New+Day&display=swap" rel="stylesheet">
<!-- Graphie (Adobe Fonts). No site publicado, adicione o domínio ao kit em fonts.adobe.com -->
<link rel="stylesheet" href="https://use.typekit.net/akp1maz.css">
<link rel="stylesheet" href="assets/site.css">
</head>
<body class="c-{color}">
<header class="top"><div class="wrap">
  <a class="brand" href="index.html"><i aria-hidden="true"></i>Territoriar</a>
  <nav class="nav" aria-label="Seções">{nav}</nav>
</div></header>
<main>
{body}
</main>
<footer class="band"><div class="wrap">
  <span>Territoriar · mapas e pensamentos territoriais de Luiz Felipe dos Anjos</span>
  <span class="sw" aria-hidden="true"><i style="background:var(--azul)"></i><i style="background:var(--vermelho)"></i><i style="background:var(--amarelo)"></i><i style="background:var(--laranja)"></i><i style="background:var(--roxo)"></i><i style="background:var(--verde)"></i></span>
  <a href="{IG}">@territoriar no Instagram</a>
</div></footer>
{dialog}
<script src="assets/site.js"></script>
</body>
</html>
'''
    for t in ['Mapas', 'Séries', 'Oficinas e disciplinas', 'Reflexões']:
        doc = doc.replace(f'<h1>{t}</h1>', f'<h1><span class="ovh">{t}</span></h1>')
    for c in ['card', 'row', 'sec', 'empty', 'cal']:
        doc = doc.replace(f'class="{c}"', f'class="{c} reveal"')
    (OUT / file).write_text(doc, encoding='utf-8')
    print('✅', file)

MAPS = [
    dict(id='raca-distritos', t='População branca e negra por distrito', d='Proporção de população branca e negra (pretos e pardos) nos 96 distritos do município de São Paulo.', f='IBGE, Censo 2010', ano='2022', tags='raca sp', w=2400, h=1697,
         alt='Dois mapas do município de São Paulo por distrito. À esquerda, em azul, a proporção de população branca, mais alta no centro expandido e no sudoeste. À direita, em vermelho, a proporção de população negra, mais alta nos extremos leste, sul e norte.'),
    dict(id='empregos-60min', t='Empregos alcançáveis em 60 minutos', d='Vínculos formais de baixa, média e alta escolaridade que se alcançam em até uma hora de transporte público, em grade hexagonal.', f='Ipea, Acesso a Oportunidades 2019', ano='2022', tags='mobilidade sp', w=2400, h=2057,
         alt='Três mapas de São Paulo em grade hexagonal com empregos de baixa, média e alta escolaridade acessíveis em até 60 minutos de transporte público. As cores fortes aparecem só no centro e ao longo dos eixos de transporte.'),
    dict(id='acesso-negras', t='Quem chega: pessoas negras', d='Quantas pessoas negras alcançam cada hexágono em 30, 60 e 90 minutos de transporte público.', f='Ipea, Acesso a Oportunidades 2019', ano='2022', tags='raca mobilidade sp', w=2400, h=2057,
         alt='Três mapas de São Paulo em grade hexagonal, em tons de vermelho, com a quantidade de pessoas negras que chegam a cada hexágono em 30, 60 e 90 minutos de transporte público.'),
    dict(id='acesso-brancas', t='Quem chega: pessoas brancas', d='Quantas pessoas brancas alcançam cada hexágono em 30, 60 e 90 minutos de transporte público.', f='Ipea, Acesso a Oportunidades 2019', ano='2022', tags='raca mobilidade sp', w=2400, h=2057,
         alt='Três mapas de São Paulo em grade hexagonal, em tons de azul, com a quantidade de pessoas brancas que chegam a cada hexágono em 30, 60 e 90 minutos de transporte público.'),
]

OFICINAS = [
    ('2026.2', 'Oficina Chegança e Assembleia de Conceitos Vivos', 'ARQC18', 'FAUFBA, Salvador (BA)', 'Tirocínio docente, UFBA', 'ufba',
     'Oficina de abertura do componente ARQC18 no semestre 2026.2, seguida da assembleia de conceitos vivos, com registro fotográfico das produções das turmas.', ['Co-docência']),
    ('2026.1', 'Oficina Vida Urbana, Transporte e Mobilidade', 'ARQC18', 'Avenida Bonocô e arredores, Salvador (BA)', 'Tirocínio docente, UFBA', 'ufba',
     'Oficina de campo imersiva e sensorial, em parceria com o Observatório de Mobilidade (ObMob). O deslocamento é a ferramenta analítica para debater desintegração intermodal, desigualdades de gênero, raça e classe no transporte, tarifa zero e os impactos de obras em áreas racializadas, com destaque para o Subúrbio Ferroviário.', ['Intraurbana', 'Co-docência']),
    ('2023.3', 'Oficina de Planejamento e Governança Metropolitana', 'OPGM', 'Região Metropolitana de Maceió (AL)', 'Graduação, UFABC', 'ufabc',
     'Diagnóstico da Região Metropolitana de Maceió nas dimensões jurídico-institucional, sociodemográfica, econômica e ambiental, com o caso Braskem, as funções públicas de interesse comum e cenário tendencial. Inclui matriz de projetos e resumo executivo.', ['Metropolitana', 'Em equipe']),
    ('2023.2', 'Oficina de Planejamento Urbano', 'OPU', 'Taboão da Serra (SP)', 'Graduação, UFABC', 'ufabc',
     'Diagnóstico e diretrizes para Taboão da Serra, com minuta de Lei do Plano Diretor Participativo, proposta de zoneamento, roteiro de campo e mapas de equipamentos urbanos e de síntese.', ['Urbana municipal', 'Em equipe']),
    ('2023.1', 'Oficina de Planejamento de Áreas Periurbanas, Interioranas e Rurais', 'OPAPIR', 'Maricá (RJ)', 'Graduação, UFABC', 'ufabc',
     'Policy brief “Transformações rurais nas bordas da metrópole: o caso de Maricá (RJ)”. Mudança sociodemográfica, expansão urbana de 1993 a 2023 com imagens Landsat e projeção de uso do solo para 2043.', ['Periurbana e rural', 'Em equipe']),
    ('2022.3', 'Oficina de Planejamento Macro e Mesorregional', 'OPMMR', 'Bacia do Tocantins-Araguaia e estado do Tocantins', 'Graduação, UFABC', 'ufabc',
     'Diagnóstico da dimensão social da bacia, seguido de prognóstico. Série de mapas sobre demografia e migração, IDHM, Gini e Theil, educação, saúde, questão étnico-racial, gênero e conflitos socioambientais, com regionalização e mapa-síntese.', ['Macro e mesorregional', 'Em equipe']),
]

def plate(m, cap=True, lazy=True):
    return (f'<figure style="margin:0"><div class="plate" tabindex="0" role="button" aria-label="Ampliar: {m["t"]}" data-src="img/{m["id"]}.webp">'
            f'<img src="img/{m["id"]}.webp" width="{m["w"]}" height="{m["h"]}"{" loading=\"lazy\"" if lazy else ""} alt="{m["alt"]}">'
            f'<button class="zoom" type="button" tabindex="-1">Ampliar</button></div>'
            + (f'<figcaption class="cap"><b>{m["t"]}</b><span>Fonte: {m["f"]}</span></figcaption>' if cap else '') + '</figure>')

def map_card(m):
    return (f'<a class="card" href="serie-circuito-inferior.html#{m["id"]}" data-t="{m["tags"]}">'
            f'<div class="thumb"><img src="img/{m["id"]}-p.webp" width="900" height="{round(900*m["h"]/m["w"])}" loading="lazy" alt="{m["alt"]}"></div>'
            f'<div class="meta lab"><span>{m["ano"]}</span><span>São Paulo</span></div>'
            f'<h3>{m["t"]}</h3><p>{m["d"]}</p></a>')

exec(open('fonte/mural_index.py',encoding='utf-8').read())

# ───────── Mapas ─────────
mapas = f'''<section class="band cover"><div class="wrap head">
  <div><p class="lab kick">Arquivo</p><h1>Mapas</h1></div>
  <p class="lede">Todos os mapas publicados, com fonte e ano. Toque num mapa para abrir a série a que ele pertence; ali ele aparece ampliado e com a leitura.</p>
</div></section>
<section class="band"><div class="wrap">
  <div class="chips" data-for="mlist" data-count="mcount" role="group" aria-label="Filtrar por tema">
    <button type="button" data-f="todos">Todos</button><button type="button" data-f="raca">Relações raciais</button><button type="button" data-f="mobilidade">Mobilidade e acesso</button>
  </div>
  <p class="lab mute" id="mcount" aria-live="polite"></p>
  <div class="grid3" id="mlist">{''.join(map_card(m) for m in MAPS)}</div>
  <p class="note">Quando entrarem mapas de outras pesquisas (Itaquera, Maricá, Taboão da Serra, Tocantins), eles aparecem aqui com novos filtros.</p>
</div></section>'''
page('mapas.html', 'Mapas · Territoriar', 'Arquivo de mapas temáticos em grade de cartões, com filtro por tema. Cada cartão mostra a miniatura do mapa, o ano, a fonte e uma descrição curta. Lembra o índice de um atlas.', 'vermelho', mapas)

# ───────── Séries ─────────
series = f'''<section class="band cover"><div class="wrap head">
  <div><p class="lab kick">Pesquisas</p><h1>Séries</h1></div>
  <p class="lede">Cada pesquisa vira uma série: mapas, fotos de campo, fragmentos de texto e manuscritos reunidos numa página só.</p>
</div></section>
<section class="band"><div class="wrap">
  <div class="rows">
    <a class="row" href="serie-circuito-inferior.html" style="text-decoration:none;grid-template-columns:7em minmax(0,1fr) minmax(0,1.2fr)">
      <span class="when">Série 1</span>
      <div><h3>O circuito inferior da economia urbana da Zona Leste</h3><p class="mute">Periferização, economia urbana e relações raciais em São Paulo.</p><span class="pill">4 mapas</span><span class="pill">2021 a 2022</span><span class="pill">UFABC</span></div>
      <img src="img/raca-distritos-p.webp" width="900" height="636" alt="Miniatura dos mapas de população branca e negra por distrito em São Paulo." loading="lazy" style="border:1px solid var(--line);background:#fff">
    </a>
  </div>
  <div class="empty" style="margin-top:28px">
    <p class="lab num" style="margin:0">Próximas séries (em preparação)</p>
    <p style="margin:0">De Itaquera à cidade · Maricá nas bordas da metrópole · Taboão da Serra · Bacia do Tocantins-Araguaia · TCC: saneamento e racismo ambiental na Macrometrópole Paulista</p>
    <p class="mute" style="margin:0;font-size:14px">Lista provisória, a partir do material da graduação. A ordem ainda será decidida.</p>
  </div>
</div></section>'''
page('series.html', 'Séries · Territoriar', 'Lista das séries cartográficas do site, uma por pesquisa, com miniatura, período e número de mapas, e uma lista de séries em preparação.', 'amarelo', series)

# ───────── Série 1 ─────────
m = {x['id']: x for x in MAPS}
serie = f'''<section class="band cover"><div class="wrap">
  <div class="head" style="margin-bottom:28px">
    <div><p class="lab kick">Série 1 · Economia urbana e relações raciais</p><h1>O circuito inferior da economia urbana da Zona Leste</h1></div>
    <p class="lede">Quatro mapas sobre como a periferização paulistana marca os usos do território. A leitura parte da teoria dos dois circuitos da economia urbana, de Milton Santos, e das expressões espaciais das relações raciais em São Paulo.</p>
  </div>
  <div id="raca-distritos">{plate(m['raca-distritos'], lazy=False)}</div>
  <dl class="facts">
    <div><dt>Origem</dt><dd>Iniciação científica, UFABC, 2021 a 2022</dd></div>
    <div><dt>Orientação</dt><dd>Prof. Dr. André Pasti</dd></div>
    <div><dt>Apresentado</dt><dd>XX ENANPUR, Belém, 2023</dd></div>
    <div><dt>Publicado</dt><dd>Boletim Campineiro de Geografia, v. 13, n. 2, 2023</dd></div>
  </dl>
</div></section>

<section class="band" style="padding-block:0"><div class="wrap">
  <article class="sec">
    <div class="txt">
      <p class="num">Prancha 1 · Mapa 2 do artigo</p>
      <h2 style="margin-bottom:16px">Onde vive a população negra paulistana</h2>
      <p>Os dois mapas usam o mesmo recorte de distritos lado a lado. A população branca se concentra no centro expandido e no vetor sudoeste. A população negra é maioria relativa nas bordas: extremo leste, extremo sul e parte da zona norte.</p>
      <p class="read">A Zona Leste aparece dividida: os distritos mais próximos do centro seguem o padrão do centro expandido, enquanto os mais distantes concentram de 40% a 60% de população negra.</p>
    </div>
    <div class="legend" aria-label="Legenda">
      <h3>Como ler</h3>
      <span><i style="background:linear-gradient(90deg,#deebf7,#08306b)"></i>População branca: de 0 a 35% até 65 a 91%</span>
      <span><i style="background:linear-gradient(90deg,#fee0d2,#67000d)"></i>População negra (pretos e pardos): de 0 a 10% até 40 a 60%</span>
      <p class="note">O mapa está no topo da página. Toque nele para ver em tela cheia.</p>
    </div>
  </article>

  <p class="magrow" aria-hidden="true"><span class="mag m1" style="--rot:-3deg">EMPREGO</span><span class="mag m2" style="--rot:2deg">a uma hora</span><span class="mag m5" style="--rot:-1deg">do centro</span></p>
  <article class="sec" id="empregos-60min">
    <div class="txt">
      <p class="num">Prancha 2 · Mapa 3 do artigo</p>
      <h2 style="margin-bottom:16px">Os empregos formais ficam a uma hora do centro, não da periferia</h2>
      <p>Cada hexágono mostra quantos vínculos formais de emprego uma pessoa alcança em até 60 minutos de transporte público, separados por escolaridade exigida.</p>
      <p class="read">Nos três níveis, o que se alcança em uma hora se concentra no centro e nos eixos de metrô e trem. O extremo leste fica nas faixas mais baixas em todos os casos.</p>
      <p class="cap"><span>Empregos (x1000): baixa até 454 · média até 1.479 · alta até 820</span></p>
    </div>
    {plate(m['empregos-60min'])}
  </article>

  <p class="magrow" aria-hidden="true"><span class="mag m4" style="--rot:2deg">quem chega?</span><span class="mag m3" style="--rot:-2deg">30 · 60 · 90 min</span></p>
  <article class="sec" id="acesso-negras">
    <div class="txt" id="acesso-brancas">
      <p class="num">Prancha 3 · Mapas 4 e 5 do artigo</p>
      <h2 style="margin-bottom:16px">Quem chega a cada lugar da cidade</h2>
      <p>Aqui o olhar se inverte: cada hexágono mostra quantas pessoas conseguem chegar até ele em 30, 60 e 90 minutos de transporte público. Alterne para comparar.</p>
      <div class="seg" role="group" aria-label="População">
        <button type="button" data-k="negras" aria-pressed="true">Pessoas negras</button>
        <button type="button" data-k="brancas" aria-pressed="false">Pessoas brancas</button>
      </div>
      <p class="read" id="cmp-read"></p>
      <p class="cap"><span>Fonte: Ipea, Projeto Acesso a Oportunidades, 2019</span></p>
    </div>
    <figure style="margin:0">
      <div class="plate" tabindex="0" role="button" aria-label="Ampliar mapa de acesso" data-src="img/acesso-negras.webp">
        <img id="cmp-img" src="img/acesso-negras.webp" width="2400" height="2057" loading="lazy" alt="">
        <button class="zoom" type="button" tabindex="-1">Ampliar</button>
      </div>
      <figcaption class="cap" id="cmp-cap"></figcaption>
    </figure>
  </article>
</div></section>

<section class="band alt"><div class="wrap">
  <div class="empty">
    <p class="lab num" style="margin:0">Campo · Zona Leste</p>
    <p style="margin:0">Espaço para as fotos e vídeos do trabalho de campo, em colagem sobre a grade dos mapas.</p>
    <p class="mute" style="margin:0;font-size:14px">A pasta campo-zona-leste ainda está vazia. Assim que as fotos entrarem, elas aparecem aqui.</p>
  </div>
</div></section>

<section class="band refs"><div class="wrap">
  <h2 style="margin-bottom:20px">Referências</h2>
  <ol>
    <li>ANJOS, Luiz Felipe dos. Aproximações entre periferização, economia urbana e relações raciais no território da Zona Leste de São Paulo. <i>Boletim Campineiro de Geografia</i>, v. 13, n. 2, p. 311 a 327, 2023. <a href="https://doi.org/10.54446/bcg.v13i2.3016">doi.org/10.54446/bcg.v13i2.3016</a></li>
    <li>ANJOS, Luiz Felipe dos. O circuito inferior da economia urbana da Zona Leste: nexos entre periferização e as relações raciais no território paulistano. In: <i>XX ENANPUR</i>, Sessão Temática 12, Belém, 2023. <a href="https://anpur.org.br/wp-content/uploads/2023/10/st12-16.pdf">Texto completo (PDF)</a></li>
    <li>SANTOS, Milton. <i>O espaço dividido: os dois circuitos da economia urbana dos países subdesenvolvidos</i>. Rio de Janeiro: Francisco Alves, 1979.</li>
  </ol>
  <p class="note">Rascunho: os textos de leitura de cada prancha descrevem o que os mapas mostram e ainda serão revistos pelo autor.</p>
</div></section>'''
page('serie-circuito-inferior.html', 'Circuito inferior, Zona Leste · Territoriar', 'Página de série cartográfica sobre periferização, economia urbana e relações raciais na Zona Leste de São Paulo, com quatro mapas em pranchas brancas, legendas, um comparador entre dois mapas e referências. Lembra uma prancha de atlas.', 'vermelho', serie, current='series.html', lb=True)

# ───────── Oficinas ─────────
rows = ''.join(
    f'<div class="row" data-t="{o[5]}"><span class="when">{o[0]}</span>'
    f'<div><h3>{o[1]}</h3><p class="mute">{o[3]}</p><span class="pill">{o[2]}</span><span class="pill">{o[4]}</span></div>'
    f'<div><p>{o[6]}</p>{"".join(f"<span class=pill>{t}</span>" for t in o[7])}</div></div>' for o in OFICINAS)
oficinas = f'''<section class="band cover"><div class="wrap head">
  <div><p class="lab kick">Ensino e prática</p><h1>Oficinas e disciplinas</h1></div>
  <p class="lede">Diagnósticos, mapas, policy brief, minuta de plano diretor e materiais pedagógicos. As oficinas da graduação em Planejamento Territorial (UFABC) e as de prática territorial no tirocínio docente (UFBA).</p>
</div></section>
<section class="band"><div class="wrap">
  <div class="chips" data-for="olist" data-count="ocount" role="group" aria-label="Filtrar por instituição">
    <button type="button" data-f="todos">Todas</button><button type="button" data-f="ufba">UFBA · tirocínio</button><button type="button" data-f="ufabc">UFABC · graduação</button>
  </div>
  <p class="lab mute" id="ocount" aria-live="polite"></p>
  <div class="rows" id="olist">{rows}</div>
</div></section>'''
page('oficinas.html', 'Oficinas · Territoriar', 'Lista de oficinas de planejamento territorial e de componentes de ensino, com período, território, instituição e resumo, filtrável por instituição. Lembra um currículo de ensino ou um catálogo de projetos.', 'laranja', oficinas)

# ───────── Reflexões ─────────
reflexoes = f'''<section class="band cover"><div class="wrap head">
  <div><p class="lab kick">Ensaios</p><h1>Reflexões</h1></div>
  <p class="lede">Textos curtos que acompanham os mapas. Técnicos e autorais ao mesmo tempo: o que o mapa mostra, e o que ele deixa de fora.</p>
</div></section>
<section class="band"><div class="wrap">
  <div class="empty">
    <p class="lab num" style="margin:0">Primeiro ensaio em breve</p>
    <h3>Os textos saem primeiro no Instagram, às quintas, 19h20, e ficam arquivados aqui.</h3>
    <p class="mute" style="margin:0">Enquanto isso, acompanhe em <a href="{IG}">@territoriar</a>.</p>
  </div>
  <h2 style="margin:48px 0 18px;font-size:24px">Como cada ensaio vai aparecer</h2>
  <div class="cal">
    <div><p class="lab num">Mapa</p><p>A prancha principal, com fonte e legenda.</p></div>
    <div><p class="lab num">Texto</p><p>Um ensaio curto, de leitura em cinco minutos.</p></div>
    <div><p class="lab num">Campo</p><p>Fotos, vídeo ou páginas do caderno de campo.</p></div>
    <div><p class="lab num">Série</p><p>Link para a pesquisa completa de onde o mapa veio.</p></div>
  </div>
</div></section>'''
page('reflexoes.html', 'Reflexões · Territoriar', 'Seção de ensaios curtos que acompanham os mapas, ainda sem textos publicados, com um aviso do primeiro ensaio e o formato de cada publicação.', 'roxo', reflexoes)

# ───────── Sobre ─────────
sobre = f'''<section class="band cover"><div class="wrap head">
  <div><p class="lab kick">Quem faz</p><h1>Luiz Felipe dos Anjos</h1></div>
  <p class="lede">Planejamento territorial, geoprocessamento, estudos territoriais e relações raciais.</p>
</div></section>
<section class="band"><div class="wrap cols">
  <div>
    <p>Sou planejador territorial, mestrando em Urbanismo no PPGAU/UFBA, pesquisador associado do Núcleo de Desenvolvimento do Cebrap e cientista de dados do CEDRA (Centro de Estudos e Dados sobre Desigualdades Raciais). Minha trajetória combina pesquisa aplicada, planejamento urbano e territorial e análise de dados espaciais, com passagens pela Prefeitura de São Paulo (SEPLAN e SMUL), pela Arcadis e pelo AdaptaBrasil (INPE/MCTI).</p>
    <p>Pesquiso desigualdades territoriais, segregação-racialização e racismo ambiental em cidades brasileiras. Do TCC sobre saneamento e o não-viver da população negra na Macrometrópole Paulista à dissertação sobre cidades médias paulistas, trabalho na articulação entre métodos quantitativos (estatística espacial, indicadores, sensoriamento remoto) e qualitativos (análise documental, entrevistas, audiovisual).</p>
    <p>Bacharel em Planejamento Territorial e em Ciências e Humanidades pela UFABC. Baseado em Salvador, Bahia.</p>
    <h2 style="margin:36px 0 14px;font-size:24px">Por que Territoriar</h2>
    <p>Territoriar é tratar o território como ação: algo que se faz, se disputa e se desfaz. A página junta os mapas que produzo em pesquisa com o que fica de fora deles.</p>
    <p class="note">Texto “Por que Territoriar” é uma proposta minha, para você reescrever.</p>
    <div class="links" style="margin-top:28px">
      <a href="{IG}">Instagram</a><a href="https://lattes.cnpq.br/4761078181559718">Lattes</a><a href="https://orcid.org/0009-0000-9254-6120">ORCID</a><a href="https://github.com/lu-i-zfeanjoss">GitHub</a>
    </div>
  </div>
  <div class="side">
    <div><p class="lab num">Filiações</p><p><b>UFBA</b> · mestrado em Urbanismo, PPGAU (2026 a 2028)<br><b>Cebrap</b> · pesquisador associado, NuDes<br><b>CEDRA</b> · cientista de dados</p></div>
    <div><p class="lab num">Especialidades</p><p>Geoprocessamento e análise espacial · Planejamento territorial · Métodos quantitativos e qualitativos · Desigualdades raciais, segregação e racismo ambiental</p></div>
    <div><p class="lab num">Ferramentas</p><p>QGIS, R, Python, Google Earth Engine, MapBiomas, grade H3, bases do IBGE, RAIS e DataSUS</p></div>
  </div>
</div></section>'''
page('sobre.html', 'Sobre · Territoriar', 'Página de apresentação do autor de um site de mapas: biografia, filiações, especialidades, ferramentas e links para perfis acadêmicos e redes.', 'verde', sobre)
print('🏁 site gerado')
