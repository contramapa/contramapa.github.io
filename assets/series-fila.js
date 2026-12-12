/* ───────── Séries em fila (início) 🔢 ─────────
   Um número ativo por vez. Avança sozinho quando a seção está na tela (barra de tempo no topo do ativo),
   para com o mouse ou o foco em cima e de vez quando a pessoa escolhe um número. Sem avanço com reduced-motion. */
{
  const sx = document.querySelector('[data-sx]');
  if (sx) {
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const its = [...sx.querySelectorAll('.sx-i')];
    const bts = its.map(i => i.querySelector('.sx-n'));
    let cur = -1;
    /* desloca a fila para o ativo e seu texto caberem inteiros, com um ou dois números antes à vista */
    const place = () => {
      const nw = bts[0].offsetWidth, pw = its[0].querySelector('.sx-in').offsetWidth, cs = getComputedStyle(sx), vw = sx.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      const tw = its.length * nw + pw, x = cur * nw, antes = vw > 900 ? 2 : .5;
      let tx = Math.min(-(x - antes * nw), vw - (x + nw + pw));
      tx = Math.max(Math.min(tx, 0), Math.min(0, vw - tw));
      sx.style.setProperty('--tx', Math.round(tx) + 'px');
    };
    const go = (i, manual) => {
      i = (i + its.length) % its.length;
      if (manual) sx.classList.remove('auto');
      if (i === cur) return;
      its.forEach((el, k) => { el.classList.toggle('on', k === i); bts[k].setAttribute('aria-expanded', String(k === i)); });
      cur = i; place(); sx.scrollLeft = 0; /* foco no botão não pode rolar a caixa por dentro */
    };
    bts.forEach((b, i) => {
      b.addEventListener('click', () => go(i, true));
      b.addEventListener('keydown', e => {
        const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
        if (!d) return;
        e.preventDefault(); go(cur + d, true); bts[cur].focus({ preventScroll: true });
      });
    });
    /* barra de tempo cheia: próximo da fila (só no modo automático) */
    sx.addEventListener('animationend', e => { if (sx.classList.contains('auto') && e.target === its[cur]) go(cur + 1); });
    /* arrastar no celular: esquerda avança, direita volta */
    let x0 = null, y0 = 0;
    sx.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
    sx.addEventListener('touchend', e => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.3) go(cur + (dx < 0 ? 1 : -1), true);
    }, { passive: true });
    new IntersectionObserver(es => es.forEach(e => sx.classList.toggle('vis', e.isIntersecting)), { threshold: .35 }).observe(sx);
    addEventListener('resize', place, { passive: true });
    /* aviso de estreia (Série 2): some sozinho no horário de data-ate ⏳ */
    sx.querySelectorAll('.sx-emb[data-ate]').forEach(p => {
      const falta = Date.parse(p.dataset.ate) - Date.now();
      if (!(falta > 0)) p.remove(); else if (falta < 2147483647) setTimeout(() => p.remove(), falta + 500);
    });
    if (!reduce) sx.classList.add('auto');
    go(0);
    if (document.fonts) document.fonts.ready.then(place);
  }
}
