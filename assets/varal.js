/* Varal do início (pedido do Luiz, 2026-12-14) 🧺
   O fio cede no meio (parábola). Os cartões correm por ele devagar, como num varal de roldana, e cada um pende do
   pregador como um pêndulo: balança com o vento (uma onda que atravessa o fio), com o mouse que passa e com a
   inércia quando alguém puxa o fio (arrastar, deslizar no celular ou rolar na horizontal). Cartões largos têm dois
   pregadores e seguem a curva do fio. Com reduced-motion o script não liga: fica a fila parada do CSS. */
(() => {
  const v = document.querySelector('.varal');
  if (!v) return;
  const cor = st => { if (st.dataset.cor) st.style.setProperty('--pg', `var(--${st.dataset.cor})`); };
  v.querySelectorAll('.st').forEach(cor);   // pregador na cor do post, também na fila parada
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const track = v.querySelector('.track'), path = v.querySelector('.vr-fio path');
  const GAP = 26, TOP = 16;
  let items = [...track.querySelectorAll('.st')];
  v.classList.add('vr-on');


  /* estado de cada cartão: largura, posição no laço, giro de repouso (levemente torto), ângulo e velocidade do pêndulo */
  let S = [], W = 0, L = 0, lead = 0, sag = 20;
  const rnd = (a, b) => a + Math.random() * (b - a);
  const measure = () => {
    W = v.clientWidth;
    sag = Math.max(14, Math.min(34, W * .022));
    let ws = items.map(st => st.offsetWidth);
    let tot = ws.reduce((a, w) => a + w + GAP, 0);
    const maxW = Math.max(...ws);
    /* tela muito larga: repete a fila para o laço não mostrar buraco */
    if (tot < W + maxW + GAP * 2) {
      const base = items.slice();
      while (tot < W + maxW + GAP * 2) {
        base.forEach(st => {
          const c = st.cloneNode(true);
          c.setAttribute('aria-hidden', 'true'); c.tabIndex = -1; track.appendChild(c); items.push(c); cor(c);
        });
        ws = items.map(st => st.offsetWidth); tot = ws.reduce((a, w) => a + w + GAP, 0);
      }
    }
    L = tot; lead = maxW + GAP;
    let acc = 0;
    S = items.map((st, i) => {
      const o = S[i] || { th: rnd(-4, 4), om: 0, rest: rnd(-2.2, 2.2), ph: rnd(0, 6.28) };
      o.st = st; o.w = ws[i]; o.base = acc; o.wide = st.classList.contains('w2'); acc += ws[i] + GAP;
      return o;
    });
    path.setAttribute('d', `M0 ${TOP} Q ${W / 2} ${TOP + 2 * sag} ${W} ${TOP}`);
  };
  const yAt = x => { const u = Math.max(0, Math.min(W, x)) / W * 2 - 1; return TOP + sag * (1 - u * u); };

  /* movimento do fio: s = quanto o varal já correu; vel em px/s; deriva lenta quando ninguém mexe */
  let s = 0, vel = 0, prevVel = 0, drag = null, hover = false, moved = 0, t0 = performance.now(), last = t0;
  const DRIFT = 14;
  let px = -1e4, pvx = 0, pt = 0;   // mouse sobre o varal (posição e velocidade) para o sopro

  const frame = now => {
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    const t = (now - t0) / 1000;
    if (!drag) {
      const want = hover ? 0 : DRIFT;
      vel += (want - vel) * (1 - Math.exp(-dt * (Math.abs(vel) > 60 ? .9 : 1.6)));
      s += vel * dt;
    }
    const acc = dt > 0 ? (vel - prevVel) / dt : 0; prevVel = vel;
    const aItem = Math.max(-2400, Math.min(2400, -acc));      // aceleração do pregador (px/s²), sentido da tela
    const gust = .55 + .45 * Math.sin(t * .23) * Math.sin(t * .11 + 1.3);  // rajadas que vêm e vão
    for (const o of S) {
      let x = ((o.base - s) % L + L) % L - lead;
      const xc = x + o.w / 2;
      /* pêndulo amortecido: volta ao repouso, sente a aceleração do fio, o vento e o sopro do mouse */
      const wind = gust * (Math.sin(t * 1.15 - xc * .006 + o.ph * .3) + .45 * Math.sin(t * 2.3 + o.ph)) * 80;
      let f = -38 * o.th - 2.6 * o.om + .2 * aItem + wind;
      if (!drag && Math.abs(xc - px) < 150 && now - pt < 120) f -= pvx * 2.5 * (1 - Math.abs(xc - px) / 150);
      o.om += f * dt; o.th += o.om * dt;
      o.th = Math.max(-16, Math.min(16, o.th));
      let y, r;
      if (o.wide) {
        const x1 = x + o.w * .2, x2 = x + o.w * .8, y1 = yAt(x1), y2 = yAt(x2);
        y = (y1 + y2) / 2; r = Math.atan2(y2 - y1, x2 - x1) * 57.3 + .25 * o.th + .3 * o.rest;
      } else { y = yAt(xc); r = o.rest + o.th; }
      const st = o.st.style;
      st.setProperty('--x', x.toFixed(1) + 'px'); st.setProperty('--y', y.toFixed(1) + 'px'); st.setProperty('--r', r.toFixed(2) + 'deg');
    }
    raf = running ? requestAnimationFrame(frame) : 0;
  };
  let raf = 0, running = false;
  const start = () => { if (!running) { running = true; last = performance.now(); raf = requestAnimationFrame(frame); } };
  const stop = () => { running = false; cancelAnimationFrame(raf); raf = 0; };
  new IntersectionObserver(es => es[0].isIntersecting && !document.hidden ? start() : stop()).observe(v);
  document.addEventListener('visibilitychange', () => document.hidden ? stop() : (v.getBoundingClientRect().bottom > 0 && start()));

  /* puxar o fio: arrastar com o mouse ou deslizar o dedo; mais de 6 px de arraste cancela o clique */
  v.addEventListener('pointerdown', e => {
    if (e.button) return;
    drag = { x: e.clientX, t: performance.now(), id: e.pointerId, cap: false }; moved = 0; vel = 0;
  });
  v.addEventListener('pointermove', e => {
    const now = performance.now();
    if (e.pointerType === 'mouse' && !drag) {
      if (now - pt < 200) pvx = (e.clientX - v.getBoundingClientRect().left - px) / Math.max(.008, (now - pt) / 1000) * .05;
      px = e.clientX - v.getBoundingClientRect().left; pt = now;
    }
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x, dts = Math.max(.008, (now - drag.t) / 1000);
    moved += Math.abs(dx);
    if (moved > 6 && !drag.cap) { drag.cap = true; v.setPointerCapture(e.pointerId); v.classList.add('vr-drag'); }
    s -= dx; vel = vel * .6 + (-dx / dts) * .4;
    drag.x = e.clientX; drag.t = now;
  });
  const end = e => {
    if (!drag || (e && e.pointerId !== drag.id)) return;
    if (performance.now() - drag.t > 90) vel = 0;           // soltou parado: sem arremesso
    vel = Math.max(-2600, Math.min(2600, vel));
    drag = null; v.classList.remove('vr-drag');
  };
  v.addEventListener('pointerup', end); v.addEventListener('pointercancel', end);
  v.addEventListener('click', e => { if (moved > 6) { e.preventDefault(); e.stopPropagation(); moved = 0; } }, true);
  v.addEventListener('dragstart', e => e.preventDefault());
  v.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') hover = true; });
  v.addEventListener('pointerleave', () => { hover = false; px = -1e4; });

  /* rolagem horizontal (trackpad, shift + roda) também puxa o fio; a vertical segue rolando a página */
  v.addEventListener('wheel', e => {
    const d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : (e.shiftKey ? e.deltaY : 0);
    if (!d) return;
    e.preventDefault(); s += d; vel = vel * .7 + d * 6 * .3;
  }, { passive: false });

  /* teclado: o cartão focado vem para dentro da tela */
  v.addEventListener('focusin', e => {
    const o = S.find(o => o.st === e.target.closest('.st')); if (!o) return;
    const x = ((o.base - s) % L + L) % L - lead;
    if (x < 24) s -= 24 - x + W * .2; else if (x + o.w > W - 24) s += x + o.w - W + 24 + W * .2;
    vel = 0;
  });
  v.addEventListener('scroll', () => { v.scrollLeft = 0; });

  measure();
  let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(measure, 120); });
  document.fonts && document.fonts.ready.then(measure);
  start();
})();
