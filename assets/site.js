{
  /* ampliar mapas em tela cheia */
  const lb = document.getElementById('lb');
  const lbImg = document.getElementById('lb-img');
  const openPlate = p => {
    if (!lb) return;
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
    const btns = [...group.querySelectorAll('button')];
    const count = group.dataset.count ? document.getElementById(group.dataset.count) : null;
    const apply = f => {
      let n = 0;
      target.querySelectorAll('[data-t]').forEach(el => {
        const show = f === 'todos' || el.dataset.t.split(' ').includes(f);
        el.hidden = !show; if (show) n++;
      });
      btns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.f === f)));
      if (count) count.textContent = n === 1 ? '1 item' : n + ' itens';
    };
    btns.forEach(b => b.addEventListener('click', () => apply(b.dataset.f)));
    apply('todos');
  });

  /* comparador pessoas negras x brancas (página da série) */
  const cmpImg = document.getElementById('cmp-img');
  if (cmpImg) {
    const sets = {
      negras: { src: 'img/acesso-negras.webp', alt: 'Três mapas de São Paulo em grade hexagonal, em tons de vermelho, com a quantidade de pessoas negras que chegam a cada hexágono em 30, 60 e 90 minutos de transporte público. Em 30 minutos quase tudo fica nas faixas baixas; em 90 minutos o centro chega ao vermelho escuro.', cap: 'Pessoas negras (x1000): de 0 a 100 até 2.500 a 4.000', read: 'Mesmo com 90 minutos de viagem, as faixas mais altas (2,5 a 4 milhões de pessoas negras) aparecem só num núcleo estreito do centro e nos eixos de trilho. Em 30 minutos, quase todo o município fica abaixo de 100 mil.' },
      brancas: { src: 'img/acesso-brancas.webp', alt: 'Três mapas de São Paulo em grade hexagonal, em tons de azul, com a quantidade de pessoas brancas que chegam a cada hexágono em 30, 60 e 90 minutos de transporte público. Em 90 minutos uma grande mancha azul escura cobre o centro expandido.', cap: 'Pessoas brancas (x1000): de 0 a 100 até 4.000 a 6.500', read: 'A escala vai mais longe: até 6,5 milhões de pessoas brancas. Em 90 minutos a faixa mais alta cobre todo o centro expandido e avança sobre a Zona Leste mais próxima do centro.' }
    };
    const cap = document.getElementById('cmp-cap');
    const read = document.getElementById('cmp-read');
    const plate = cmpImg.closest('.plate');
    const btns = [...document.querySelectorAll('.seg button')];
    const show = k => {
      const s = sets[k];
      cmpImg.src = s.src; cmpImg.alt = s.alt; plate.dataset.src = s.src;
      cap.innerHTML = '<b>Escala</b><span></span>';
      cap.querySelector('span').textContent = s.cap;
      read.textContent = s.read;
      btns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.k === k)));
    };
    btns.forEach(b => b.addEventListener('click', () => show(b.dataset.k)));
    show('negras');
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
    const fit = () => {
      const h1 = ht.parentElement; ht.style.fontSize = '';
      const max = h1.clientWidth * .94, w = ht.scrollWidth;
      if (w > max) ht.style.fontSize = (parseFloat(getComputedStyle(h1).fontSize) * max / w) + 'px';
    };
    const set = (t, dim) => {
      if (t === cur) return; cur = t; clearTimeout(timer);
      ht.classList.add('out');
      timer = setTimeout(() => { ht.textContent = t; ht.classList.toggle('dim', !!dim); fit(); ht.classList.remove('out'); }, reduce ? 0 : 220);
    };
    document.querySelectorAll('.st').forEach(st => {
      st.addEventListener('mouseenter', () => set(st.dataset.name));
      st.addEventListener('focus', () => set(st.dataset.name));
    });
    document.querySelector('.strip').addEventListener('mouseleave', () => set(base));
    addEventListener('resize', fit); document.fonts && document.fonts.ready.then(fit); fit();
  }

  /* mostra em profundidade: câmera avança com a rolagem, desfoque por distância */
  const depth = document.querySelector('.depth');
  if (depth && !reduce) {
    const cards = [...depth.querySelectorAll('.dc')].map(el => ({ el, z: +el.dataset.z }));
    const RANGE = 4300, FOCUS = -150;
    const run = () => {
      const r = depth.getBoundingClientRect();
      const p = Math.min(1, Math.max(0, -r.top / (r.height - innerHeight)));
      const cam = p * RANGE;
      for (const c of cards) {
        const z = c.z + cam;
        const blur = Math.min(14, Math.abs(z - FOCUS) / 70);
        const op = z > 500 ? Math.max(0, 1 - (z - 500) / 250) : (z < -2600 ? Math.max(0, 1 - (-2600 - z) / 1200) : 1);
        c.el.style.transform = `translateZ(${z}px)`;
        c.el.style.filter = `blur(${blur.toFixed(1)}px)`;
        c.el.style.opacity = op.toFixed(2);
        c.el.style.visibility = op <= 0 ? 'hidden' : 'visible';
      }
    };
    addEventListener('scroll', () => requestAnimationFrame(run), { passive: true });
    addEventListener('resize', run); run();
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
  const film = document.querySelector('.film');
  if (film && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const box = film.querySelector('.film-box');
    const run = () => {
      const r = film.getBoundingClientRect();
      const p = Math.min(1, Math.max(0, -r.top / (r.height - innerHeight) * 1.25));
      box.style.setProperty('--p', p.toFixed(3)); film.style.setProperty('--p', p.toFixed(3));
    };
    addEventListener('scroll', () => requestAnimationFrame(run), { passive: true });
    addEventListener('resize', run); run();
  }
  /* vídeos só tocam quando visíveis */
  const vo = new IntersectionObserver(es => es.forEach(e => {
    const v = e.target; if (e.isIntersecting) { v.play().catch(() => {}); } else { v.pause(); }
  }));
  document.querySelectorAll('video').forEach(v => vo.observe(v));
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
      $('bk-media').innerHTML = b.media;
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
      const a = e.target.closest('.strip a, .scene a, .ix a');
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
      if (open(a.getAttribute('href'), a)) e.preventDefault();
    });
    book.querySelectorAll('[data-close]').forEach(el => el.addEventListener('click', close));
    addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  }
}
