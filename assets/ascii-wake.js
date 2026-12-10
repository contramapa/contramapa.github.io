/*!
 * ASCIIWake: porta em JavaScript puro do componente "ASCII wake" do Bencho.
 * Original em React/TypeScript (AsciiWake.tsx), licença MIT: https://bencho.dev/licence
 * Copyright (c) Bencho (bencho.dev)
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy of this
 * software and associated documentation files (the "Software"), to deal in the Software
 * without restriction, including without limitation the rights to use, copy, modify,
 * merge, publish, distribute, sublicense, and/or sell copies of the Software, and to
 * permit persons to whom the Software is furnished to do so, subject to the following
 * conditions: The above copyright notice and this permission notice shall be included in
 * all copies or substantial portions of the Software.
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
 * INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR
 * PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE
 * FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
 * OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
 * DEALINGS IN THE SOFTWARE.
 *
 * Adaptação para o contramapa (2026-12-10): sem React (o site é HTML estático), com o
 * Ananse Ntontan no lugar do cubo, tamanho do bloco por instância, respeito a
 * prefers-reduced-motion e queda limpa para o símbolo em máscara CSS se o canvas falhar.
 * Os comentários em inglês são do original e foram mantidos de propósito: dizem por que
 * os números são o que são. Os comentários em português são da adaptação.
 */
(() => {
'use strict';

/* ══ ASCII wake ═══════════════════════════════════════════
   A cube drawn in ink dots, the dots shrinking toward
   its edge like a halftone. The pointer drags a wake through it:
   right under the hand the characters thicken to their densest
   and stay that way while the hand rests, and
   along the path it came from they thin back out, @ to # to + to
   a dot, as the wake cools. The glyphs lean toward the hand while
   it is near. Press and a ring goes out from the press.

   ── A GRID OF NUMBERS, THEN A RAMP ──────────────────────
   Every cell holds one number. The hand adds to it along the
   line it moved,
   so a fast stroke leaves no gaps; every frame the whole grid
   cools by the same fraction. The number picks a character off
   a ramp of glyphs, lightest to densest. That is the whole
   effect — the same field-then-palette idea as the Heat map,
   with characters where the heat map has colours.

   ── THE SHIMMER ─────────────────────────────────────────
   A cell that is in the wake picks its glyph with a little
   noise, re-dealt every few frames, so the warm part of the wake
   flickers between neighbouring characters the way a terminal
   redraw does. The cold field never flickers. */

/* no original, W e H eram constantes (360 x 240). Aqui são as unidades próprias do bloco,
   escolhidas por instância (o Ananse do início usa um quadrado 240 x 240); o tamanho na tela
   vem do CSS e tudo é escalado, então os números abaixo continuam valendo nessas unidades. */
const W0 = 360;
const H0 = 240;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

/* lightest to densest; the first is always a blank */
const RAMPS = {
  Classic: [' ', '.', ':', '-', '=', '+', '*', '#', '%', '@'],
  Blocks: [' ', '·', '░', '▒', '▓', '█'],
  Dots: [' ', '·', '•', '●'],
  Binary: [' ', '.', ':', '0', '1'],
};

/* ── the shape: a cube, seen corner on ──────────────────────
   A solid, perfectly symmetric shape: three faces of an isometric
   cube make a hexagon, lit from above so each face has its own
   strength — the top brightest, the left in half light, the right
   in shade — with a little gradient across each for depth and a
   crisp line where two faces meet. Returns the dot size directly,
   0 to 1, so the halftone is dense right to the outline.

   The dots are the ink, so which face is dense depends on the page:
   on dark the dots are light and the lit top is the dense one; on
   light they are dark, so it is printed like a halftone — the lit top
   sparse, the shaded side dense. `lit` is the dot size for a face's
   light: the same value, read the right way round for the page. */
/* o cubo continua disponível (shape: 'cubo'), para comparar com o original */
const CUBE = 112;
function cube(x, y, dark) {
  /* no face lighter than a third of a full dot: the faintest still
     reads as a face, and is still a field the wake can write on */
  const lit = (v) => 0.35 + 0.65 * clamp(dark ? v : 1.09 - v, 0, 1);
  const R = CUBE;
  const c = Math.cos(Math.PI / 6) * R, h = R / 2;
  /* the corners: top, upper right, bottom, lower left, upper left; the middle is 0,0 */
  const T = [0, -R], UR = [c, -h], B = [0, R], LL = [-c, h], UL = [-c, -h];
  /* where (x, y) sits in a face spanned from o along a and b: s, t in 0..1 when inside */
  const along = (o, p, q) => {
    const ax = p[0] - o[0], ay = p[1] - o[1], bx = q[0] - o[0], by = q[1] - o[1];
    const dx = x - o[0], dy = y - o[1];
    const det = ax * by - ay * bx;
    return [(dx * by - dy * bx) / det, (ax * dy - ay * dx) / det];
  };
  const inside = ([s, t]) => s >= 0 && s <= 1 && t >= 0 && t <= 1;
  /* the seams: a bright line where two faces meet, and the outline */
  const seam = (v) => (v < 0.045 ? 1 : 0);
  const top = along(T, UR, UL);
  if (inside(top)) {
    const [s, t] = top;
    return seam(1 - s) || seam(1 - t) ? 1 : lit(0.96 - 0.1 * (s + t) / 2);
  }
  const left = along(UL, [0, 0], LL);
  if (inside(left)) {
    const [s, t] = left;
    return seam(s) ? 1 : lit(0.56 - 0.12 * t);
  }
  const right = along([0, 0], UR, B);
  if (inside(right)) {
    const [s, t] = right;
    return seam(s) || seam(t) ? 1 : lit(0.13 - 0.05 * s);
  }
  return 0;
}

/* ── a forma do contramapa: o Ananse Ntontan ──────────────
   No lugar da conta do cubo, o SVG do símbolo é desenhado uma vez
   num canvas fora da tela e cada célula lê duas coisas dele:
   quanto da célula a forma cobre (para saber se a célula entra) e a
   cobertura média numa roda de ~1,6 célula em volta (para o tamanho
   do ponto). A roda larga faz os pontos encolherem perto da borda,
   como na meia-tinta do cubo, e ficarem cheios no meio dos braços.
   O piso de 0,35 é o mesmo do cubo: o ponto mais fraco ainda lê
   como forma e ainda é campo onde o rastro escreve. */
const RES = 320;
function rasterize(img) {
  const off = document.createElement('canvas');
  off.width = off.height = RES;
  const g = off.getContext('2d', { willReadFrequently: true });
  g.drawImage(img, 0, 0, RES, RES);
  const px = g.getImageData(0, 0, RES, RES).data;
  /* tabela somada (integral) do alfa: média de qualquer retângulo em tempo constante */
  const S = new Float64Array((RES + 1) * (RES + 1));
  for (let y = 0; y < RES; y++) {
    let row = 0;
    for (let x = 0; x < RES; x++) {
      row += px[(y * RES + x) * 4 + 3] / 255;
      S[(y + 1) * (RES + 1) + x + 1] = S[y * (RES + 1) + x + 1] + row;
    }
  }
  /* média do alfa num retângulo em coordenadas 0..1 do símbolo */
  return (x0, y0, x1, y1) => {
    const a = clamp(Math.floor(x0 * RES), 0, RES), b = clamp(Math.ceil(x1 * RES), 0, RES);
    const c = clamp(Math.floor(y0 * RES), 0, RES), d = clamp(Math.ceil(y1 * RES), 0, RES);
    const n = (b - a) * (d - c);
    if (n <= 0) return 0;
    const L = RES + 1;
    return (S[d * L + b] - S[c * L + b] - S[d * L + a] + S[c * L + a]) / n;
  };
}

/* the face is the system's own monospace — nothing downloaded */
const MONO = `ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, monospace`;

/* below this much heat a cell is the field: a dot */
const COLD = 0.04;
/* how long a press's ring takes to spread and fade, s */
const RING_S = 2.2;

/* a stable 0..1 per cell per deal, so the shimmer is noise that
   holds for a few frames rather than flicker every frame */
function hash(k, n) {
  let h = (k * 374761393 + n * 668265263) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

const reduce = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

/* monta o efeito num elemento. Devolve { destroy } ou null se não der (sem canvas 2D).
   O elemento ganha a classe .asc e um <canvas class="asc-canvas">; o tamanho vem do CSS. */
/* o SVG do site só tem viewBox; alguns navegadores não desenham SVG sem largura e altura
   num canvas, então elas são postas no texto antes de virar imagem. Uma promessa por arquivo:
   com vários títulos na página, o símbolo é baixado e lido uma vez só */
const AMOSTRAS = new Map();
function amostra(src) {
  if (!AMOSTRAS.has(src)) {
    AMOSTRAS.set(src, fetch(src).then((r) => (r.ok ? r.text() : Promise.reject(r.status))).then((txt) => new Promise((ok, falha) => {
      txt = txt.replace(/<svg\b(?![^>]*\swidth=)/, `<svg width="${RES}" height="${RES}"`);
      const url = URL.createObjectURL(new Blob([txt], { type: 'image/svg+xml' }));
      const img = new Image();
      img.onload = () => {
        URL.revokeObjectURL(url);
        /* canvas recusou ler os pixels (ou outro erro): fica o símbolo em máscara CSS */
        try { ok(rasterize(img)); } catch (err) { falha(err); }
      };
      img.onerror = (e) => { URL.revokeObjectURL(url); falha(e); };
      img.src = url;
    })));
  }
  return AMOSTRAS.get(src);
}

function mount(root, {
  /* the ramp of glyphs */
  glyphs = 'Classic',
  /* how big a character is, px */
  /* (nas unidades do bloco: com W = 240 e o bloco a 170 px na tela, 9 vira ~6,4 px) */
  size = 10,
  /* how wide the wake is, 0..100 */
  reach = 50,
  /* seconds for the wake to cool */
  trail = 1.2,
  /* how far the glyphs lean toward the hand, 0..100 */
  pull = 40,
  /* peso dos caracteres (o original: 500) */
  weight = 500,
  /* a forma: 'ananse' (padrão) ou 'cubo' (o original) */
  shape = 'ananse',
  /* o SVG do símbolo; por padrão o do próprio site */
  src = new URL('ananse.svg', document.currentScript ? document.currentScript.src : location.href).href,
  /* unidades próprias do bloco */
  W = W0,
  H = H0,
  /* onde o ponteiro é lido: o próprio bloco ou uma área maior em volta (o título inteiro) */
  field = root,
  /* texto para leitores de tela */
  label = 'Ananse Ntontan, símbolo adinkra do contramapa, desenhado em pontos e caracteres que engrossam por onde o ponteiro passa',
  /* chamado quando o canvas está pronto e desenhado (para trocar a máscara CSS pelo canvas) */
  onReady = null,
} = {}) {
  const cv = document.createElement('canvas');
  const g0 = cv.getContext && cv.getContext('2d');
  if (!g0) return null;
  cv.className = 'asc-canvas';
  cv.setAttribute('aria-hidden', 'true');
  root.classList.add('asc');
  root.setAttribute('role', 'img');
  root.setAttribute('aria-label', label);
  root.appendChild(cv);
  const knobs = { glyphs, reach, trail, pull };
  const still = reduce();
  const s = {
    cols: 0, rows: 0, cw: 0, ch: 0, ox: 0, oy: 0, font: '',
    /* the wake, one number per cell */
    heat: new Float32Array(0),
    /* how far inside the shape each cell is, 0 outside to 1 */
    mask: new Float32Array(0),
    /* the hand: where it is, where it was last stamped, and how
       present it is (for the lean, which follows it out) */
    hx: -999, hy: -999, lx: NaN, ly: NaN, near: 0, inside: false,
    /* rings going out from presses */
    rings: [],
    deal: 0, tick: 0,
    raf: 0, ratio: 1,
    /* a amostra do SVG, quando carregar */
    sample: null,
  };

  /* the grid for a character size, cut to the shape */
  const build = () => {
    const c = cv;
    /* o tamanho na tela vem do CSS; o canvas guarda pixels de verdade nessa medida */
    const cssW = root.clientWidth || W;
    const r = Math.min(2, window.devicePixelRatio || 1) * (cssW / W);
    s.ratio = r;
    c.width = Math.max(1, Math.round(W * r));
    c.height = Math.max(1, Math.round(H * r));
    /* which way round the shading reads: is the ink light (a dark page)? */
    const ink = (getComputedStyle(c).color.match(/[\d.]+/g) || [0, 0, 0]).map(Number);
    const dark = (ink[0] * 0.299 + ink[1] * 0.587 + ink[2] * 0.114) > 128;
    /* rows a little tighter than the face's own leading, so the
       resting dots sit on an even grid rather than in stripes */
    s.ch = size * 0.82;
    s.cw = size * 0.62;
    s.cols = Math.floor(W / s.cw - 0.5);
    s.rows = Math.floor(H / s.ch);
    /* (o original usa peso 500; abaixo de ~8 px na tela o traço some e o rastro clareia em vez
       de engrossar, então o bloco pequeno pede peso maior: opção weight) */
    s.font = `${weight} ${size}px ${MONO}`;
    s.heat = new Float32Array(s.cols * s.rows);
    s.mask = new Float32Array(s.cols * s.rows);
    /* the grid centred in the block, whatever is left over split */
    const ox = (s.ox = (W - s.cols * s.cw) / 2), oy = (s.oy = (H - s.rows * s.ch) / 2);
    /* o símbolo ocupa o maior quadrado que cabe no bloco, centrado */
    const side = Math.min(W, H), sx = (W - side) / 2, sy = (H - side) / 2;
    const hw = s.cw / 2 / side, hh = s.ch / 2 / side, rw = hw * 3.2;
    for (let j = 0; j < s.rows; j++) {
      for (let i = 0; i < s.cols; i++) {
        const x = ox + (i + 0.5 + (j & 1) * 0.5) * s.cw - W / 2, y = oy + (j + 0.5) * s.ch - H / 2;
        let m = 0;
        if (shape === 'cubo') m = cube(x * (W0 / W), y * (H0 / H), dark);
        else if (s.sample) {
          const u = (x + W / 2 - sx) / side, v = (y + H / 2 - sy) / side;
          const cov = s.sample(u - hw, v - hh, u + hw, v + hh);
          /* a célula entra se a forma cobre ao menos um quinto dela */
          if (cov > 0.2) m = 0.35 + 0.65 * clamp((s.sample(u - rw, v - rw, u + rw, v + rw) - 0.35) / 0.6, 0, 1);
        }
        s.mask[j * s.cols + i] = m;
      }
    }
  };

  /* heat dropped on the grid in a soft round at a point */
  const stamp = (x, y, rad, amt) => {
    x -= s.ox; y -= s.oy;
    const c0 = Math.max(0, Math.floor((x - rad) / s.cw));
    const c1 = Math.min(s.cols - 1, Math.ceil((x + rad) / s.cw));
    const r0 = Math.max(0, Math.floor((y - rad) / s.ch));
    const r1 = Math.min(s.rows - 1, Math.ceil((y + rad) / s.ch));
    const R2 = rad * rad;
    for (let j = r0; j <= r1; j++) {
      const dy = (j + 0.5) * s.ch - y;
      for (let i = c0; i <= c1; i++) {
        const dx = (i + 0.5) * s.cw - x;
        const q = (dx * dx + dy * dy) / R2;
        if (q >= 1) continue;
        const t = 1 - q;
        const k = j * s.cols + i;
        s.heat[k] = Math.min(1, s.heat[k] + amt * t * t);
      }
    }
  };

  /* the wake's width: one cell's worth at 0, a broad swathe at 100 */
  const radius = () => 12 + (clamp(knobs.reach, 0, 100) / 100) * 58;

  const paint = () => {
    const c = cv;
    if (!s.cols) return;
    const g = c.getContext('2d');
    g.setTransform(s.ratio, 0, 0, s.ratio, 0, 0);
    g.clearRect(0, 0, W, H);
    /* one ink for everything, the theme's own */
    g.fillStyle = getComputedStyle(c).color;
    /* the resting dot: a real circle rather than a full stop, so
       it can be bigger than the face draws one */
    /* a halftone: the dot's AREA follows the density, up to nearly
       touching its neighbours where the shape is fullest */
    const dot = Math.min(s.cw, s.ch) * 0.44;
    g.font = s.font;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    const ramp = RAMPS[knobs.glyphs] || RAMPS.Classic;
    const top = ramp.length - 1;
    /* the lean: up to most of a cell toward the hand, fading with
       distance over twice the wake's width */
    const lean = (clamp(knobs.pull, 0, 100) / 100) * s.near;
    const rad = radius();
    const far = rad * 2;
    const far2 = far * far;
    /* the hand's own heat, worked out fresh each frame rather than
       stored, so it never cools: a hand at rest keeps its patch */
    const R2 = rad * rad;
    /* the rings, as a band that passes rather than heat that stays:
       a press leaves nothing behind it, only the wave going out */
    const rings = s.rings.map((r) => {
      /* slow and smooth: it eases out as it spreads, a soft wide band
         that fades over its whole life rather than snapping off */
      const p = r.t / RING_S;
      const e = 1 - Math.pow(1 - p, 3);
      return { x: r.x, y: r.y, R: 8 + e * 260, amp: 0.6 * (1 - p) * (1 - p) * Math.min(1, p * 6) };
    });
    for (let j = 0; j < s.rows; j++) {
      const y = s.oy + (j + 0.5) * s.ch;
      for (let i = 0; i < s.cols; i++) {
        const k = j * s.cols + i;
        const m = s.mask[k];
        if (m <= 0) continue;
        /* odd rows sit half a cell over: a halftone screen */
        const cx = s.ox + (i + 0.5 + (j & 1) * 0.5) * s.cw;
        let h = s.heat[k];
        if (s.near > 0.002) {
          const q = ((cx - s.hx) ** 2 + (y - s.hy) ** 2) / R2;
          if (q < 1) h = Math.max(h, 0.95 * s.near * (1 - q) * (1 - q));
        }
        for (const r of rings) {
          /* a wide band, so the ring is a soft swell rather than a line */
          const d = (Math.hypot(cx - r.x, y - r.y) - r.R) / 24;
          if (d > -2.5 && d < 2.5) h += r.amp * Math.exp(-d * d);
        }
        /* the faint faces take a little less of the wake, but only a
           little: scaled by the density outright, the lightest face
           never got warm enough to show a glyph at all */
        h *= 0.55 + 0.45 * m;
        const v = Math.min(1, h);
        /* the warm part shimmers, the cold field holds still */
        let u = v * top + 0.5;
        if (h > COLD) u += (hash(k, s.deal) - 0.5) * 1.6 * Math.min(1, h * 2);
        const idx = clamp(Math.floor(u), 1, top);
        let x = cx;
        let yy = y;
        if (lean > 0.002) {
          const dx = s.hx - x, dy = s.hy - yy;
          const d2 = dx * dx + dy * dy;
          if (d2 < far2) {
            const f = 1 - d2 / far2;
            const d = Math.sqrt(d2) || 1;
            /* toward the hand by a share of the gap, never past it */
            const m = Math.min(d * 0.6, 14 * lean * f * f);
            x += (dx / d) * m;
            yy += (dy / d) * m;
          }
        }
        /* cold, or the lightest step: the dot, smaller toward the
           shape's edge, so the wake fades back into the field
           without a glyph popping in or out */
        if (h <= COLD || idx === 1) {
          g.globalAlpha = 1;
          g.beginPath();
          g.arc(x, yy, Math.max(0.45, dot * Math.sqrt(m)), 0, Math.PI * 2);
          g.fill();
          continue;
        }
        g.globalAlpha = 1;
        g.fillText(ramp[idx], x, yy);
      }
    }
    g.globalAlpha = 1;
  };

  /* the loop runs only while the wake is warm or the hand is moving */
  const run = () => {
    if (s.raf || still) return;
    let prev = performance.now();
    const step = (t) => {
      const dt = Math.min(0.05, (t - prev) / 1000);
      prev = t;
      /* the cooling: the same fraction off every cell, so a trail
         of seconds T is down to a twentieth after T */
      const keep = Math.exp((-dt * 3) / Math.max(0.1, knobs.trail));
      let warm = 0;
      for (let k = 0; k < s.heat.length; k++) {
        const h = s.heat[k] * keep;
        s.heat[k] = h < 0.003 ? 0 : h;
        if (h > warm) warm = h;
      }
      /* the rings run outward for RING_S and are gone */
      s.rings = s.rings.filter((r) => (r.t += dt) < RING_S);
      /* the lean follows the hand in and out */
      s.near += ((s.inside ? 1 : 0) - s.near) * (1 - Math.pow(0.004, dt));
      s.tick += dt;
      if (s.tick > 0.07) { s.tick = 0; s.deal++; }
      paint();
      const quiet = warm === 0 && !s.rings.length && Math.abs((s.inside ? 1 : 0) - s.near) < 0.004;
      s.raf = quiet ? 0 : requestAnimationFrame(step);
    };
    s.raf = requestAnimationFrame(step);
  };

  /* the pointer in the block's own units — the wall zooms cards */
  const where = (e) => {
    const r = root.getBoundingClientRect();
    const k = r.width / W;
    return { x: (e.clientX - r.left) / k, y: (e.clientY - r.top) / k };
  };

  /* the hand stamps along the whole line since its last frame, a
     stamp every third of a radius, so a flick is one stroke */
  const move = (e) => {
    /* o título do início troca de texto e tira o bloco da página por um tempo */
    if (!root.isConnected || !s.cols) return;
    const { x, y } = where(e);
    const rad = radius();
    if (Number.isNaN(s.lx)) { s.lx = x; s.ly = y; }
    const d = Math.hypot(x - s.lx, y - s.ly);
    const n = Math.max(1, Math.ceil(d / (rad / 3)));
    for (let k = 1; k <= n; k++) {
      const f = k / n;
      stamp(s.lx + (x - s.lx) * f, s.ly + (y - s.ly) * f, rad, 0.5);
    }
    s.lx = x; s.ly = y; s.hx = x; s.hy = y;
    s.inside = true;
    run();
  };
  const leave = () => { s.inside = false; s.lx = NaN; run(); };

  const ready = () => {
    build(); paint();
    if (onReady) onReady();
  };

  /* com movimento reduzido: o desenho parado, sem rastro, sem anel, sem inclinação */
  const on = [];
  const listen = (el, ev, fn, o) => { el.addEventListener(ev, fn, o); on.push(() => el.removeEventListener(ev, fn, o)); };
  if (!still) {
    listen(field, 'pointerenter', (e) => { s.lx = NaN; move(e); });
    listen(field, 'pointermove', move, { passive: true });
    listen(field, 'pointerleave', leave);
    /* no toque, a rolagem da página pode tomar o gesto: aí a mão saiu */
    listen(field, 'pointercancel', leave);
    listen(field, 'pointerdown', (e) => {
      if (!root.isConnected) return;
      const { x, y } = where(e);
      s.rings.push({ x, y, t: 0 });
      run();
    });
  }

  /* a theme flip turns the shading round, so the field is rebuilt */
  /* (o site ainda não tem tema escuro; a troca de paleta viva/suave também redesenha) */
  const mo = new MutationObserver(() => { build(); paint(); });
  mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-tema', 'data-paleta'] });
  /* o título se ajusta à largura da tela, então o bloco muda de tamanho: refaz a grade */
  let ro = null;
  if ('ResizeObserver' in window) {
    let w0 = 0;
    ro = new ResizeObserver(() => { const w = root.clientWidth; if (w && Math.abs(w - w0) > 0.5) { w0 = w; build(); paint(); } });
    ro.observe(root);
  }

  const destroy = () => {
    s.dead = true;
    cancelAnimationFrame(s.raf); s.raf = 0;
    on.forEach((f) => f()); mo.disconnect(); if (ro) ro.disconnect();
    cv.remove(); root.classList.remove('asc');
  };

  if (shape === 'cubo') ready();
  else {
    /* a amostra do SVG é feita uma vez por arquivo e repartida entre os blocos da página */
    amostra(src).then((fn) => {
      /* o bloco pode ter sido desfeito antes de a amostra chegar (título trocado no hover) */
      if (s.dead) return;
      s.sample = fn; ready();
    }).catch(destroy);
  }
  return { destroy, repaint: paint };
}

window.ASCIIWake = { mount, RAMPS };

/* todos os títulos grandes: o "o" trocado pelo Ananse (.o-ns) vira o símbolo em pontos e caracteres.
   O ponteiro é lido no título inteiro, então o rastro começa já ao passar pelas letras vizinhas.
   Cada bloco nasce só quando o título chega perto da tela; parado, não gasta nada (o laço só
   roda enquanto o rastro está quente). */
const SRC = new URL('ananse.svg', document.currentScript.src).href;
const CAMPO = '.hero-t, h1, h2, .foot-big, .depth-l';
function ns(o, { cor = null } = {}) {
  if (!o) return null;
  if (o._asc) return o._asc;
  if (cor) o.style.setProperty('--pc', cor);
  const box = document.createElement('span');
  box.className = 'asc-ns';
  o.appendChild(box);
  /* o símbolo ocupa .8em: a grade se ajusta para cada caractere ficar com ~3 px na tela,
     então o símbolo continua lendo como Ananse mesmo do tamanho de uma letra de título;
     no título gigante do início fica a grade de 7, mais pontilhada */
  const px = parseFloat(getComputedStyle(o).fontSize) * 0.8 || 40;
  const w = mount(box, {
    W: 240, H: 240, size: clamp((240 * 3.2) / px, 7, 24), weight: 700, reach: 46, trail: 1.4, pull: 40,
    field: o.closest(CAMPO) || o,
    src: SRC,
    /* só depois de desenhado a máscara CSS some: se algo falhar, o símbolo de antes continua */
    onReady: () => o.classList.add('o-ascii'),
  });
  if (!w) { box.remove(); return null; }
  o._asc = {
    destroy: () => { w.destroy(); box.remove(); o.classList.remove('o-ascii'); o.style.removeProperty('--pc'); o._asc = null; },
  };
  return o._asc;
}
window.ASCIIWake.ns = ns;

const todos = [...document.querySelectorAll('.o-ns')];
if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { io.unobserve(e.target); ns(e.target); }
  }), { rootMargin: '300px 0px' });
  todos.forEach((o) => io.observe(o));
} else todos.forEach((o) => ns(o));
})();
