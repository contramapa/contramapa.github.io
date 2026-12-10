/* Prévia animada no menu (pedido do Luiz, 2026-12-10). 🎞️
   Mouse: abre ao parar sobre Mapas, Séries ou Oficinas e fecha ao sair (com folga). Teclado: o foco no link
   abre, Tab entra nos quadros, Esc fecha e volta ao link. Celular e toque: nada muda (o CSS nem mostra o cartão).
   Imagens: só carregam quando o cartão abre (e a seguinte de cada quadro um pouco antes da vez dela).
   Movimento reduzido: sem troca de imagem. Embargo: miniatura desfocada até a data, depois a nítida. */
(() => {
  const pode = matchMedia('(hover: hover) and (pointer: fine) and (min-width: 901px)');
  const reduz = matchMedia('(prefers-reduced-motion: reduce)');
  const nvs = [...document.querySelectorAll('[data-pv]')];
  if (!nvs.length) return;

  // embargo vencido: troca a miniatura desfocada pela nítida e tira o selo
  const livre = q => {
    const t = Date.parse(q.dataset.pvAte);
    return isNaN(t) || Date.now() >= t;
  };
  const solta = q => {
    q.classList.remove('pv-emb'); q.removeAttribute('data-pv-ate');
    q.querySelectorAll('.pv-selo').forEach(s => s.remove());
    q.querySelectorAll('img[data-livre]').forEach(im => { im.dataset.src = im.dataset.livre; if (im.getAttribute('src')) im.src = im.dataset.livre; im.removeAttribute('data-livre'); });
  };
  document.querySelectorAll('.pv-q[data-pv-ate]').forEach(q => { if (livre(q)) solta(q); });

  const carrega = im => { if (im && !im.getAttribute('src') && im.dataset.src) im.src = im.dataset.src; };
  let aberto = null;

  nvs.forEach(nv => {
    const link = nv.querySelector(':scope > a'), card = nv.querySelector('.pv');
    const quadros = [...card.querySelectorAll('.pv-q')];
    let tAbre = 0, tFecha = 0, ciclos = [], calado = false;

    // cada imagem entra em preto e branco e, no meio da vez dela, ganha a cor do post (pedido do Luiz, 2026-12-10).
    // Mapas voltam às próprias cores (já são as do post); fotos ganham um banho da cor do post (.foto + .pv-tint).
    const pinta = (q, f) => { q.classList.remove('cor'); q.classList.toggle('foto', !!(f && f.dataset.foto != null)); };
    const gira = () => {
      ciclos.forEach(clearInterval); ciclos = [];
      quadros.forEach(q => pinta(q, q.querySelector('.pv-im > .on')));
      if (reduz.matches) { quadros.forEach(q => q.classList.add('cor')); return; }
      quadros.forEach((q, i) => {
        const fs = [...q.querySelectorAll('.pv-im > img, .pv-im > .pv-f')];
        let k = Math.max(0, fs.findIndex(f => f.classList.contains('on')));
        carrega(fs[(k + 1) % fs.length]);
        // cada quadro no seu ritmo, para a colagem não trocar tudo de uma vez
        const passo = 3400 + i * 450;
        const colore = () => ciclos.push(setTimeout(() => { if (aberto === nv) q.classList.add('cor'); }, Math.round(passo * 0.38)));
        ciclos.push(setTimeout(() => {
          if (aberto !== nv) return;
          colore();
          ciclos.push(setInterval(() => {
            if (fs.length > 1) {
              fs[k].classList.remove('on');
              k = (k + 1) % fs.length;
              fs[k].classList.add('on');
              carrega(fs[(k + 1) % fs.length]);
            } else { fs[k].classList.remove('on'); void fs[k].offsetWidth; fs[k].classList.add('on'); }
            pinta(q, fs[k]); colore();
          }, passo));
        }, 250 + i * 380));
      });
    };
    const abre = () => {
      clearTimeout(tFecha); clearTimeout(tAbre);
      if (aberto === nv) return;
      if (aberto) aberto._fecha(true);
      quadros.forEach(q => carrega(q.querySelector('.pv-im > img.on')));
      // perto da borda da tela, o cartão desliza para dentro (a pontinha continua apontando para o link)
      const r = link.getBoundingClientRect(), meio = r.left + r.width / 2, w = card.offsetWidth / 2, m = 12;
      card.style.setProperty('--dx', Math.round(Math.min(0, innerWidth - m - (meio + w)) + Math.max(0, m - (meio - w))) + 'px');
      nv.classList.add('open'); aberto = nv; gira();
    };
    const fecha = (ja) => {
      clearTimeout(tAbre); clearTimeout(tFecha);
      const f = () => { nv.classList.remove('open'); ciclos.forEach(clearInterval); quadros.forEach(q => q.classList.remove('cor')); ciclos = []; if (aberto === nv) aberto = null; };
      if (ja) f(); else tFecha = setTimeout(f, 240);
    };
    nv._fecha = fecha;

    nv.addEventListener('pointerenter', e => { if (e.pointerType !== 'mouse' || !pode.matches) return; calado = false; clearTimeout(tFecha); tAbre = setTimeout(abre, 110); });
    nv.addEventListener('pointerleave', e => { if (e.pointerType !== 'mouse' || !pode.matches) return; clearTimeout(tAbre); fecha(false); });
    nv.addEventListener('focusin', () => { if (pode.matches && !calado) abre(); });
    nv.addEventListener('focusout', e => { if (!nv.contains(e.relatedTarget)) { calado = false; fecha(true); } });
    nv.addEventListener('keydown', e => {
      if (e.key === 'Escape' && nv.classList.contains('open')) { e.preventDefault(); fecha(true); calado = true; link.focus({ preventScroll: true }); }
    });
    // depois do Esc o foco volta ao link sem reabrir; seta para baixo reabre e entra no primeiro quadro
    link.addEventListener('keydown', e => { if (e.key === 'ArrowDown' && pode.matches) { e.preventDefault(); calado = false; abre(); const q = card.querySelector('a'); q && q.focus(); } });
  });

  // ao chegar perto do menu, adianta só a primeira imagem de cada quadro (poucos KB)
  const nav = nvs[0].closest('.nav');
  nav && nav.addEventListener('pointerenter', () => {
    if (!pode.matches) return;
    document.querySelectorAll('.pv-im > img.on').forEach(carrega);
  }, { once: true });
  document.addEventListener('pointerdown', e => { if (aberto && !aberto.contains(e.target)) aberto._fecha(true); });
})();
