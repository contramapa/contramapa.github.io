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

/* ───────── mural: arrastar, zoom, mira com coordenadas ───────── */
{
  const stage = document.getElementById('stage');
  if (stage) {
    const board = stage.querySelector('.board');
    const BW = 2400, BH = 1560;
    const coord = document.getElementById('coord');
    const hint = document.getElementById('hint');
    const xh = stage.querySelector('.xh');
    const xhH = xh.querySelector('.h'), xhV = xh.querySelector('.v');
    let s = 1, x = 0, y = 0;
    const clampView = () => {
      const W = stage.clientWidth, H = stage.clientHeight;
      const m = 120;
      x = Math.min(m, Math.max(W - BW * s - m, x));
      y = Math.min(m, Math.max(H - BH * s - m, y));
    };
    const apply = (anim) => {
      clampView();
      board.style.transition = anim ? 'transform .6s cubic-bezier(.2,.7,.2,1)' : 'none';
      board.style.transform = `translate(${x}px,${y}px) scale(${s})`;
    };
    const zoomAt = (ns, cx, cy, anim) => {
      ns = Math.min(1.6, Math.max(0.2, ns));
      x = cx - (cx - x) * (ns / s); y = cy - (cy - y) * (ns / s); s = ns; apply(anim);
    };
    const fit = (anim) => {
      const W = stage.clientWidth, H = stage.clientHeight;
      s = Math.min(W / BW, H / BH) * 0.96;
      x = (W - BW * s) / 2; y = (H - BH * s) / 2; apply(anim);
    };
    const start = () => {
      const W = stage.clientWidth, H = stage.clientHeight;
      s = Math.min(1, Math.max(W < 600 ? 0.6 : 0.42, Math.min(W / 1500, H / 980)));
      x = 24; y = 24; apply(false);
    };
    start();

    /* comprimento das linhas para o efeito de desenhar */
    board.querySelectorAll('.wires .draw').forEach(p => {
      try { p.style.setProperty('--len', Math.ceil(p.getTotalLength()) + 'px'); } catch (e) {}
    });
    /* atraso em cascata por distância do canto */
    board.querySelectorAll('.n,.oval,.ph,.cl,.pin,.note-it,.mag,.ms').forEach(el => {
      const l = parseFloat(el.style.left) || 0, t = parseFloat(el.style.top) || 0;
      el.style.setProperty('--d', ((l + t) / 2400 * 1.6).toFixed(2) + 's');
    });
    requestAnimationFrame(() => setTimeout(() => board.classList.add('on'), 120));

    /* arrastar com inércia e pinça */
    const pts = new Map();
    let moved = 0, vx = 0, vy = 0, last = 0, raf = 0, pinch = null;
    stage.addEventListener('pointerdown', e => {
      if (e.target.closest('.hud')) return;
      stage.setPointerCapture(e.pointerId);
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      moved = 0; vx = vy = 0; last = performance.now(); cancelAnimationFrame(raf);
      stage.classList.add('drag');
      if (pts.size === 2) {
        const [a, b] = [...pts.values()];
        pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), s };
      }
      if (hint) hint.classList.add('off');
    });
    stage.addEventListener('pointermove', e => {
      const r = stage.getBoundingClientRect();
      const mx = e.clientX - r.left, my = e.clientY - r.top;
      xhH.style.top = my + 'px'; xhV.style.left = mx + 'px';
      const bx = (mx - x) / s, by = (my - y) / s;
      if (coord && bx >= 0 && by >= 0 && bx <= BW && by <= BH) {
        coord.textContent = 'Célula ' + String.fromCharCode(65 + Math.floor(bx / 200)) + (Math.floor(by / 200) + 1) + ' · x ' + Math.round(bx) + ' · y ' + Math.round(by);
      }
      const p = pts.get(e.pointerId); if (!p) return;
      const dx = e.clientX - p.x, dy = e.clientY - p.y;
      p.x = e.clientX; p.y = e.clientY;
      if (pts.size === 2 && pinch) {
        const [a, b] = [...pts.values()];
        const d = Math.hypot(a.x - b.x, a.y - b.y);
        zoomAt(pinch.s * d / pinch.d, (a.x + b.x) / 2 - r.left, (a.y + b.y) / 2 - r.top, false);
        moved += 10; return;
      }
      moved += Math.abs(dx) + Math.abs(dy);
      const now = performance.now(), dt = Math.max(1, now - last); last = now;
      vx = dx / dt * 16; vy = dy / dt * 16;
      x += dx; y += dy; apply(false);
    });
    const end = e => {
      pts.delete(e.pointerId);
      if (pts.size < 2) pinch = null;
      if (pts.size) return;
      stage.classList.remove('drag');
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      const glide = () => {
        vx *= 0.92; vy *= 0.92; x += vx; y += vy; apply(false);
        if (Math.abs(vx) + Math.abs(vy) > 0.3) raf = requestAnimationFrame(glide);
      };
      raf = requestAnimationFrame(glide);
    };
    stage.addEventListener('pointerup', end);
    stage.addEventListener('pointercancel', end);
    stage.addEventListener('click', e => { if (moved > 6) { e.preventDefault(); e.stopPropagation(); } }, true);
    stage.addEventListener('wheel', e => {
      e.preventDefault();
      const r = stage.getBoundingClientRect();
      if (e.ctrlKey || e.metaKey) zoomAt(s * Math.exp(-e.deltaY * 0.01), e.clientX - r.left, e.clientY - r.top, false);
      else { x -= e.deltaX; y -= e.deltaY; apply(false); }
      if (hint) hint.classList.add('off');
    }, { passive: false });
    stage.addEventListener('keydown', e => {
      const k = { ArrowLeft: [80, 0], ArrowRight: [-80, 0], ArrowUp: [0, 80], ArrowDown: [0, -80] }[e.key];
      if (k) { e.preventDefault(); x += k[0]; y += k[1]; apply(true); }
      if (e.key === '+' || e.key === '=') zoomAt(s * 1.25, stage.clientWidth / 2, stage.clientHeight / 2, true);
      if (e.key === '-') zoomAt(s / 1.25, stage.clientWidth / 2, stage.clientHeight / 2, true);
    });
    /* foco por teclado leva o item para a vista */
    board.addEventListener('focusin', e => {
      const el = e.target; const l = el.offsetLeft, t = el.offsetTop;
      const W = stage.clientWidth, H = stage.clientHeight;
      const sx = l * s + x, sy = t * s + y;
      if (sx < 0 || sy < 0 || sx > W - 60 || sy > H - 60) { x = W / 2 - l * s; y = H / 2 - t * s; apply(true); }
      stage.scrollLeft = 0; stage.scrollTop = 0;
    });
    document.getElementById('z-in').addEventListener('click', () => zoomAt(s * 1.25, stage.clientWidth / 2, stage.clientHeight / 2, true));
    document.getElementById('z-out').addEventListener('click', () => zoomAt(s / 1.25, stage.clientWidth / 2, stage.clientHeight / 2, true));
    document.getElementById('z-fit').addEventListener('click', () => fit(true));
    const ro = new ResizeObserver(() => apply(false)); ro.observe(stage);
  }
}

/* ───────── aparecer ao rolar e grade que se desfaz sobre os mapas ───────── */
{
  document.querySelectorAll('.plate').forEach(p => {
    const g = document.createElement('div'); g.className = 'gc';
    for (let i = 0; i < 40; i++) { const c = document.createElement('i'); c.style.setProperty('--r', Math.floor(Math.random() * 900)); g.appendChild(c); }
    p.appendChild(g);
  });
  const els = document.querySelectorAll('.reveal,.plate');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } }), { threshold: 0.15 });
    els.forEach(el => io.observe(el));
  } else els.forEach(el => el.classList.add('in'));
}

/* ───────── efeitos do vídeo de referência ───────── */
{
  const stage = document.getElementById('stage');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (stage && !calm) {
    const board = stage.querySelector('.board');

    /* 1. abertura: recortes voando em profundidade (uma vez por visita) */
    let seen = false;
    try { seen = sessionStorage.getItem('voo') === '1'; sessionStorage.setItem('voo', '1'); } catch (e) {}
    if (!seen) {
      const imgs = ['raca-distritos', 'empregos-60min', 'acesso-negras', 'acesso-brancas'];
      const fly = document.createElement('div');
      fly.className = 'fly'; fly.setAttribute('aria-hidden', 'true');
      let h = '<p class="t">Territoriar<small>mapas e pensamentos territoriais</small></p>';
      for (let i = 0; i < 22; i++) {
        const a = Math.random() * Math.PI * 2, r = 120 + Math.random() * 420;
        const w = 70 + Math.random() * 120;
        h += `<i style="width:${w}px;height:${w * (0.7 + Math.random() * 0.5)}px;--x:${Math.cos(a) * r}px;--y:${Math.sin(a) * r * 0.7}px;--dur:${1.6 + Math.random() * 1.2}s;--del:${Math.random() * 1.1}s;background-image:url(img/${imgs[i % 4]}-p.webp);background-position:${Math.random() * 100}% ${Math.random() * 100}%;background-size:${260 + Math.random() * 200}%"></i>`;
      }
      fly.innerHTML = h + '<button type="button">Pular</button>';
      document.body.appendChild(fly);
      const end = () => { fly.classList.add('done'); setTimeout(() => fly.remove(), 800); };
      fly.querySelector('button').addEventListener('click', end);
      fly.addEventListener('click', end);
      setTimeout(end, 3000);
    }

    /* 2. profundidade: cada recorte tem uma camada e se move com o cursor */
    const layers = [...board.querySelectorAll('.ph,.mag,.ms,.note-it')];
    layers.forEach(el => { el.dataset.z = (0.4 + Math.random() * 1.6).toFixed(2); });
    let rq = 0;
    stage.addEventListener('pointermove', e => {
      if (stage.classList.contains('drag') || e.pointerType !== 'mouse') return;
      cancelAnimationFrame(rq);
      rq = requestAnimationFrame(() => {
        const r = stage.getBoundingClientRect();
        const nx = (e.clientX - r.left) / r.width - 0.5, ny = (e.clientY - r.top) / r.height - 0.5;
        layers.forEach(el => {
          const z = +el.dataset.z;
          el.style.setProperty('--px', (-nx * 18 * z).toFixed(1) + 'px');
          el.style.setProperty('--py', (-ny * 14 * z).toFixed(1) + 'px');
        });
      });
    });

    /* 3. clicar num mapa recortado: ele cresce até a tela toda e as palavras deslizam */
    const WORDS = ['Raça', 'Empregos', 'Acesso', 'Zona Leste', 'Periferia', 'Território'];
    board.querySelectorAll('.ph.cut').forEach(card => {
      card.addEventListener('click', e => {
        if (e.defaultPrevented) return;
        e.preventDefault();
        const img = card.querySelector('img'), rect = img.getBoundingClientRect();
        const z = document.createElement('div');
        z.className = 'zoomer'; z.setAttribute('role', 'dialog'); z.setAttribute('aria-label', 'Mapa ampliado');
        z.style.cssText = `left:${rect.left}px;top:${rect.top}px;width:${rect.width}px;height:${rect.height}px;background-image:url(${img.src.replace('-p.webp', '.webp')})`;
        const cap = card.querySelector('.face>span')?.textContent || '';
        z.innerHTML = '<div class="words">' + WORDS.concat(WORDS).map(w => '<span></span>').join('') + '</div>'
          + '<div class="bar"><p></p><div><button type="button">Fechar</button><a href="">Abrir na série</a></div></div>';
        z.querySelectorAll('.words span').forEach((s, i) => { s.textContent = WORDS[i % WORDS.length]; });
        z.querySelector('.bar p').textContent = cap;
        z.querySelector('.bar a').href = card.getAttribute('href');
        document.body.appendChild(z);
        requestAnimationFrame(() => requestAnimationFrame(() => z.classList.add('full')));
        const spans = [...z.querySelectorAll('.words span')];
        let k = 0;
        const step = () => {
          spans.forEach((s, i) => s.classList.toggle('on', i === k));
          const off = spans[k].offsetLeft - window.innerWidth * 0.12;
          spans.forEach(s => { s.style.transform = `translateX(${-off}px)`; });
          k = (k + 1) % WORDS.length;
        };
        step(); const tm = setInterval(step, 1600);
        const close = () => {
          clearInterval(tm);
          const r2 = img.getBoundingClientRect();
          z.classList.remove('full');
          Object.assign(z.style, { left: r2.left + 'px', top: r2.top + 'px', width: r2.width + 'px', height: r2.height + 'px' });
          setTimeout(() => z.remove(), 820);
          document.removeEventListener('keydown', esc);
        };
        const esc = ev => { if (ev.key === 'Escape') close(); };
        document.addEventListener('keydown', esc);
        z.querySelector('.bar button').addEventListener('click', close);
        z.querySelector('.bar button').focus({ preventScroll: true });
      });
    });
  }
}

/* ───────── série como revista ───────── */
{
  const main = document.querySelector('main');
  if (document.getElementById('cmp-img') && main) {
    main.classList.add('revista');
    const torn = (seed, step, depth) => {
      let s = seed; const rnd = () => (s = (s * 9301 + 49297) % 233280) / 233280;
      const P = []; let t = 0;
      while (t < 100) { P.push([t, rnd() * depth]); t += step * (0.6 + rnd() * 0.8); }
      t = 0; while (t < 100) { P.push([100 - rnd() * depth, t]); t += step * (0.6 + rnd() * 0.8); }
      t = 100; while (t > 0) { P.push([t, 100 - rnd() * depth]); t -= step * (0.6 + rnd() * 0.8); }
      t = 100; while (t > 0) { P.push([rnd() * depth, t]); t -= step * (0.6 + rnd() * 0.8); }
      return 'polygon(' + P.map(p => p[0].toFixed(1) + '% ' + p[1].toFixed(1) + '%').join(',') + ')';
    };
    const plates = [...main.querySelectorAll('.plate')];
    plates.forEach((p, i) => { p.style.clipPath = torn(17 + i * 31, 2.4, 1.1); p.style.setProperty('--rot', (i % 2 ? 1.1 : -1.3) + 'deg'); });

    /* fio de lã que liga os mapas e se desenha conforme a página desce */
    const NS = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(NS, 'svg'); svg.setAttribute('class', 'fio'); svg.setAttribute('aria-hidden', 'true');
    svg.innerHTML = '<defs><filter id="fibra2" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="2" seed="5" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.2" xChannelSelector="R" yChannelSelector="G"/><feDropShadow dx="0" dy="2.5" stdDeviation="1.6" flood-color="#000" flood-opacity=".3"/></filter></defs><g filter="url(#fibra2)"><path class="y0"/><path class="y1"/></g>';
    main.prepend(svg);
    const p0 = svg.querySelector('.y0'), p1 = svg.querySelector('.y1');
    let len = 0;
    const build = () => {
      const mr = main.getBoundingClientRect(), W = main.clientWidth, H = main.scrollHeight;
      svg.setAttribute('width', W); svg.setAttribute('height', H); svg.style.height = H + 'px';
      const pts = [];
      plates.forEach((p, i) => {
        const r = p.getBoundingClientRect();
        const x0 = r.left - mr.left, y0 = r.top - mr.top;
        pts.push([x0 + (i % 2 ? r.width * 0.85 : r.width * 0.15), y0 + 18]);
        pts.push([x0 + (i % 2 ? r.width * 0.2 : r.width * 0.8), y0 + r.height - 18]);
      });
      if (pts.length < 2) return;
      let d = `M${pts[0][0]},${pts[0][1]}`;
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1], b = pts[i], sag = (i % 2 ? 1 : -1) * Math.min(160, W * 0.18);
        d += ` C${a[0] + sag},${a[1] + (b[1] - a[1]) * 0.35} ${b[0] - sag},${a[1] + (b[1] - a[1]) * 0.65} ${b[0]},${b[1]}`;
        /* laçada no ponto onde o fio prende no mapa */
        d += ` c10,-14 22,-2 12,8 c-8,8 -18,0 -12,-8`;
      }
      p0.setAttribute('d', d); p1.setAttribute('d', d);
      len = p0.getTotalLength();
      p0.style.strokeDasharray = len; draw();
    };
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const draw = () => {
      if (!len) return;
      if (calm) { p0.style.strokeDashoffset = 0; return; }
      const mr = main.getBoundingClientRect();
      const prog = Math.min(1, Math.max(0, (innerHeight * 0.75 - mr.top) / main.scrollHeight));
      p0.style.strokeDashoffset = len * (1 - prog);
      p1.style.opacity = prog > 0.98 ? .75 : 0;
    };
    addEventListener('scroll', draw, { passive: true });
    const roFio = new ResizeObserver(build); roFio.observe(main);
    addEventListener('load', build);
  }
}
