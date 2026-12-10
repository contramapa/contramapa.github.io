/* contramapa · recursos de leitura (2026-12-10) 🧰
   1. barra de cada prancha: copiar link, copiar referência ABNT com a data de hoje
   2. zoom e arraste no mapa ampliado (dedos, roda do mouse, duplo clique, teclado)
   3. botão da versão preta no cabeçalho */

/* ── 1. ferramentas das pranchas ── */
{
  const MESES = ['jan.', 'fev.', 'mar.', 'abr.', 'maio', 'jun.', 'jul.', 'ago.', 'set.', 'out.', 'nov.', 'dez.'];
  const d = new Date();
  const hoje = `${d.getDate()} ${MESES[d.getMonth()]} ${d.getFullYear()}.`;
  document.querySelectorAll('.mt-hoje').forEach(s => { s.textContent = hoje; });

  const copia = async (txt, bar, msg) => {
    try { await navigator.clipboard.writeText(txt); }
    catch (e) {
      const t = document.createElement('textarea'); t.value = txt; t.style.position = 'fixed'; t.style.opacity = '0';
      document.body.appendChild(t); t.select(); try { document.execCommand('copy'); } catch (e2) {} t.remove();
    }
    const ok = bar && bar.querySelector('.mt-ok');
    if (ok) { ok.textContent = msg; clearTimeout(ok._t); ok._t = setTimeout(() => { ok.textContent = ''; }, 2400); }
  };
  document.querySelectorAll('.mt').forEach(bar => {
    const link = bar.querySelector('[data-link]');
    if (link) link.addEventListener('click', () => copia(new URL(link.dataset.link, location.href).href, bar, 'Link copiado'));
    const ref = bar.querySelector('[data-copiar]');
    if (ref) ref.addEventListener('click', () => copia(bar.querySelector('.mt-ref').dataset.ref + ' ' + hoje, bar, 'Referência copiada'));
  });
}

/* ── 2. zoom e arraste no mapa ampliado ── */
{
  const lb = document.getElementById('lb');
  const img = document.getElementById('lb-img');
  if (lb && img) {
    const MIN = 1, MAX = 5;
    let s = 1, x = 0, y = 0;
    const pts = new Map();
    let pinch = null, drag = null;
    const aplica = () => {
      if (s <= MIN) { s = MIN; x = 0; y = 0; }
      /* não deixa o mapa fugir da tela */
      const r = img.getBoundingClientRect();
      const w = r.width / s, h = r.height / s;
      const mx = Math.max(0, (w * s - innerWidth) / 2 + 40), my = Math.max(0, (h * s - innerHeight) / 2 + 40);
      x = Math.min(mx, Math.max(-mx, x)); y = Math.min(my, Math.max(-my, y));
      img.style.transform = `translate(${x}px, ${y}px) scale(${s})`;
      lb.classList.toggle('zoom', s > 1);
    };
    /* zoom em volta de um ponto da tela (cx, cy) */
    const zoom = (ns, cx = innerWidth / 2, cy = innerHeight / 2) => {
      ns = Math.min(MAX, Math.max(MIN, ns));
      const ox = cx - innerWidth / 2, oy = cy - innerHeight / 2;
      x = ox - (ox - x) * ns / s; y = oy - (oy - y) * ns / s; s = ns;
      aplica();
    };
    const zera = () => { s = 1; x = 0; y = 0; img.style.transform = ''; lb.classList.remove('zoom'); };

    /* botões: aproximar, afastar, tamanho inteiro */
    const bar = document.createElement('div');
    bar.className = 'lb-z';
    bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', 'Zoom do mapa');
    bar.innerHTML = '<button type="button" data-z="+" aria-label="Aproximar">+</button>'
      + '<button type="button" data-z="-" aria-label="Afastar">−</button>'
      + '<button type="button" data-z="0">Mapa inteiro</button>';
    lb.appendChild(bar);
    bar.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      if (b.dataset.z === '+') zoom(s * 1.6); else if (b.dataset.z === '-') zoom(s / 1.6); else zera();
    });

    /* sem o arrasto nativo de imagem do navegador, que cancela os eventos de ponteiro */
    img.draggable = false;
    img.addEventListener('dragstart', e => e.preventDefault());
    img.addEventListener('wheel', e => { e.preventDefault(); zoom(s * Math.exp(-e.deltaY * 0.0015), e.clientX, e.clientY); }, { passive: false });
    img.addEventListener('dblclick', e => { s > 1 ? zera() : zoom(2.5, e.clientX, e.clientY); });
    img.addEventListener('pointerdown', e => {
      img.setPointerCapture(e.pointerId);
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pts.size === 2) {
        const [a, b] = [...pts.values()];
        pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), s }; drag = null;
      } else if (pts.size === 1) drag = { x: e.clientX - x, y: e.clientY - y };
    });
    img.addEventListener('pointermove', e => {
      if (!pts.has(e.pointerId)) return;
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pinch && pts.size === 2) {
        const [a, b] = [...pts.values()];
        zoom(pinch.s * Math.hypot(a.x - b.x, a.y - b.y) / pinch.d, (a.x + b.x) / 2, (a.y + b.y) / 2);
      } else if (drag && s > 1) { x = e.clientX - drag.x; y = e.clientY - drag.y; aplica(); }
    });
    const solta = e => {
      pts.delete(e.pointerId);
      if (pts.size < 2) pinch = null;
      if (pts.size === 1) { const p = [...pts.values()][0]; drag = { x: p.x - x, y: p.y - y }; }
      if (!pts.size) drag = null;
    };
    img.addEventListener('pointerup', solta);
    img.addEventListener('pointercancel', solta);
    /* clique no mapa com zoom não fecha a janela */
    img.addEventListener('click', e => e.stopPropagation());
    lb.addEventListener('keydown', e => {
      if (e.key === '+' || e.key === '=') { e.preventDefault(); zoom(s * 1.4); }
      else if (e.key === '-') { e.preventDefault(); zoom(s / 1.4); }
      else if (e.key === '0') { e.preventDefault(); zera(); }
      else if (s > 1 && e.key.startsWith('Arrow')) {
        e.preventDefault();
        const k = 60; if (e.key === 'ArrowLeft') x += k; if (e.key === 'ArrowRight') x -= k; if (e.key === 'ArrowUp') y += k; if (e.key === 'ArrowDown') y -= k;
        aplica();
      }
    });
    lb.addEventListener('close', zera);
    img.addEventListener('load', zera);
  }
}

/* ── 3. versão preta ── */
{
  const raiz = document.documentElement;
  const b = document.querySelector('.tema-b');
  if (b) {
    const marca = () => {
      const preta = raiz.dataset.tema === 'preta';
      b.setAttribute('aria-pressed', String(preta));
      const t = preta ? 'Versão clara' : 'Versão preta';
      b.setAttribute('aria-label', t); b.title = t;
    };
    marca();
    b.addEventListener('click', () => {
      const preta = raiz.dataset.tema !== 'preta';
      if (preta) raiz.dataset.tema = 'preta'; else delete raiz.dataset.tema;
      try { localStorage.setItem('tema', preta ? 'preta' : 'clara'); } catch (e) {}
      marca();
    });
  }
}
