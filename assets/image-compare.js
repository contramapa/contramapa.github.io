/* ImageCompare · comparador deslizante do contramapa 🗺️↔️🗺️
   Adaptado do bloco "Image compare" do Bencho (https://bencho.dev),
   licença MIT, Copyright (c) 2026 Lorenzo Cabra. Texto completo da
   licença em fonte/bencho/LICENSE; o original em React, só como
   referência, em fonte/bencho/ImageCompare.tsx.

   O que mudou na adaptação (2026-12-10, contramapa):
   · JavaScript puro, sem React: o site é HTML estático gerado por
     fonte/build.py. O estado que era useState/useRef virou variáveis
     de fechamento, e render() faz o que o React fazia a cada setP.
   · O quadro mede o próprio tamanho (ResizeObserver) em vez de
     W x H fixos, porque a coluna do site muda de largura.
   · Movimento reduzido, Home/End, toque que não trava a rolagem,
     aria-valuetext e troca de imagens (setImages) para os botões de
     tempo. Cada mudança tem comentário no ponto em que entra.
   Os comentários em inglês são os do original, mantidos como estão:
   eles explicam por que os números são o que são. */

/* ══ Image compare ════════════════════════════════════════
   One picture, two states of it, and a line to drag across.
   Left of the line is the raw shot, right of it the edit. Drag
   slowly and it stays where you leave it; flick it and it
   glides to the edge you threw it at.

   ── TWO PICTURES, ONE FRAME ─────────────────────────────
   The x-ray and the colour photograph are the same scene at the
   same size, so the two halves line up exactly and the line
   reads as seeing through the picture.
   (contramapa: aqui são dois mapas do mesmo layout, mesma escala,
   mesma base e mesmo enquadramento, população branca à esquerda e
   negra à direita, então os distritos e hexágonos ficam em registro.)

   ── THE LINE IS JELLY ───────────────────────────────────
   The knob is exactly where the finger is; the two ends of the
   line are not. They follow it on an under-damped spring, so a
   hard swing leaves them behind and the line bows into a curve,
   then wobbles straight when you stop. The before layer is cut
   along the SAME curve — clip-path: path(), in the block's own
   pixels — so the picture's edge bends with the line rather than
   the line bending over a straight cut.

   ── THE LAYERS DRIFT ────────────────────────────────────
   The back layer moves a few pixels against the line as it
   goes, so the wipe reads as two sheets with depth between them
   rather than a mask sliding over a flat picture.
   (contramapa: o deslocamento fica desligado, como no CSS do
   original, porque os dois mapas precisam ficar em registro.) */

(() => {
  const W = 270;
  const H = 360;
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  /* contramapa: quem pede menos movimento não vê a mola nem o deslize;
     a linha vai direto para onde foi mandada */
  const calm = matchMedia('(prefers-reduced-motion: reduce)');

  function ImageCompare(box, {
    /* show the Before and After tags */
    labels = true,
    corner = 14, // raio-cartao do design system (--r)
    tags = [box.dataset.tagA || 'Before', box.dataset.tagB || 'After'],
  } = {}) {
    let p = 0.5;
    let bend = 0;
    let cur = 0.5;
    let target = null;
    /* the ends of the line, and how fast they are moving */
    const ends = { x: 0.5, v: 0 };
    let raf = 0;
    let drag = null;
    let w = W, h = H;

    const before = box.querySelector('.cmp-before');
    const line = box.querySelector('.cmp-line');
    const path = line.querySelector('path');
    const grip = box.querySelector('.cmp-grip');
    const tagEls = box.querySelectorAll('.cmp-tag');
    if (labels) { tagEls[0].textContent = tags[0]; tagEls[1].textContent = tags[1]; }
    else tagEls.forEach(t => t.remove());
    box.style.borderRadius = clamp(corner, 0, 28) + 'px';

    /* contramapa: o que o React desenhava a cada setP e setBend */
    const render = () => {
      /* the line as a curve: ends at x - bend, and a control point at
         x + bend so the curve passes exactly through the knob */
      const x = p * w;
      const top = x - bend;
      const curve = `M ${top.toFixed(2)} 0 Q ${(x + bend).toFixed(2)} ${h / 2} ${top.toFixed(2)} ${h}`;
      const cut = `path("M 0 0 L ${top.toFixed(2)} 0 Q ${(x + bend).toFixed(2)} ${h / 2} ${top.toFixed(2)} ${h} L 0 ${h} Z")`;
      before.style.clipPath = cut;
      path.setAttribute('d', curve);
      grip.style.left = x + 'px';
      box.style.setProperty('--p', p);
      const n = Math.round(p * 100);
      box.setAttribute('aria-valuenow', n);
      /* contramapa: o leitor de tela diz o que se vê, não só um número */
      box.setAttribute('aria-valuetext', `${n}% ${tags[0]}, ${100 - n}% ${tags[1]}`);
      if (labels) {
        /* on or off, not a fade (2026-11-20): each label goes the moment
           the line reaches it, and comes back once the line has passed */
        tagEls[0].toggleAttribute('data-off', p < 0.3);
        tagEls[1].toggleAttribute('data-off', p > 0.7);
      }
    };

    /* contramapa: o quadro segue a largura da coluna, e a curva e o
       recorte são feitos em pixels do próprio quadro */
    const measure = () => {
      const r = box.getBoundingClientRect();
      if (!r.width) return;
      w = r.width; h = r.height;
      line.setAttribute('width', w); line.setAttribute('height', h);
      line.setAttribute('viewBox', `0 0 ${w} ${h}`);
      render();
    };

    /* one loop for both motions: the glide toward a target, and
       the ends catching up with the middle. It stops itself once
       everything is still. */
    const loop = () => {
      if (raf) return;
      let prev = performance.now();
      const step = t => {
        const dt = Math.min(0.033, (t - prev) / 1000);
        prev = t;
        if (target !== null) {
          cur += (target - cur) * (1 - Math.pow(0.0004, dt));
          if (Math.abs(target - cur) < 0.0005) { cur = target; target = null; }
        }
        /* the jelly: a spring from the ends to the middle, damped
           firmly enough that it flexes and settles without a wobble */
        const e = ends;
        e.v += ((cur - e.x) * 620 - e.v * 44) * dt;
        e.x += e.v * dt;
        p = cur;
        bend = clamp((cur - e.x) * w * 0.5, -9, 9);
        const still = target === null && Math.abs(cur - e.x) < 0.0006 && Math.abs(e.v) < 0.002;
        if (still) { e.x = cur; e.v = 0; bend = 0; raf = 0; render(); return; }
        render();
        raf = requestAnimationFrame(step);
      };
      raf = requestAnimationFrame(step);
    };
    /* contramapa: com movimento reduzido, sem deslize e sem mola */
    const jump = v => { target = null; cur = p = ends.x = v; ends.v = 0; bend = 0; render(); };
    const glide = to => { if (calm.matches) return jump(to); target = to; loop(); };
    /* under the finger: the knob is drawn this frame, not the next —
       only the ends are left to the loop */
    const place = v => { if (calm.matches) return jump(v); target = null; cur = v; p = v; render(); loop(); };

    const at = cx => {
      const r = box.getBoundingClientRect();
      return clamp((cx - r.left) / r.width, 0, 1);
    };

    box.addEventListener('pointerdown', e => {
      if (e.button > 0) return;
      try { box.setPointerCapture(e.pointerId); } catch { /* a scripted pointer */ }
      const v = at(e.clientX);
      drag = { v: 0, t: performance.now(), last: v, x0: e.clientX, y0: e.clientY, live: e.pointerType !== 'touch' };
      box.toggleAttribute('data-held', true);
      /* contramapa: no toque, o mapa ocupa quase a tela toda; esperar o
         primeiro movimento deixa o dedo rolar a página por cima dele
         (touch-action: pan-y) sem que a linha pule para onde tocou */
      if (drag.live) glide(v);
    });
    box.addEventListener('pointermove', e => {
      const d = drag;
      if (!d) return;
      if (!d.live) {
        const dx = Math.abs(e.clientX - d.x0), dy = Math.abs(e.clientY - d.y0);
        if (dx < 4 && dy < 4) return;
        if (dy > dx) { drag = null; box.removeAttribute('data-held'); return; }
        d.live = true;
      }
      const v = at(e.clientX);
      const now = performance.now();
      d.v = (v - d.last) / Math.max(1, now - d.t);
      d.t = now;
      d.last = v;
      place(v);
    });
    box.addEventListener('pointerup', e => {
      const d = drag;
      drag = null;
      box.removeAttribute('data-held');
      try { box.releasePointerCapture(e.pointerId); } catch { /* never captured */ }
      /* contramapa: um toque sem arrastar ainda leva a linha até ali */
      if (d && !d.live) { glide(at(e.clientX)); return; }
      /* a flick carries it to the edge it was thrown at
         (contramapa: menos com movimento reduzido, em que um arremesso
         faria a linha saltar para a borda sem aviso) */
      if (d && Math.abs(d.v) > 0.0025 && !calm.matches) {
        glide(d.v > 0 ? 1 : 0);
      }
    });
    box.addEventListener('pointercancel', () => { drag = null; box.removeAttribute('data-held'); });
    box.addEventListener('keydown', e => {
      if (e.key === 'ArrowLeft') { e.preventDefault(); glide(clamp((target ?? cur) - 0.1, 0, 1)); }
      if (e.key === 'ArrowRight') { e.preventDefault(); glide(clamp((target ?? cur) + 0.1, 0, 1)); }
      /* contramapa: as teclas que um slider também atende */
      if (e.key === 'Home') { e.preventDefault(); glide(0); }
      if (e.key === 'End') { e.preventDefault(); glide(1); }
    });

    if ('ResizeObserver' in window) new ResizeObserver(measure).observe(box);
    addEventListener('resize', measure);
    measure();

    return {
      /* contramapa: troca os dois mapas (botões 30 · 60 · 90 min) sem
         mexer na posição da linha */
      setImages(a, b) {
        const [ia, ib] = [before.querySelector('img'), box.querySelector('.cmp-after')];
        for (const [el, im] of [[ia, a], [ib, b]]) {
          if (im.srcset) el.srcset = im.srcset; else el.removeAttribute('srcset');
          el.src = im.src; el.alt = im.alt;
        }
      },
    };
  }

  window.ImageCompare = ImageCompare;
  document.querySelectorAll('[data-image-compare]').forEach(el => { el.imageCompare = ImageCompare(el); });
})();
