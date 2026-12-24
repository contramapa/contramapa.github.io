/* cor do post mais recente (pedido do Luiz, 2026-12-10): o destaque dos cartões ao passar o mouse usa essa cor.
   Troca sozinha no horário de cada post, sem novo deploy. Para um post novo, acrescente [data e hora, cor]. 🎨 */
const POSTS_COR = [
  ['2026-12-10T19:20:00-03:00', 'azul'],          // circuito inferior
  ['2026-12-21T19:00:00-03:00', 'verde'],         // limpeza urbana, parte 1 (adiada pelo Luiz para 21/12 19h)
  ['2026-12-29T19:20:00-03:00', 'amarelo'],       // HCU, Da Cohab 2 à "cidade" (Luiz, 24/12; antes 28/01)
  ['2027-01-07T19:20:00-03:00', 'vermelho'],      // TCC, post único (começo de janeiro; dia sugerido)
  ['2027-01-14T19:20:00-03:00', 'amarelo-verde'], // limpeza urbana, parte 2 (dia sugerido)
  ['2027-01-28T19:20:00-03:00', 'laranja'],       // Bacia do Tocantins-Araguaia, OPMMR (dia sugerido; antes 07/01)
];
{
  const pinta = () => {
    const agora = Date.now();
    const atual = POSTS_COR.filter(([d]) => Date.parse(d) <= agora).pop() || POSTS_COR[0];
    document.documentElement.style.setProperty('--post', `var(--${atual[1]})`);
    // botão "Redes sociais" do cabeçalho também segue a cor do post mais recente (classe c-<cor>, com texto e contraste certos) 🌐
    document.querySelectorAll('[data-rs],[data-pc]').forEach(r => { r.className = r.className.replace(/\bc-[a-z-]+/g, '').trim() + ' c-' + atual[1]; });
    const prox = POSTS_COR.find(([d]) => Date.parse(d) > agora);
    const falta = prox && Date.parse(prox[0]) - agora;
    if (falta && falta < 2147483647) setTimeout(pinta, falta + 500);
  };
  pinta();
}

/* embargo: série ainda não publicada nas redes fica desfocada até data-ate; libera sozinha no horário ⏳ */
/* sem data-ate (oficinas "logo mais", sem data): segue desfocada até um novo build 🔒 */
const embAtivo = el => { if (!el) return false; if (!el.dataset.ate) return el.classList.contains('emb'); const t = Date.parse(el.dataset.ate); return !isNaN(t) && Date.now() < t; };
{
  document.querySelectorAll('[data-ate]').forEach(el => {
    const t = Date.parse(el.dataset.ate); if (isNaN(t)) return;
    const libera = () => {
      if (el.classList.contains('emb-aviso')) { el.remove(); return; }
      if (el.dataset.depois) { el.textContent = el.dataset.depois; return; }
      el.classList.remove('emb'); el.querySelectorAll('.emb-selo, .lg-selo').forEach(s => s.remove());
    };
    const falta = t - Date.now();
    if (falta <= 0) libera(); else if (falta < 2147483647) setTimeout(libera, falta + 500);
  });
}

/* índice do início em ordem de publicação: o que já saiu vem primeiro (mais recente no topo),
   depois o que ainda vem (mais próximo primeiro) e por fim o que não tem data. Refaz a ordem quando uma data passa. 🗓️ */
{
  const ix = document.querySelector('[data-ordem]');
  if (ix) {
    const ordena = () => {
      const agora = Date.now();
      const linhas = [...ix.children];
      const chave = r => {
        const t = Date.parse(r.dataset.pub || '');
        if (isNaN(t)) return [2, 0];
        return t <= agora ? [0, -t] : [1, t];
      };
      const ks = new Map(linhas.map((r, i) => [r, [...chave(r), i]]));
      linhas.sort((a, b) => { const x = ks.get(a), y = ks.get(b); return x[0] - y[0] || x[1] - y[1] || x[2] - y[2]; });
      linhas.forEach((r, i) => { ix.appendChild(r); r.classList.toggle('lg-1', i === 0); });
      ix.querySelectorAll('.ix-n').forEach((n, i) => { n.textContent = String(i + 1).padStart(2, '0'); });
      const prox = linhas.map(r => Date.parse(r.dataset.pub || '')).filter(t => t > agora).sort((a, b) => a - b)[0];
      if (prox && prox - agora < 2147483647) setTimeout(ordena, prox - agora + 1000);
    };
    ordena();
  }
}

/* índice em pilhas (ref. pin "sky log", pedido do Luiz 2026-12-13): tocar numa série tira as imagens da pilha
   e espalha com legenda; as outras séries ficam compactas. Movimento FLIP; sem movimento com reduced-motion. 🗂️ */
{
  const lg = document.querySelector('.lg');
  if (lg) {
    const calmo = matchMedia('(prefers-reduced-motion: reduce)');
    const head = document.querySelector('.lg-head'), ht = head && head.querySelector('.lg-ht'), volta = head && head.querySelector('.lg-volta');
    lg.classList.add('on');
    const flip = muda => {
      const els = [...lg.querySelectorAll('.lg-i, .lg-h, .lg-x')];
      const antes = new Map(els.map(e => [e, e.getBoundingClientRect()]));
      muda();
      if (calmo.matches) return;
      els.forEach((e, i) => {
        const a = antes.get(e), b = e.getBoundingClientRect();
        if (!b.width || !a.width) return;
        const dx = a.left - b.left, dy = a.top - b.top, sx = a.width / b.width, sy = a.height / b.height;
        if (Math.abs(dx) < 1 && Math.abs(dy) < 1 && Math.abs(sx - 1) < .01) return;
        const item = e.classList.contains('lg-i');
        e.animate([{ transformOrigin: '0 0', transform: `translate(${dx}px,${dy}px)${item ? ` scale(${sx},${sy})` : ''}` },
                   { transformOrigin: '0 0', transform: 'none' }],
                  { duration: 620, delay: item ? Math.min(i % 8, 6) * 35 : 0, easing: 'cubic-bezier(.2,.7,.1,1)', fill: 'backwards' });
      });
    };
    const titulo = t => {
      if (!ht) return;
      if (calmo.matches) { ht.textContent = t; return; }
      ht.animate([{ opacity: 1, filter: 'blur(0)' }, { opacity: 0, filter: 'blur(6px)' }], { duration: 160 }).onfinish = () => {
        ht.textContent = t; ht.animate([{ opacity: 0, filter: 'blur(6px)' }, { opacity: 1, filter: 'blur(0)' }], { duration: 260 });
      };
    };
    const abre = (g, rola) => {
      const atual = lg.querySelector('.lg-g.aberto');
      flip(() => {
        lg.querySelectorAll('.lg-g').forEach(x => {
          const on = x === g && x !== atual;
          x.classList.toggle('aberto', on);
          x.querySelector('.lg-h').setAttribute('aria-expanded', on);
          x.querySelectorAll('.lg-i a').forEach(a => { a.tabIndex = on ? 0 : -1; });
        });
        lg.classList.toggle('tem-aberto', !!(g && g !== atual));
      });
      const novo = g && g !== atual ? g : null;
      titulo(novo ? novo.dataset.curto : 'Índice');
      if (volta) volta.hidden = !novo;
      if (novo && rola) {
        const r = novo.getBoundingClientRect();
        if (r.top < 70 || r.top > innerHeight * .5) scrollTo({ top: scrollY + r.top - 110, behavior: calmo.matches ? 'auto' : 'smooth' });
      }
    };
    lg.addEventListener('click', e => {
      const g = e.target.closest('.lg-g'); if (!g) return;
      if (e.target.closest('.lg-h')) { abre(g, true); return; }
      if (!g.classList.contains('aberto') && e.target.closest('.lg-st')) { e.preventDefault(); abre(g, true); }
    });
    if (volta) volta.addEventListener('click', () => abre(null));
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && lg.querySelector('.lg-g.aberto')) abre(null); });
  }
}

{
  /* ampliar mapas em tela cheia */
  const lb = document.getElementById('lb');
  const lbImg = document.getElementById('lb-img');
  const openPlate = p => {
    if (!lb) return;
    const f = p.closest('.emb'); if (f && embAtivo(f)) return; /* desfocada: não amplia */
    lbImg.src = p.dataset.src;
    lbImg.alt = p.querySelector('img').alt;
    try { lb.showModal(); } catch (e) { lb.setAttribute('open', ''); }
  };
  document.querySelectorAll('.plate').forEach(p => {
    p.addEventListener('click', () => openPlate(p));
    p.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openPlate(p); }
    });
  });
  if (lb) {
    document.getElementById('lb-close').addEventListener('click', () => lb.close());
    lb.addEventListener('click', e => { if (e.target === lb) lb.close(); });
  }

  /* filtros por etiqueta: botões com data-f, itens com data-t="a b c" */
  document.querySelectorAll('.chips').forEach(group => {
    const target = document.getElementById(group.dataset.for);
    const btns = [...group.querySelectorAll('button[data-f]')];  /* só os filtros: Lista e Álbum ficam de fora */
    const count = group.dataset.count ? document.getElementById(group.dataset.count) : null;
    /* busca por texto (sem acento, sem maiúscula) e filtro no endereço (?filtro=raca), para mandar o link já filtrado 🔎 */
    const busca = group.querySelector('input[type=search]');
    const norm = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
    let atual = 'todos';
    const apply = f => {
      atual = f;
      const q = busca ? norm(busca.value.trim()) : '';
      let n = 0;
      target.querySelectorAll('[data-t]').forEach(el => {
        const show = (f === 'todos' || el.dataset.t.split(' ').includes(f)) && (!q || norm(el.textContent).includes(q));
        el.hidden = !show; if (show && !el.closest('.vista[hidden]')) n++;  /* conta só a vista visível (lista ou álbum) */
      });
      btns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.f === f)));
      if (count) count.textContent = n === 0 ? 'nada encontrado' : n === 1 ? '1 item' : n + ' itens';
      if (busca) {
        const u = new URL(location.href);
        if (f === 'todos') u.searchParams.delete('filtro'); else u.searchParams.set('filtro', f);
        history.replaceState(null, '', u);
      }
    };
    btns.forEach(b => b.addEventListener('click', () => apply(b.dataset.f)));
    if (busca) busca.addEventListener('input', () => apply(atual));
    const inicial = new URLSearchParams(location.search).get('filtro');
    apply(btns.some(b => b.dataset.f === inicial) ? inicial : 'todos');
  });

  /* comparador deslizante pessoas brancas x negras (página da série):
     a linha vem de assets/image-compare.js; aqui só os botões de tempo ⏱️ */
  const cmpAc = document.getElementById('cmp-acesso');
  if (cmpAc && cmpAc.imageCompare) {
    const cap = document.querySelector('#cmp-acesso-cap span');
    const tms = [...document.querySelectorAll('.seg [data-tm]')];
    const alt = (k, tm) => `Mapa de São Paulo em grade hexagonal com a quantidade de pessoas ${k} que chegam a cada hexágono em até ${tm} minutos de transporte público, em tons de azul.`;
    const img = (k, tm) => ({ src: `img/acesso-${k}-${tm}-p.webp`, srcset: `img/acesso-${k}-${tm}-p.webp 900w, img/acesso-${k}-${tm}.webp 1275w`, alt: alt(k, tm) });
    const show = tm => {
      cmpAc.imageCompare.setImages(img('brancas', tm), img('negras', tm));
      cap.textContent = `Até ${tm} minutos · mesma escala, de 100 mil a 6,5 milhões de pessoas · população do Censo 2010`;
      tms.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.tm === tm)));
    };
    tms.forEach(b => b.addEventListener('click', () => show(b.dataset.tm)));
  }
}

/* ───────── v3: relógio, cabeçalho, entradas ───────── */
{
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clock = document.getElementById('clock');
  if (clock) {
    const f = new Intl.DateTimeFormat('pt-BR', { timeZone: 'America/Bahia', hour: '2-digit', minute: '2-digit', second: '2-digit' });
    const tick = () => { clock.textContent = f.format(new Date()); };
    tick(); setInterval(tick, 1000);
  }
  const top = document.querySelector('.top');
  const onTop = () => top && top.classList.toggle('sc', scrollY > 10);
  addEventListener('scroll', onTop, { passive: true }); onTop();

  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { rootMargin: '0px 0px -8% 0px' });
  document.querySelectorAll('.rv').forEach((el, i) => { el.style.transitionDelay = (i % 4) * 60 + 'ms'; io.observe(el); });

  /* título gigante que muda conforme a miniatura (início) */
  const ht = document.getElementById('hero-t');
  if (ht) {
    const base = ht.textContent; let cur = base, timer;
    /* os nós do nome guardados: ao voltar para contramapa, o Ananse em ASCII volta inteiro, com o canvas e o rastro */
    const baseNodes = [...ht.childNodes];
    const fit = () => {
      const h1 = ht.parentElement; ht.style.fontSize = '';
      const max = h1.clientWidth * .94, w = ht.scrollWidth;
      if (w > max) ht.style.fontSize = (parseFloat(getComputedStyle(h1).fontSize) * max / w) + 'px';
    };
    const BASE_TX = `url(${new URL('img/tx-raca-negra.webp', location.href).href})`;
    const texOf = st => {
      if (st.classList.contains('emb') && embAtivo(st)) return { tx: BASE_TX };
      const img = st.querySelector('img:not(.paper img)');
      const tile = st.querySelector('.tile');
      if (tile) return { tx: `linear-gradient(120deg, ${getComputedStyle(tile).backgroundColor}, ${getComputedStyle(tile).backgroundColor} 55%, #161616)`, tile: true };
      if (img && !st.querySelector('.paper')) {
        const src = img.getAttribute('src');
        const tx = src.includes('img/campo/') ? src : src.replace('img/', 'img/tx-').replace('-p.webp', '.webp');
        return { tx: `url(${new URL(tx, location.href).href})` };
      }
      return { tx: BASE_TX };
    };
    /* o título trocado no hover também tem o Ananse em ASCII, na cor do post do cartão (data-cor);
       só um bloco por vez: o do título anterior é desfeito antes de montar o novo 🔤 */
    let trocado = null;
    const set = (t, tex, cor) => {
      if (t === cur) return; cur = t; clearTimeout(timer);
      ht.classList.add('out');
      timer = setTimeout(() => {
        if (trocado) { trocado.destroy(); trocado = null; }
        if (t === base) ht.replaceChildren(...baseNodes);
        else {
          ht.innerHTML = t.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c])).replace(/[oO]/, m => `<span class="o-ns">${m}</span>`);
          const o = ht.querySelector('.o-ns');
          const pc = `var(--${cor || 'post'})`;
          if (o) o.style.setProperty('--pc', pc);
          if (o && window.ASCIIWake && window.ASCIIWake.ns) trocado = window.ASCIIWake.ns(o, { cor: pc });
        }
        fit();
        const x = tex || { tx: BASE_TX };
        ht.style.setProperty('--tx', x.tx); ht.classList.toggle('tile-tx', !!x.tile); ht.classList.toggle('is-base', t === base);
        ht.classList.remove('out');
      }, reduce ? 0 : 220);
    };
    ht.style.setProperty('--tx', BASE_TX);
    document.querySelectorAll('.st').forEach(st => {
      st.addEventListener('mouseenter', () => set(st.dataset.name, texOf(st), st.dataset.cor));
      st.addEventListener('focus', () => set(st.dataset.name, texOf(st), st.dataset.cor));
    });
    document.querySelector('.strip').addEventListener('mouseleave', () => set(base));
    /* o mapa dentro das letras acompanha o mouse */
    if (!reduce) {
      const hero = document.querySelector('.hero');
      hero.addEventListener('mousemove', e => {
        const r = hero.getBoundingClientRect();
        ht.style.setProperty('--bx', (20 + 60 * (e.clientX - r.left) / r.width).toFixed(1) + '%');
        ht.style.setProperty('--by', (15 + 60 * (e.clientY - r.top) / r.height).toFixed(1) + '%');
      });
    }
    addEventListener('resize', fit); document.fonts && document.fonts.ready.then(fit); fit();
  }

  /* mostra em profundidade v2 (pedido do Luiz, 2026-12-12): as imagens vêm sozinhas para a frente, num laço de tempo.
     A rolagem não move a câmera: quem só passa desce a página normalmente. Ao fundo: preto e branco e desfoque;
     perto da frente: cor e nitidez. Série embargada (.emb) segue desfocada pelo CSS da própria imagem. 🎞️
     Pausa fora da tela, com a aba oculta, no hover e com o foco do teclado. Toque ou clique num cartão do fundo
     traz ele à frente; no cartão da frente, abre o link. Movimento reduzido: o CSS mostra tudo parado e colorido. */
  const depth = document.querySelector('.depth');
  if (depth && !reduce) {
    const cards = [...depth.querySelectorAll('.dc')];
    const N = cards.length, GAP = 210, L = N * GAP;          /* um cartão novo a cada GAP px de profundidade */
    const NEAR = 560, FOCUS = 40, SPEED = 95;                /* px por segundo: ~2,2 s entre cartões */
    const items = cards.map((el, i) => ({ el, z0: -i * GAP, last: '' }));
    const wrap = z => { let w = ((z - (NEAR - L)) % L + L) % L; return w + NEAR - L; };  /* z em [NEAR-L, NEAR) */
    let cam = 0, vis = false, hover = false, focus = false, hold = 0, tween = null, prev = 0, raf = 0;
    const front = { el: null };
    const draw = () => {
      let best = null, bd = 1e9;
      for (const c of items) {
        const z = wrap(c.z0 + cam), d = Math.abs(z - FOCUS);
        const t = Math.min(1, d / 1400);                      /* 0 na frente, 1 lá no fundo */
        const blur = Math.min(10, d / 90);
        const gray = Math.min(1, t * 1.6);
        const op = z > NEAR - 260 ? Math.max(0, (NEAR - z) / 260) : (z < NEAR - L + 700 ? Math.max(0, (z - (NEAR - L)) / 700) : 1);
        const css = `${z.toFixed(0)}|${blur.toFixed(1)}|${gray.toFixed(2)}|${op.toFixed(2)}`;
        if (css !== c.last) {
          c.last = css;
          c.el.style.transform = `translateZ(${z.toFixed(0)}px)`;
          c.el.style.filter = `grayscale(${gray.toFixed(2)}) blur(${blur.toFixed(1)}px)`;
          c.el.style.opacity = op.toFixed(2);
          c.el.style.visibility = op <= 0.01 ? 'hidden' : 'visible';
          c.el.style.zIndex = String(Math.round(z + L));
        }
        if (op > .5 && d < bd) { bd = d; best = c; }
      }
      const f = best && bd < GAP * .6 ? best.el : null;
      if (f !== front.el) { front.el && front.el.classList.remove('is-front'); f && f.classList.add('is-front'); front.el = f; }
    };
    const tick = now => {
      raf = 0;
      const dt = Math.min(.05, (now - (prev || now)) / 1000); prev = now;
      if (tween) {
        const k = Math.min(1, (now - tween.t0) / tween.dur), e = 1 - Math.pow(1 - k, 3);
        cam = tween.from + tween.d * e;
        if (k >= 1) { tween = null; hold = now + 3500; }      /* segura o escolhido na frente por um tempo */
      } else if (!hover && !focus && now > hold) cam += SPEED * dt;
      draw();
      if (vis && !document.hidden) raf = requestAnimationFrame(tick);
    };
    const go = () => { if (!raf && vis && !document.hidden) { prev = 0; raf = requestAnimationFrame(tick); } };
    const bring = c => {                                      /* caminho mais curto até o foco, para a frente ou para trás */
      let d = FOCUS - wrap(c.z0 + cam);
      if (d > L / 2) d -= L; if (d < -L / 2) d += L;
      tween = { from: cam, d, t0: performance.now(), dur: Math.min(1400, 500 + Math.abs(d) * .35) };
      go();
    };
    items.forEach(c => {
      c.el.addEventListener('click', e => {
        if (c.el === front.el) return;                        /* cartão da frente: segue o link */
        e.preventDefault(); bring(c);
      });
      c.el.addEventListener('focus', () => { if (!c.el.matches(':focus-visible')) return; focus = true; bring(c); });
      c.el.addEventListener('blur', () => { focus = false; go(); });
    });
    if (matchMedia('(hover: hover)').matches) items.forEach(c => {   /* pausa só com o mouse sobre um cartão */
      c.el.addEventListener('pointerenter', () => { hover = true; });
      c.el.addEventListener('pointerleave', () => { hover = false; go(); });
    });
    new IntersectionObserver(es => { vis = es[0].isIntersecting; go(); }, { rootMargin: '100px 0px' }).observe(depth);
    document.addEventListener('visibilitychange', go);
    draw();
  }

  /* índice: a imagem cresce perto do centro da tela */
  const rows = [...document.querySelectorAll('.ix-row')];
  if (rows.length && !reduce) {
    const run = () => {
      const mid = innerHeight / 2;
      for (const r of rows) {
        const b = r.getBoundingClientRect();
        const d = Math.abs(b.top + b.height / 2 - mid) / (innerHeight * .5);
        r.style.setProperty('--k', Math.max(0, 1 - d * d).toFixed(3));
      }
    };
    addEventListener('scroll', () => requestAnimationFrame(run), { passive: true });
    addEventListener('resize', run); run();
  }

  /* série: título e contador acompanham a prancha do centro */
  const figs = [...document.querySelectorAll('.ed-fig')];
  if (figs.length) {
    const t = document.getElementById('ed-t'), k = document.getElementById('ed-k'), n = document.getElementById('ed-n');
    let on = 0;
    const show = i => {
      if (i === on) return; on = i;
      t.classList.add('out'); k.classList.add('out');
      setTimeout(() => { t.textContent = figs[i].dataset.title; k.textContent = figs[i].dataset.k; n.textContent = String(i + 1).padStart(2, '0'); t.classList.remove('out'); k.classList.remove('out'); }, reduce ? 0 : 200);
    };
    const fo = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) show(figs.indexOf(e.target)); }), { rootMargin: '-45% 0px -45% 0px' });
    figs.forEach(f => fo.observe(f));
  }

  /* linha do tempo: ano em destaque ao passar pelo centro */
  const tls = document.querySelectorAll('.tl-row');
  if (tls.length) {
    const to = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle('on', e.isIntersecting)), { rootMargin: '-49% 0px -49% 0px' });
    tls.forEach(r => to.observe(r));
  }
}

/* vídeo de campo: a caixa cresce até a tela toda e as palavras deslizam */
{
  /* vale para cada faixa .film da página (vídeo do trem e foto dos garis) */
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) document.querySelectorAll('.film').forEach(film => {
    const box = film.querySelector('.film-box');
    const faixaUnica = matchMedia('(max-width: 900px)');
    const ls = [...film.querySelectorAll('.film-l')], n = ls.length;
    /* 1ª parte da rolagem: a caixa cresce; depois, cada mídia seguinte abre por cima (a mais recente fica) */
    const run = () => {
      const r = film.getBoundingClientRect();
      /* no celular a faixa tem uma tela só e mostra a mídia mais recente: o avanço vem da entrada na tela,
         e as palavras e o crédito são sempre os dessa mídia */
      const uma = faixaUnica.matches;
      const q = Math.min(1, Math.max(0, uma ? 1 - r.top / innerHeight : -r.top / (r.height - innerHeight)));
      const g = n > 1 && !uma ? 0.4 : 0.8, p = Math.min(1, q / g);
      box.style.setProperty('--p', p.toFixed(3)); film.style.setProperty('--p', p.toFixed(3));
      let on = uma ? n - 1 : 0;
      ls.forEach((l, i) => {
        if (!i || uma) return;
        const a = g + (i - 1) * (0.9 - g) / (n - 1), z = (0.9 - g) / (n - 1);
        const v = Math.min(1, Math.max(0, (q - a) / (z * 0.7)));
        l.style.setProperty('--r', v.toFixed(3)); if (v > 0.5) on = i;
      });
      film.querySelectorAll('[data-l].film-w,[data-l].film-c').forEach(e => e.classList.toggle('on', +e.dataset.l === on));
    };
    addEventListener('scroll', () => requestAnimationFrame(run), { passive: true });
    addEventListener('resize', run); run();
  });
  /* vídeos só baixam e tocam quando chegam perto da tela (preload="none" no HTML).
     Com movimento reduzido, fica o pôster e aparecem os controles para tocar à mão. */
  const semMov = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const vo = new IntersectionObserver(es => es.forEach(e => {
    const v = e.target; if (e.isIntersecting) { v.play().catch(() => {}); } else { v.pause(); }
  }), { rootMargin: '200px 0px' });
  document.querySelectorAll('video').forEach(v => { if (semMov) v.controls = true; else vo.observe(v); });
}

/* mostra: ao passar o mouse num cartão, os outros recuam */
{
  const scene = document.querySelector('.scene');
  if (scene) scene.querySelectorAll('.dc').forEach(d => {
    d.addEventListener('mouseenter', () => scene.classList.add('hov'));
    d.addEventListener('mouseleave', () => scene.classList.remove('hov'));
  });
}

/* livreto: mapas, série e oficinas abrem como um livreto na página inicial */
{
  const book = document.getElementById('book');
  const data = document.getElementById('books');
  if (book && data) {
    const B = JSON.parse(data.textContent);
    const $ = id => document.getElementById(id);
    const front = book.querySelector('.bk-front');
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let last = null, t1, t2;
    const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const open = (key, from) => {
      const b = B[key]; if (!b) return false;
      last = from;
      front.style.setProperty('--bk', `var(--${b.c})`); front.className = 'bk-front ' + b.c;
      $('bk-n').textContent = b.n; $('bk-ct').textContent = b.t;
      $('bk-kick').textContent = b.kick; $('bk-t').textContent = b.t;
      const em = b.emb && (!b.emb[0] || Date.now() < Date.parse(b.emb[0]));
      book.classList.toggle('emb', !!em); book.classList.toggle('emb-img', !!em && b.emb[2] === 'img'); /* oficinas: só a imagem desfoca */
      $('bk-media').innerHTML = b.media + (em ? `<span class="emb-selo" aria-label="${esc(b.emb[1])}"><i aria-hidden="true"></i><span class="emb-t">${b.emb[1].split(' · ').map(t => `<span>${esc(t)}</span>`).join('')}</span></span>` : '');
      $('bk-text').innerHTML = b.text.map(p => `<p>${esc(p)}</p>`).join('');
      $('bk-meta').innerHTML = b.meta.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('');
      $('bk-go').href = key; $('bk-go').textContent = b.go + ' →';
      clearTimeout(t1); clearTimeout(t2);
      book.hidden = false; document.body.classList.add('bk-lock');
      requestAnimationFrame(() => requestAnimationFrame(() => {
        book.classList.add('on');
        t1 = setTimeout(() => { book.classList.add('open'); $('bk-go').focus({ preventScroll: true }); }, reduce ? 0 : 420);
      }));
      return true;
    };
    const close = () => {
      if (book.hidden) return;
      book.classList.remove('open');
      clearTimeout(t1); clearTimeout(t2);
      t1 = setTimeout(() => book.classList.remove('on'), reduce ? 0 : 650);
      t2 = setTimeout(() => { book.hidden = true; document.body.classList.remove('bk-lock'); last && last.focus({ preventScroll: true }); }, reduce ? 0 : 1250);
    };
    document.addEventListener('click', e => {
      if (e.defaultPrevented) return;                       /* mostra: toque num cartão do fundo só traz ele à frente */
      const a = e.target.closest('.strip a, .scene a, .ix a');
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
      if (open(a.getAttribute('href'), a)) e.preventDefault();
    });
    book.querySelectorAll('[data-close]').forEach(el => el.addEventListener('click', close));
    addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  }
}

/* oficinas: estante, uma lombada aberta por vez */
{
  document.querySelectorAll('.sh-row').forEach(row => {
    const books = [...row.querySelectorAll('.bk')];
    const close = b => { b.classList.remove('open'); b.querySelector('.bk-sp').setAttribute('aria-expanded', 'false'); };
    books.forEach(b => {
      const sp = b.querySelector('.bk-sp');
      sp.addEventListener('click', () => {
        books.forEach(o => o !== b && close(o));
        b.classList.add('open'); sp.setAttribute('aria-expanded', 'true');
        setTimeout(() => {
          b.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'nearest', inline: 'center' });
          b.querySelector('.bk-cl').focus({ preventScroll: true });
        }, 450);
      });
      b.querySelector('.bk-cl').addEventListener('click', () => { close(b); sp.focus(); });
      b.querySelector('.bk-zoom').addEventListener('click', () => b.querySelector('.bk-cv').click());
    });
  });
}

/* colagem: janelas em duotone passeiam sobre as imagens P&B e seguem o mouse */
{
  const col = document.querySelector('.colagem');
  if (col) {
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const items = [...col.querySelectorAll('.cx')].map((el, i) => ({
      el, g: el.querySelector('.cx-g'), w: el.querySelector('.cx-w'), d: el.querySelector('.cx-d'),
      x: .3, y: .3, tx: .3, ty: .3, hover: false, ph: i * 1.7
    }));
    items.forEach(it => {
      it.el.addEventListener('mousemove', e => {
        const r = it.el.getBoundingClientRect();
        it.hover = true; it.tx = (e.clientX - r.left) / r.width; it.ty = (e.clientY - r.top) / r.height;
      });
      it.el.addEventListener('mouseleave', () => { it.hover = false; });
    });
    setTimeout(() => col.classList.add('sw-in'), 300);
    const tick = t => {
      for (const it of items) {
        const W = it.g.clientWidth, H = it.g.clientHeight; if (!W) continue;
        const ww = it.w.offsetWidth, wh = it.w.offsetHeight;
        if (!it.hover) {
          const s = t / 1000 * .22 + it.ph;
          it.tx = .5 + .42 * Math.sin(s * 1.3); it.ty = .5 + .38 * Math.cos(s);
        }
        const k = reduce ? 1 : .08;
        it.x += (it.tx - it.x) * k; it.y += (it.ty - it.y) * k;
        const left = Math.max(0, Math.min(W - ww, it.x * W - ww / 2));
        const top = Math.max(0, Math.min(H - wh, it.y * H - wh / 2));
        it.w.style.left = left + 'px'; it.w.style.top = top + 'px';
        it.d.style.width = W + 'px'; it.d.style.height = H + 'px';
        it.d.style.left = -left + 'px'; it.d.style.top = -top + 'px';
      }
      if (!reduce && vis) requestAnimationFrame(tick); else rodando = false;
    };
    /* fora da tela o laço para (economiza o desfoque) */
    let vis = true, rodando = true;
    if ('IntersectionObserver' in window) new IntersectionObserver(es => {
      vis = es[0].isIntersecting;
      if (vis && !rodando && !reduce) { rodando = true; requestAnimationFrame(tick); }
    }).observe(col);
    requestAnimationFrame(tick);
    if (reduce) addEventListener('resize', () => tick(0));
  }
}

/* adinkra: cada passada do mouse troca para a próxima cor da paleta */
{
  const CORES = ['--azul', '--vermelho', '--amarelo', '--laranja', '--roxo', '--verde'];
  const SEL = '.o-ns, .ns, .kick, .read, .ix-head sup, .depth-l sup';
  let i = Math.floor(Math.random() * CORES.length);
  document.addEventListener('mouseover', e => {
    const el = e.target.closest(SEL);
    if (!el || el.contains(e.relatedTarget)) return;
    const atual = el.style.getPropertyValue('--nc');
    let nova; do { i = (i + 1) % CORES.length; nova = `var(${CORES[i]})`; } while (nova === atual);
    el.style.setProperty('--nc', nova);
  });
}

/* paleta suave é a padrão (aprovada em 2026-12-09); chave viva/suave só aparece depois de usar ?paleta= 🎨 */
(() => {
  let p; try { p = localStorage.getItem('paleta'); } catch (e) {}
  if (!p) return;
  const box = document.createElement('div');
  box.className = 'paleta-t'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'Paleta em teste');
  const set = v => {
    try { localStorage.setItem('paleta', v); } catch (e) {}
    if (v === 'viva') document.documentElement.dataset.paleta = 'viva'; else delete document.documentElement.dataset.paleta;
    box.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === v)));
  };
  ['viva', 'suave'].forEach(v => {
    const b = document.createElement('button'); b.type = 'button'; b.dataset.v = v; b.textContent = v;
    b.addEventListener('click', () => set(v)); box.appendChild(b);
  });
  document.body.appendChild(box); set(p);
})();

/* Colagem bento: os cartões trocam de lugar e de tamanho em loop. Pausa fora da tela, com a aba oculta e no hover.
   Com movimento reduzido fica parada no primeiro arranjo. 🧩 (x, y, w, h) numa grade 10 x 6, um por cartão, na ordem de BENTO_T. */
(() => {
  const BENTO_L = [
    [[0, 0, 6, 6], [6, 0, 4, 4], [6, 4, 2, 2], [8, 4, 2, 2]],
    [[5, 0, 5, 3], [0, 0, 5, 6], [7, 3, 3, 3], [5, 3, 2, 3]],
    [[3, 4, 4, 2], [3, 0, 7, 4], [7, 4, 3, 2], [0, 0, 3, 6]],
    [[4, 0, 6, 4], [0, 0, 4, 6], [4, 4, 3, 2], [7, 4, 3, 2]],
  ];
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.querySelectorAll('.bento').forEach(box => {
    const ts = [...box.querySelectorAll('.bt')];
    if (ts.length !== BENTO_L[0].length) return;
    let i = 0, vis = false, hover = false;
    // cada cartão sai com um pequeno atraso (cascata) e uma leve rotação alternada, para a troca não ficar seca
    const apply = L => ts.forEach((t, k) => {
      const [x, y, w, h] = L[k];
      t.style.setProperty('--d', (k * 90) + 'ms'); t.style.setProperty('--rot', (k % 2 ? 1.5 : -1.5) + 'deg');
      t.classList.remove('go'); void t.offsetWidth; t.classList.add('go');
      t.style.setProperty('--x', x); t.style.setProperty('--y', y); t.style.setProperty('--w', w); t.style.setProperty('--h', h);
    });
    // ponto de origem da onda do pop-up = onde o mouse entra no cartão
    ts.forEach(t => t.addEventListener('pointerenter', e => { const r = t.getBoundingClientRect(); t.style.setProperty('--mx', (e.clientX - r.left) + 'px'); t.style.setProperty('--my', (e.clientY - r.top) + 'px'); }));
    ts.forEach(t => t.addEventListener('animationend', e => { if (e.target === t) t.classList.remove('go'); }));
    new IntersectionObserver(es => es.forEach(e => { vis = e.isIntersecting; }), { threshold: .25 }).observe(box);
    box.addEventListener('pointerenter', () => { hover = true; });
    box.addEventListener('pointerleave', () => { hover = false; });
    setInterval(() => {
      if (!vis || hover || document.hidden) return;
      i = (i + 1) % BENTO_L.length; apply(BENTO_L[i]);
    }, 4200);
  });
})();

/* Botão "Redes sociais" do cabeçalho: lista suspensa. Mouse: abre no hover, fecha ao sair (com folga).
   Clique ou toque: abre e fecha. Teclado: Enter, Espaço ou seta abrem; setas, Home e End andam; Esc fecha e volta ao botão;
   Tab sai e fecha. Clique fora fecha. 🌐 */
(() => {
  document.querySelectorAll('[data-rs]').forEach(rs => {
    const b = rs.querySelector('.rs-b'), m = rs.querySelector('.rs-m');
    const its = [...m.querySelectorAll('a')];
    const fino = matchMedia('(hover: hover) and (pointer: fine)');
    let t = 0, porHover = false;
    // no celular a lista é fixa na tela: posição logo abaixo do botão
    const pos = () => { if (getComputedStyle(m).position === 'fixed') m.style.top = (b.getBoundingClientRect().bottom + 10) + 'px'; else m.style.top = ''; };
    const abrir = (foco) => {
      clearTimeout(t);
      if (!rs.classList.contains('open')) { pos(); rs.classList.add('open'); b.setAttribute('aria-expanded', 'true'); }
      if (foco != null && its[foco]) setTimeout(() => its[foco].focus(), 30);
    };
    const fechar = (volta) => {
      clearTimeout(t); porHover = false;
      if (!rs.classList.contains('open')) return;
      rs.classList.remove('open'); b.setAttribute('aria-expanded', 'false');
      if (volta) b.focus();
    };
    b.addEventListener('click', e => {
      // com mouse, se abriu pelo hover, o clique só confirma (não fecha de surpresa)
      if (rs.classList.contains('open') && !porHover) fechar(false);
      else { abrir(e.detail === 0 ? 0 : null); porHover = false; }
    });
    rs.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse' && fino.matches) { clearTimeout(t); if (!rs.classList.contains('open')) porHover = true; abrir(); } });
    rs.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse' && fino.matches) { clearTimeout(t); t = setTimeout(() => fechar(false), 260); } });
    b.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown') { e.preventDefault(); abrir(0); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); abrir(its.length - 1); }
      else if (e.key === 'Escape') fechar(true);
    });
    m.addEventListener('keydown', e => {
      const i = its.indexOf(document.activeElement);
      const vai = k => { e.preventDefault(); its[(k + its.length) % its.length].focus(); };
      if (e.key === 'ArrowDown') vai(i + 1);
      else if (e.key === 'ArrowUp') vai(i - 1);
      else if (e.key === 'Home') vai(0);
      else if (e.key === 'End') vai(its.length - 1);
      else if (e.key === 'Escape') { e.preventDefault(); fechar(true); }
      else if (e.key === 'Tab') fechar(false);
      else if (e.key === ' ') { e.preventDefault(); document.activeElement.click(); }
    });
    its.forEach(a => a.addEventListener('click', () => setTimeout(() => fechar(false), 120)));
    document.addEventListener('pointerdown', e => { if (!rs.contains(e.target)) fechar(false); });
    rs.addEventListener('focusout', e => { if (e.relatedTarget && !rs.contains(e.relatedTarget)) fechar(false); });
    addEventListener('resize', () => { if (rs.classList.contains('open')) pos(); });
    addEventListener('scroll', () => { if (rs.classList.contains('open') && getComputedStyle(m).position === 'fixed') pos(); }, { passive: true });
  });
})();

/* Pasta única "Também em" (pedido do Luiz, 2026-12-10): clique, toque, Enter ou Espaço abrem; Esc, clique fora ou
   sair com o foco fecham. Os cartões saem de dentro da pasta em cascata, com leve elástico. Sem animação com movimento reduzido. 🗂️ */
(() => {
  const reduce = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('[data-pf]').forEach(pf => {
    const b = pf.querySelector('.pf-b'), ls = pf.querySelector('.pf-ls');
    const items = [...ls.querySelectorAll('li')];
    ls.hidden = true;
    let anims = [];
    const parar = () => { anims.forEach(a => a.cancel()); anims = []; };
    // vetor do centro de cada cartão até o centro da pasta: é de lá que o cartão sai
    const origem = el => {
      const r = el.getBoundingClientRect(), f = b.getBoundingClientRect();
      return [f.left + f.width / 2 - (r.left + r.width / 2), f.top + f.height * .45 - (r.top + r.height / 2)];
    };
    // desktop: a janela dos cartões abre à esquerda da pasta, por cima da colagem, alinhada pela base da pasta
    const posicao = () => {
      if (getComputedStyle(ls).position !== 'absolute') return;
      const novo = pf.closest('.novo'), m = novo && novo.querySelector('.novo-m');
      const r = pf.getBoundingClientRect(), ref = (m || novo || pf.parentElement).getBoundingClientRect();
      const esq = Math.max(16, ref.left), w = Math.max(320, r.left - 18 - esq);
      pf.style.setProperty('--pfx', (esq - r.left) + 'px');
      pf.style.setProperty('--pfw', w + 'px');
    };
    const abrir = teclado => {
      if (pf.classList.contains('is-open')) return;
      parar();
      ls.hidden = false; posicao();
      pf.classList.add('is-open'); b.setAttribute('aria-expanded', 'true');
      if (!reduce()) {
        anims.push(ls.animate([{ opacity: 0, transform: 'scale(.96)' }, { opacity: 1, transform: 'none' }], { duration: 320, easing: 'ease-out' }));
        items.forEach((li, i) => {
          const [dx, dy] = origem(li), rot = (i % 2 ? 1 : -1) * (6 + (i % 3) * 3);
          anims.push(li.animate([
            { opacity: 0, transform: `translate(${dx}px,${dy}px) scale(.3) rotate(${rot}deg)` },
            { opacity: 1, offset: .35 },
            { opacity: 1, transform: 'none' }
          ], { duration: 680, delay: 60 + i * 45, easing: 'cubic-bezier(.34,1.56,.64,1)', fill: 'backwards' }));
        });
      }
      { // rolagem só vertical, na janela (scrollIntoView também moveria caixas com overflow escondido)
        const r = ls.getBoundingClientRect(), topo = 72;
        const d = r.top < topo ? r.top - topo : r.bottom > innerHeight - 12 ? Math.min(r.bottom - innerHeight + 24, r.top - topo) : 0;
        if (d) scrollBy({ top: d, behavior: reduce() ? 'auto' : 'smooth' });
      }
      if (teclado) items[0]?.querySelector('a')?.focus({ preventScroll: true });
    };
    const fechar = foco => {
      if (!pf.classList.contains('is-open')) return;
      pf.classList.remove('is-open'); b.setAttribute('aria-expanded', 'false');
      if (foco) b.focus();
      parar();
      if (reduce()) { ls.hidden = true; return; }
      const n = items.length;
      items.forEach((li, i) => {
        const [dx, dy] = origem(li);
        anims.push(li.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: `translate(${dx}px,${dy}px) scale(.3)` }],
          { duration: 300, delay: (n - 1 - i) * 18, easing: 'cubic-bezier(.5,0,.75,0)', fill: 'forwards' }));
      });
      const a = ls.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 260, delay: 120 + n * 18, fill: 'forwards' });
      anims.push(a);
      a.onfinish = () => { if (!pf.classList.contains('is-open')) { ls.hidden = true; parar(); } };
    };
    b.addEventListener('click', e => pf.classList.contains('is-open') ? fechar(false) : abrir(e.detail === 0));
    pf.addEventListener('keydown', e => { if (e.key === 'Escape' && pf.classList.contains('is-open')) { e.preventDefault(); fechar(true); } });
    document.addEventListener('pointerdown', e => { if (!pf.contains(e.target)) fechar(false); });
    pf.addEventListener('focusout', e => { if (e.relatedTarget && !pf.contains(e.relatedTarget)) fechar(false); });
    addEventListener('resize', () => { if (pf.classList.contains('is-open')) posicao(); });
  });
})();

/* largura real do título do "Onde foi publicado" (a linha mais longa), para texto e pasta acompanharem 📏 */
(() => {
  const mede = () => document.querySelectorAll('.onde .novo-x').forEach(x => {
    const t = x.querySelector('.novo-t'); if (!t) return;
    const rg = document.createRange(); rg.selectNodeContents(t);
    const l = t.getBoundingClientRect().left;
    const w = Math.max(0, ...[...rg.getClientRects()].map(r => r.right - l));
    if (w > 0) x.style.setProperty('--tw', Math.ceil(w) + 'px');
  });
  mede(); addEventListener('resize', mede);
  document.fonts?.ready.then(mede);
})();

/* ═════════ sticky avançado no campo (Série 1) · ref. "Advanced Sticky Scroll" (Framer University) 📌
   A seção fica presa; vídeo e fotos sobem de longe, juntam numa pilha no centro e se abrem na grade.
   O título aparece com o scroll; as legendas, no fim. Sem efeito com movimento reduzido. */
{
  const sec = document.querySelector('.stk');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (sec && !reduce && innerHeight >= 480) {
    sec.classList.add('stk-on');
    const pin = sec.querySelector('.stk-pin');
    const its = [...sec.querySelectorAll('.campo-g > figure')];
    const ST = [{ s: .62, r: -5, e: 1.05 }, { s: .9, r: 6, e: 1.45 }, { s: .78, r: -2.5, e: 1.85 }];  /* escala e giro na pilha; atraso de chegada */
    const cl = v => Math.min(1, Math.max(0, v));
    const ease = t => 1 - Math.pow(1 - t, 3);
    let off = [], hh = 58;
    const medir = () => {
      its.forEach(f => { f.style.transform = 'none'; });
      hh = (document.querySelector('.top') || {}).offsetHeight || 58;   /* cabeçalho no celular tem duas linhas */
      sec.style.setProperty('--hh', hh + 'px');
      const pr = pin.getBoundingClientRect(), g = sec.querySelector('.campo-g').getBoundingClientRect();
      const cx = pr.left + pr.width / 2, cy = g.top + g.height / 2;
      off = its.map(f => { const r = f.getBoundingClientRect(); return [cx - (r.left + r.width / 2), cy - (r.top + r.height / 2)]; });
      run();
    };
    const run = () => {
      const r = sec.getBoundingClientRect();
      const p = cl(-r.top / ((r.height - innerHeight + hh) * .92));  /* termina um pouco antes de soltar */
      const eb = ease(cl((p - .5) / .38));            /* pilha para grade */
      its.forEach((f, i) => {
        const st = ST[i] || ST[0];
        const ea = ease(cl((p - i * .05) / .32));       /* chegada, um de cada vez */
        const dy0 = innerHeight * st.e * (1 - ea);
        const x = off[i][0] * (1 - eb), y = (off[i][1] + dy0) * (1 - eb);
        const s = st.s + (1 - st.s) * eb, rot = st.r * (1 - eb) * (.4 + .6 * ea);
        f.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0) scale(${s.toFixed(4)}) rotate(${rot.toFixed(2)}deg)`;
      });
      sec.style.setProperty('--th', cl(p / .28).toFixed(3));
      sec.style.setProperty('--cap', cl((p - .8) / .14).toFixed(3));
      sec.style.setProperty('--sh', (1 - eb).toFixed(3));
    };
    let raf = 0;
    addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; run(); }); }, { passive: true });
    addEventListener('resize', medir);
    addEventListener('load', medir);
    medir();
    /* links diretos (#campo-plataforma etc., vindos da colagem do início): cai já com a grade aberta */
    const ir = () => {
      const h = decodeURIComponent(location.hash.slice(1));
      if (h && its.some(f => f.id === h)) scrollTo({ top: sec.getBoundingClientRect().top + scrollY + (sec.offsetHeight - innerHeight) * .97, behavior: 'auto' });
    };
    addEventListener('hashchange', ir);
    if (location.hash) addEventListener('load', () => setTimeout(ir, 0));
  }
}

/* ═════════ álbum fluido (Mapas) · ref. "Fluid Album Viewer" (Framer University) 🖼️
   Lista ou álbum (?vista=album). No álbum, tocar num mapa o faz crescer com a leitura ao lado;
   os outros se rearrumam com movimento (FLIP). Esc ou Fechar volta. */
{
  const album = document.querySelector('.album');
  const vb = [...document.querySelectorAll('[data-vista]')];
  if (album && vb.length) {
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const views = [...document.querySelectorAll('.vista')];
    const vista = v => {
      views.forEach(x => { x.hidden = x.dataset.v !== v; });
      vb.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.vista === v)));
      const f = document.querySelector('.chips [data-f][aria-pressed="true"]'); if (f) f.click();  /* refaz a contagem */
      const u = new URL(location.href);
      if (v === 'lista') u.searchParams.delete('vista'); else u.searchParams.set('vista', v);
      history.replaceState(null, '', u);
      if (v === 'album') album.querySelectorAll('.rv').forEach(x => x.classList.add('in'));
    };
    vb.forEach(b => b.addEventListener('click', () => vista(b.dataset.vista)));
    if (new URLSearchParams(location.search).get('vista') === 'album') vista('album');

    const flip = mudar => {
      const its = [...album.querySelectorAll('.al-i:not([hidden]) .al-b')];
      const ant = new Map(its.map(b => [b, b.getBoundingClientRect()]));
      mudar();
      if (reduce) return;
      its.forEach(b => {
        const a = ant.get(b), d = b.getBoundingClientRect();
        if (!d.width) return;
        const dx = a.left - d.left, dy = a.top - d.top, k = a.width / d.width;
        if (Math.abs(dx) < 1 && Math.abs(dy) < 1 && Math.abs(k - 1) < .01) return;
        b.animate([{ transform: `translate(${dx}px,${dy}px) scale(${k})` }, { transform: 'none' }],
          { duration: 700, easing: 'cubic-bezier(.2,.7,.1,1)' });
      });
    };
    const fechar = () => {
      const on = album.querySelector('.al-i.on');
      if (!on) return null;
      on.classList.remove('on'); on.querySelector('.al-b').setAttribute('aria-expanded', 'false');
      album.classList.remove('aberto');
      return on;
    };
    album.addEventListener('click', e => {
      const x = e.target.closest('.al-x');
      if (x) { let on; flip(() => { on = fechar(); }); on && on.querySelector('.al-b').focus({ preventScroll: true }); return; }
      const b = e.target.closest('.al-b'); if (!b) return;
      const it = b.closest('.al-i');
      const abrir = !it.classList.contains('on');
      flip(() => {
        fechar();
        if (abrir) { it.classList.add('on'); b.setAttribute('aria-expanded', 'true'); album.classList.add('aberto'); }
      });
      if (abrir) setTimeout(() => it.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' }), reduce ? 0 : 420);
    });
    document.addEventListener('keydown', e => {
      if (e.key !== 'Escape') return;
      let on; flip(() => { on = fechar(); }); on && on.querySelector('.al-b').focus({ preventScroll: true });
    });
  }
}

/* Carrossel de séries do "Onde foi publicado" (início): setas, teclado (← →) e deslize no celular 🎠 */
(() => {
  document.querySelectorAll('[data-oc]').forEach(oc => {
    const ss = [...oc.querySelectorAll('.oc-s')], bs = oc.querySelectorAll('.oc-b'), n = oc.querySelector('.oc-n');
    let i = 0;
    const vai = d => {
      const j = Math.min(ss.length - 1, Math.max(0, i + d)); if (j === i) return;
      ss.forEach((s, k) => { s.style.setProperty('--dx', (k < j ? -60 : 60) + 'px'); s.classList.toggle('on', k === j); s.inert = k !== j; });
      i = j; bs[0].disabled = i === 0; bs[1].disabled = i === ss.length - 1;
      n.textContent = `${i + 1} / ${ss.length} · ${ss[i].dataset.nome}`;
      dispatchEvent(new Event('resize'));
    };
    bs.forEach(b => b.addEventListener('click', () => vai(+b.dataset.d)));
    oc.addEventListener('keydown', e => { if (e.key === 'ArrowRight') vai(1); if (e.key === 'ArrowLeft') vai(-1); });
    let x0 = null;
    oc.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive: true });
    oc.addEventListener('touchend', e => { if (x0 == null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) vai(dx < 0 ? 1 : -1); x0 = null; });
  });
})();
