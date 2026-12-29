// Presscheck effects. No library. Copy only the functions a page uses; each stands on its own with `calm`.
// Every one leaves a finished still picture when scripts are off or the visitor asked for less motion.
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

/* LENS: the pointer carries a round window that shows the inside of the thing.
   <figure data-lens style="--r:110px"><img src=outside.webp alt="..."><img src=inside.webp alt=""></figure>
   figure[data-lens]{position:relative;touch-action:pan-y;outline-offset:4px} figure[data-lens] img{display:block;width:100%}
   figure[data-lens] img+img{position:absolute;inset:0;height:100%;clip-path:circle(var(--r) at var(--x,62%) var(--y,45%))}
   figure[data-lens]::after{content:"";position:absolute;inset:0;pointer-events:none;border-radius:50%;width:calc(var(--r)*2);height:calc(var(--r)*2);left:calc(var(--x,62%) - var(--r));top:calc(var(--y,45%) - var(--r));inset-inline-end:auto;bottom:auto;box-shadow:0 0 0 1.5px currentColor}
   The two pictures must have the same size and framing. The window rests on the best spot (--x, --y), so it is understood before anyone moves. */
function lens(el) {
  el.tabIndex = 0;
  let x, y, tx, ty, on = 0;
  const box = () => el.getBoundingClientRect(), put = () => { el.style.setProperty('--x', x + 'px'); el.style.setProperty('--y', y + 'px'); };
  const start = () => { if (x === undefined) { const c = getComputedStyle(el), b = box(), v = (n, d, s) => { const t = c.getPropertyValue(n).trim() || d; return t.endsWith('%') ? parseFloat(t) / 100 * s : parseFloat(t); }; x = tx = v('--x', '62%', b.width); y = ty = v('--y', '45%', b.height); } };
  const step = () => { const k = calm() ? 1 : .2; x += (tx - x) * k; y += (ty - y) * k; put(); on = Math.hypot(tx - x, ty - y) > .3 ? requestAnimationFrame(step) : 0; };
  const go = (a, b) => { start(); const r = box(); tx = Math.max(0, Math.min(r.width, a)); ty = Math.max(0, Math.min(r.height, b)); on ||= requestAnimationFrame(step); };
  el.addEventListener('pointermove', e => { const b = box(); go(e.clientX - b.left, e.clientY - b.top); });
  el.addEventListener('pointerdown', e => { const b = box(); go(e.clientX - b.left, e.clientY - b.top); });
  el.addEventListener('keydown', e => { const d = { ArrowLeft: [-30, 0], ArrowRight: [30, 0], ArrowUp: [0, -30], ArrowDown: [0, 30] }[e.key]; if (d) { e.preventDefault(); start(); go(tx + d[0], ty + d[1]); } });
}

/* COMPARE: a line you drag between two states of the same picture.
   <figure data-compare style="--at:50%"><img src=before.webp alt="..."><img src=after.webp alt="..."></figure>
   figure[data-compare]{position:relative} figure[data-compare] img{display:block;width:100%} figure[data-compare] img+img{position:absolute;inset:0;height:100%;clip-path:inset(0 0 0 var(--at))}
   figure[data-compare]::after{content:"";position:absolute;inset-block:0;left:var(--at);width:2px;background:#fff;pointer-events:none}
   figure[data-compare] input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:ew-resize;touch-action:pan-y} figure[data-compare]:focus-within{outline:3px solid;outline-offset:3px} */
function compare(el, label = 'Before and after') {
  const i = document.createElement('input'); Object.assign(i, { type: 'range', min: 0, max: 100, step: .1, value: parseFloat(getComputedStyle(el).getPropertyValue('--at')) || 50 }); i.setAttribute('aria-label', label);
  i.addEventListener('input', () => el.style.setProperty('--at', i.value + '%')); el.append(i);
}

/* SCENE: the scroll position becomes --p, from 0 to 1, for a picture that stays put while the page moves. The base of exploded views, turning objects, days passing.
   <section data-scene style="--long:3"><div class=stage> ... </div></section>
   [data-scene]{height:calc(var(--long)*100svh)} [data-scene]>.stage{position:sticky;top:0;height:100svh;overflow:clip}
   .lid{transform:translateY(calc(var(--p,.5)*-180px))}
   Parts that come one after another: --q:clamp(0, (var(--p) - .3) / .2, 1). Set --still on the section to choose the moment shown without motion. */
function scene(el, on) {
  const still = parseFloat(getComputedStyle(el).getPropertyValue('--still')) || .5, set = p => { el.style.setProperty('--p', p.toFixed(4)); on && on(p); };
  if (calm()) { el.style.height = 'auto'; set(still); return; }
  const read = () => { const r = el.getBoundingClientRect(); set(Math.max(0, Math.min(1, -r.top / Math.max(1, r.height - innerHeight)))); };
  addEventListener('scroll', read, { passive: true }); addEventListener('resize', read); read();
}

/* SETTLE: a picture arrives as coarse printed dots, which shrink until it is sharp. Once, on the main picture only.
   <div data-settle style="position:relative"><img src=hero.webp alt="..." style="display:block;width:100%"></div>    settle(el, { ink: '#171310', paper: '#e9e4da' }) */
async function settle(el, { ink = '#111', paper = '#eee', ms = 1100, dots = 46 } = {}) {
  const im = el.querySelector('img'); if (calm()) return; try { await im.decode(); } catch { return; }
  const W = im.clientWidth, H = im.clientHeight, k = Math.min(2, devicePixelRatio), c = document.createElement('canvas'), x = c.getContext('2d'), s = document.createElement('canvas'), sx = s.getContext('2d', { willReadFrequently: true });
  c.width = W * k; c.height = H * k; c.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none'; c.setAttribute('aria-hidden', 'true');
  const rows = Math.round(dots * H / W); s.width = dots; s.height = rows; const f = Math.max(dots / im.naturalWidth, rows / im.naturalHeight); sx.drawImage(im, (dots - im.naturalWidth * f) / 2, (rows - im.naturalHeight * f) / 2, im.naturalWidth * f, im.naturalHeight * f);
  let d; try { d = sx.getImageData(0, 0, dots, rows).data; } catch { return; } // a picture from another site cannot be read
  el.append(c); const t0 = performance.now(), g = c.width / dots;
  (function draw(now) {
    const t = Math.min(1, (now - t0) / ms), e = 1 - (1 - t) ** 3; x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1 - Math.max(0, (t - .3) / .7); x.clearRect(0, 0, c.width, c.height); x.fillStyle = paper; x.fillRect(0, 0, c.width, c.height); x.fillStyle = ink;
    x.beginPath(); for (let j = 0; j < rows; j++) for (let i = 0; i < dots; i++) { const o = (j * dots + i) * 4, L = (.3 * d[o] + .59 * d[o + 1] + .11 * d[o + 2]) / 255, r = g * .72 * Math.sqrt(1 - L) * Math.min(.82, .34 + e * .7); if (r > .3) { const X = (i + .5) * g, Y = (j + .5) * g; x.moveTo(X + r, Y); x.arc(X, Y, r, 0, 7); } } x.fill();
    t < 1 ? requestAnimationFrame(draw) : c.remove();
  })(t0);
}

/* DEPTH: layers of one picture slide a little against each other with the pointer, like looking past a window frame.
   <div data-depth><img src=sky.webp style="--z:.2"><img src=hill.webp style="--z:.5"><img src=person.webp style="--z:1"></div>
   [data-depth]>*{transform:translate(calc(var(--mx,0)*var(--z)*18px),calc(var(--my,0)*var(--z)*12px)) scale(1.04)}   Never on text. */
function depth(el) {
  if (calm() || !matchMedia('(hover:hover)').matches) return; let x = 0, y = 0, tx = 0, ty = 0, on = 0;
  const step = () => { x += (tx - x) * .08; y += (ty - y) * .08; el.style.setProperty('--mx', x.toFixed(4)); el.style.setProperty('--my', y.toFixed(4)); on = Math.hypot(tx - x, ty - y) > .001 ? requestAnimationFrame(step) : 0; }, go = (a, b) => { tx = a; ty = b; on ||= requestAnimationFrame(step); };
  el.addEventListener('pointermove', e => { const r = el.getBoundingClientRect(); go(.5 - (e.clientX - r.left) / r.width, .5 - (e.clientY - r.top) / r.height); }); el.addEventListener('pointerleave', () => go(0, 0));
}

/* WEIGHT: letters of one large word grow heavier near the pointer. Needs a variable font with a weight axis.
   <h1 data-weight>Undertow</h1>    weight(el, { from: 250, to: 850, reach: 260 }) */
function weight(el, { from = 300, to = 800, reach = 240 } = {}) {
  const word = el.textContent; el.setAttribute('aria-label', word); if (!el.matches('h1,h2,h3,[role]')) el.setAttribute('role', 'img');
  el.innerHTML = ''; const L = [...word].map(ch => { const s = document.createElement('span'); s.textContent = ch; s.ariaHidden = 'true'; s.style.fontWeight = from; el.append(s); return s; });
  if (calm() || !matchMedia('(hover:hover)').matches) return; let mx = -1e4, on = 0; const w = L.map(() => from);
  const step = () => { let moving = 0; const at = L.map(s => { const r = s.getBoundingClientRect(); return r.left + r.width / 2; }); L.forEach((s, i) => { const d = Math.min(1, Math.abs(mx - at[i]) / reach), t = from + (to - from) * (1 - d) ** 2; w[i] += (t - w[i]) * .16; if (Math.abs(t - w[i]) > .5) moving = 1; s.style.fontWeight = Math.round(w[i]); }); on = moving ? requestAnimationFrame(step) : 0; };
  el.addEventListener('pointermove', e => { mx = e.clientX; on ||= requestAnimationFrame(step); }); el.addEventListener('pointerleave', () => { mx = -1e4; on ||= requestAnimationFrame(step); });
}

/* LIQUID: the picture behaves like the surface of water under the pointer, then comes to rest. For water, fabric, heat, glass.
   <div data-liquid style="position:relative"><img src=sea.webp alt="..." style="display:block;width:100%"></div>    liquid(el, { drop: [.5, .6] }) lets one ring run when it first shows */
function liquid(el, { strength = 1, drop } = {}) {
  const im = el.querySelector('img'); if (calm()) return; const c = document.createElement('canvas'), g = c.getContext('webgl', { premultipliedAlpha: false }); if (!g) return;
  const vs = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}', fs = `precision highp float;varying vec2 v;uniform sampler2D i;uniform vec3 d[12];uniform vec4 m;uniform float a,k;void main(){vec2 o=vec2(0.);float s=0.;for(int n=0;n<12;n++){float t=d[n].z;if(t<0.||t>2.4)continue;vec2 q=(v-d[n].xy)*vec2(a,1.);float r=length(q),w=r-t*.32;float h=sin(w*52.)*exp(-w*w*160.)*exp(-t*2.1)*smoothstep(0.,.05,t);o+=q/max(r,.001)*h;s+=h;}vec4 c=texture2D(i,m.xy+clamp(v+o*.022*k,0.,1.)*m.zw);gl_FragColor=vec4(c.rgb+s*.07*k,c.a);}`;
  const sh = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); return o; }, P = g.createProgram(); g.attachShader(P, sh(g.VERTEX_SHADER, vs)); g.attachShader(P, sh(g.FRAGMENT_SHADER, fs)); g.linkProgram(P); if (!g.getProgramParameter(P, g.LINK_STATUS)) return; g.useProgram(P);
  g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.bindAttribLocation(P, 0, 'p'); g.vertexAttribPointer(g.getAttribLocation(P, 'p'), 2, g.FLOAT, false, 0, 0);
  const U = n => g.getUniformLocation(P, n), D = Array.from({ length: 12 }, () => [0, 0, -1e9]); let n = 0, on = 0, last = 0, ok = false;
  const ready = im.decode().then(() => { g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true); g.bindTexture(g.TEXTURE_2D, g.createTexture()); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, im); for (const [a, b] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, a, b); c.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none;visibility:hidden'; el.append(c); ok = true; }).catch(() => 0);
  const draw = now => { const W = Math.round(im.clientWidth * Math.min(2, devicePixelRatio)), H = Math.round(im.clientHeight * Math.min(2, devicePixelRatio)); if (c.width !== W || c.height !== H) { c.width = W; c.height = H; } g.viewport(0, 0, W, H); g.uniform3fv(U('d'), D.flatMap(q => [q[0], q[1], (now - q[2]) / 1000])); g.uniform1f(U('a'), W / H); g.uniform1f(U('k'), strength); { const s = getComputedStyle(im), q = im.naturalWidth / im.naturalHeight / (W / H), [px, py] = s.objectPosition.split(' ').map(v => /%/.test(v) ? parseFloat(v) / 100 : .5), w = s.objectFit === 'cover' ? Math.min(1, 1 / q) : 1, h = s.objectFit === 'cover' ? Math.min(1, q) : 1; g.uniform4f(U('m'), (1 - w) * px, (1 - h) * (1 - py), w, h); } g.drawArrays(g.TRIANGLES, 0, 3); const live = D.some(q => now - q[2] < 2400); c.style.visibility = live ? 'visible' : 'hidden'; on = live ? requestAnimationFrame(draw) : 0; };
  const add = (x, y) => { if (!ok) return; D[n++ % 12] = [x, y, performance.now()]; on ||= requestAnimationFrame(draw); };
  const at = e => { const r = el.getBoundingClientRect(); return [(e.clientX - r.left) / r.width, 1 - (e.clientY - r.top) / r.height]; };
  el.addEventListener('pointermove', e => { if (performance.now() - last > 140) { last = performance.now(); add(...at(e)); } }); el.addEventListener('pointerdown', e => add(...at(e))); if (drop) ready.then(() => new IntersectionObserver((q, o) => { if (q[0].isIntersecting) { o.disconnect(); add(drop[0], 1 - drop[1]); } }, { threshold: .4 }).observe(el));
}

/* READ: the words of one important paragraph darken as it is scrolled through. One paragraph per page.
   <p data-read>...</p>   [data-read] span{opacity:calc(.28 + .72*clamp(0,(var(--p,1) - var(--i))*9,1))} */
function read(el) {
  if (calm()) return; const w = el.textContent.trim().split(/\s+/); el.innerHTML = w.map((s, i) => `<span style="--i:${(i / w.length * .88).toFixed(3)}"></span>`).join(' '); [...el.children].forEach((s, i) => { s.textContent = w[i]; });
  const go = () => { const r = el.getBoundingClientRect(); el.style.setProperty('--p', Math.max(0, Math.min(1, (innerHeight * .86 - r.top) / (innerHeight * .5 + r.height))).toFixed(3)); }; addEventListener('scroll', go, { passive: true }); go();
}

/* STRIPS: a row of tall pictures; the one you point at or tab to opens, the rest squeeze. CSS alone.
   <div class=strips><a href=#a><img src=1.webp alt="..."><span>Name</span></a> ... </div>
   .strips{display:flex;gap:6px;height:min(70svh,620px)} .strips a{flex:1;min-width:44px;position:relative;overflow:hidden;transition:flex-grow .45s cubic-bezier(.65,.05,.36,1)} .strips a:first-child{flex-grow:5} .strips:is(:hover,:focus-within) a{flex-grow:1} .strips a:is(:hover,:focus-visible){flex-grow:5!important} .strips img{width:100%;height:100%;object-fit:cover}

   STACK: sheets that land on top of each other while scrolling. CSS alone.
   .stack>*{position:sticky;top:calc(24px + var(--i)*14px)}   with --i 0, 1, 2 ... and an opaque background on each; every sheet must fit the smallest screen, or it can never be read to the end. */
