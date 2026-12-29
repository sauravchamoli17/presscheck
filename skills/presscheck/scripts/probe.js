// Presscheck measurements. Facts for the eye to weigh, not a score.
window.probe = (() => {
  const lin = v => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; };
  const Y = c => .2126 * lin(c[0]) + .7152 * lin(c[1]) + .0722 * lin(c[2]);
  const ratio = (a, b) => { const x = Y(a), y = Y(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const lch = c => { const [r, g, b] = c.map(lin), l = Math.cbrt(.4122 * r + .5363 * g + .0514 * b), m = Math.cbrt(.2119 * r + .6807 * g + .1074 * b), s = Math.cbrt(.0883 * r + .2817 * g + .63 * b), A = 1.978 * l - 2.4286 * m + .4506 * s, B = .0259 * l + .7828 * m - .8087 * s; return [.2105 * l + .7936 * m - .0041 * s, Math.hypot(A, B), (Math.atan2(B, A) * 180 / Math.PI + 360) % 360]; };
  const hx = c => '#' + c.map(v => Math.round(v).toString(16).padStart(2, '0')).join('');
  const load = s => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = s; });
  const col = s => { const c = document.createElement('canvas'); c.width = c.height = 1; const x = c.getContext('2d'); x.fillStyle = s; x.fillRect(0, 0, 1, 1); return [...x.getImageData(0, 0, 1, 1).data]; };
  // text only a screen reader gets: clipped away, one pixel big, or fully transparent
  const unseen = e => { for (; e && e.nodeType === 1; e = e.parentElement) { const s = getComputedStyle(e); if (+s.opacity === 0 || /^inset\((50|100)%/.test(s.clipPath) || /^rect\((0|1)px,? (0|1)px,? (0|1)px,? (0|1)px\)/.test(s.clip) || (s.overflow !== 'visible' && e.offsetWidth <= 2 && e.offsetHeight <= 2 && e.offsetParent)) return true; } return false; };
  function facts(W, H) {
    const T = [], blocks = new Map(), tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (tw.nextNode()) {
      const n = tw.currentNode, s = n.textContent.trim(), e = n.parentElement; if (!s || ['SCRIPT', 'STYLE', 'NOSCRIPT', 'TITLE'].includes(e.tagName)) continue;
      const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || unseen(e)) continue;
      const g = document.createRange(); g.selectNodeContents(n); const R = [...g.getClientRects()].filter(r => r.width > 1 && r.height > 1); if (!R.length) continue;
      const half = +(parseFloat(cs.fontSize)) * .36, x0 = scrollX + Math.min(...R.map(r => r.left)), y0 = scrollY + Math.min(...R.map(r => r.top)), ink0 = scrollY + Math.min(...R.map(r => (r.top + r.bottom) / 2 - half)), x1 = scrollX + Math.max(...R.map(r => r.right)), y1 = scrollY + Math.max(...R.map(r => r.bottom));
      if (y0 > H || x0 > W || x1 < 0 || y1 < 0) continue;
      const svg = e.namespaceURI.includes('svg'), tilt = (() => { for (let q = e; q && q.nodeType === 1; q = q.parentElement) { if (/rotate|matrix/.test(q.getAttribute('transform') || '')) return true; const m = getComputedStyle(q).transform; if (m !== 'none') { const v = new DOMMatrix(m); if (Math.abs(v.b) > .02) return true; } } return false; })(), rot = tilt || cs.writingMode !== 'horizontal-tb';
      const lines = [...new Set(R.map(r => Math.round(r.top)))].length, last = R[R.length - 1];
      const k = e.getBoundingClientRect().width / (e.offsetWidth || e.getBoundingClientRect().width || 1) || 1;
      let bl = e; while (bl.parentElement && getComputedStyle(bl).display === 'inline') bl = bl.parentElement; if (!blocks.has(bl)) blocks.set(bl, blocks.size);
      T.push({ fix: (() => { for (let q = e; q && q.nodeType === 1; q = q.parentElement) if (/fixed|sticky/.test(getComputedStyle(q).position)) return true; return false; })(), bl: blocks.get(bl), e, R: R.map(r => [r.left + scrollX, r.top + scrollY, r.width, r.height]), ink0, rh: R[0].height, s: s.slice(0, 44), x0, y0, x1, y1, px: +(parseFloat(cs.fontSize) * k).toFixed(1), w: +cs.fontWeight, fam: cs.fontFamily.split(',')[0].replace(/["']/g, ''), c: col(svg && cs.fill !== 'none' ? cs.fill : cs.color), blend: cs.mixBlendMode !== 'normal' || cs.webkitTextFillColor === 'rgba(0, 0, 0, 0)' || cs.backgroundClip === 'text', rot, lines, tail: lines > 1 && s.split(/\s+/).length > 3 ? last.width / Math.max(...R.map(r => r.width)) : 1, words: s.split(/\s+/).length, al: cs.textAlign, tilt, cut: (() => { for (let q = e; q && q.nodeType === 1; q = q.parentElement) if (getComputedStyle(q).clipPath !== 'none') return true; return false; })(), aria: !!e.closest('[aria-hidden=true]') });
    }
    // where a picture lies above words: 24 columns per line, compared later with the ink that is really there
    const on = document.createElement('style'); on.textContent = '*,*::before,*::after{pointer-events:auto!important}'; document.head.append(on);
    const media = e => /^(IMG|CANVAS|VIDEO|PICTURE)$/.test(e.tagName) || (e.namespaceURI.includes('svg') && !/^t(ext|span)/i.test(e.tagName));
    for (const t of T) { t.under = []; if (t.px < 28 || t.rot || t.aria) continue; for (const r of t.R) for (let i = 0; i < 24; i++) { const X = r[0] + (i + .5) / 24 * r[2], y = r[1] + r[3] / 2, st = document.elementsFromPoint(X - scrollX, y - scrollY), k = st.findIndex(e => e === t.e || t.e.contains(e)); if (k > 0 && st.slice(0, k).some(e => media(e) && !e.contains(t.e))) t.under.push([X - r[2] / 48, r[1], r[2] / 24, r[3]]); } t.n = t.R.length * 24; }
    on.remove(); T.forEach(t => { delete t.e; t.R = t.R.slice(0, 12); });
    const bent = [...document.images].filter(i => i.naturalWidth && !/svg/.test(i.currentSrc.slice(0, 40)) && getComputedStyle(i).objectFit === 'fill').map(i => { const s = getComputedStyle(i), n = k => parseFloat(s[k]) || 0, w = i.clientWidth - n('paddingLeft') - n('paddingRight'), h = i.clientHeight - n('paddingTop') - n('paddingBottom'); return w > 24 && h > 24 ? [(i.getAttribute('src') || '').slice(0, 60), w / h / (i.naturalWidth / i.naturalHeight)] : null; }).filter(b => b && Math.abs(Math.log(b[1])) > .05);
    const act = [...document.querySelectorAll('a[href],button,[role=button],input[type=submit]')].filter(e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 60 && r.height >= 32 && s.visibility !== 'hidden' && col(s.backgroundColor)[3] > 128; }).map(e => { const r = e.getBoundingClientRect(); return [(e.innerText || e.value || '').trim().slice(0, 40), Math.round(r.bottom + scrollY)]; }).sort((a, b) => a[1] - b[1])[0];
    const low = act && act[0] && act[1] > H + 2 && act[1] < H * 1.6 ? act : null;
    const wide = document.documentElement.scrollWidth, missing = [...document.fonts].filter(f => f.status === 'error').map(f => f.family.replace(/["']/g, '')), broken = [...document.images].filter(i => !i.naturalWidth).map(i => (i.getAttribute('src') || `an img without src, alt "${i.alt}"`).slice(0, 80));
    const probeW = f => { const x = document.createElement('canvas').getContext('2d'); return ['monospace', 'serif'].map(b => { x.font = `72px ${f ? `"${f}",` : ''}${b}`; return x.measureText('mmMwWilO0&agR').width; }); }, base = probeW('');
    const generic = /^(serif|sans-serif|monospace|system-ui|ui-.*|cursive|fantasy|-apple-system|BlinkMacSystemFont|math|emoji)$/;
    const absent = [...new Set(T.map(t => t.fam))].filter(f => !generic.test(f)).filter(f => { const m = probeW(f); return m[0] === base[0] && m[1] === base[1]; });
    return { T, noview: !document.querySelector('meta[name=viewport]'), wide, missing: [...new Set(missing)], broken, absent, bent, low };
  }
  const hideText = () => { const s = document.createElement('style'); s.textContent = '*,*::before,*::after{color:transparent!important;-webkit-text-fill-color:transparent!important;-webkit-text-stroke-color:transparent!important;text-shadow:none!important;transition:none!important;caret-color:transparent!important}svg text,svg tspan{fill:transparent!important;stroke:transparent!important}'; document.head.append(s); };
  async function judge(full, bare, F, W, H) {
    const im = await load(bare), c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0, W, H);
    const out = [], T = F.T, flag = [];
    if (F.wide > W + 1) flag.push(F.wide === 980 && F.noview ? 'no viewport meta tag, so phones lay the page out 980px wide' : `page is ${F.wide}px wide in a ${W}px window: it scrolls sideways (hide what sticks out on a wrapper inside body; on body itself phones ignore it)`);
    F.bent.forEach(b => flag.push(`picture is ${b[1] > 1 ? 'stretched' : 'squeezed'} sideways to ${Math.round(b[1] * 100)}%: ${b[0].startsWith('data:') ? 'an embedded picture' : b[0]} (set width or height to auto, or object-fit)`));
    if (F.low) flag.push(`the first button, "${F.low[0]}", ends at ${F.low[1]}px, below this ${H}px screen`);
    F.broken.forEach(b => flag.push(`picture did not load: ${b}`));
    [...new Set([...F.missing, ...F.absent])].forEach(f => flag.push(`font not available, a fallback is showing: ${f}`));
    const fu = await load(full), fc = document.createElement('canvas'); fc.width = W; fc.height = H; const fx = fc.getContext('2d', { willReadFrequently: true }); fx.drawImage(fu, 0, 0, W, H);
    const inked = ([a, b, w, h]) => { a = Math.max(0, a | 0); b = Math.max(0, b | 0); w = Math.min(W - a, Math.ceil(w)); h = Math.min(H - b, Math.ceil(h)); if (w < 1 || h < 1) return true; const p = fx.getImageData(a, b, w, h).data, q = x.getImageData(a, b, w, h).data; let n = 0; for (let i = 0; i < p.length; i += 4) if (Math.abs(p[i] - q[i]) + Math.abs(p[i + 1] - q[i + 1]) + Math.abs(p[i + 2] - q[i + 2]) > 40) n++; return n > w * h * .02; };
    for (const t of T) {
      const gone = t.under.filter(c => !inked(c)).length / (t.n || 1); if (gone > .09) flag.push(`a picture hides about ${Math.round(gone * 100)}% of "${t.s}": check on every width that no letter is lost`);
      if (!t.blend && !t.aria && !t.tilt && !t.cut) {
        const r = []; for (const q of t.R) { const X = Math.max(0, q[0] | 0), Yy = Math.max(0, q[1] | 0), w = Math.min(W - X, q[0] + q[2] - X | 0), h = Math.min(H - Yy, q[1] + q[3] - Yy | 0); if (w < 2 || h < 2) continue;
        const d = x.getImageData(X, Yy, w, h).data, st = Math.max(1, Math.floor(w * h / 1500)); for (let i = 0; i < w * h; i += st) { const b = [d[i * 4], d[i * 4 + 1], d[i * 4 + 2]], a = t.c[3] / 255; r.push(ratio(t.c.slice(0, 3).map((v, j) => v * a + b[j] * (1 - a)), b)); } } if (!r.length) continue;
        r.sort((a, b) => a - b); const low = r[Math.floor(r.length * .1)], big = t.px >= 24 || (t.px >= 18.7 && t.w >= 700); t.cr = low;
        if (low < (big ? 2.95 : 4.45)) flag.push(`contrast ${low.toFixed(1)}:1 (needs ${big ? 3 : 4.5}) on "${t.s}" ${t.px}px`);
      }
      if ((t.x0 < -1 || t.x1 > W + 1 || t.ink0 < -1) && !t.aria) flag.push(`runs off the sheet: "${t.s}" (fine if it is meant to bleed)`);
      if (t.px >= 28 && /["']/.test(t.s)) flag.push(`straight quote marks in big type: "${t.s}" (use “ ” ’)`);
      if (t.tail < .22 && t.px >= 20) flag.push(`last line is one short word: "${t.s}"`);
      if (t.lines > 3 && t.al === 'center') flag.push(`${t.lines} centred lines: "${t.s}"`);
    }
    for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) { const a = T[i], b = T[j]; if (a.rot || b.rot || a.aria || b.aria || a.bl === b.bl || a.fix !== b.fix) continue; const pa = Math.max(0, a.rh / 2 - a.px * .36), pb = Math.max(0, b.rh / 2 - b.px * .36), ox = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0), oy = Math.min(a.y1 - pa, b.y1 - pb) - Math.max(a.y0 + pa, b.y0 + pb); if (ox > 4 && oy > 3) flag.push(`text overlaps text: "${a.s}" and "${b.s}"`); }
    const sizes = [...new Set(T.filter(t => /[\p{L}\p{N}]/u.test(t.s)).map(t => Math.round(t.px)))].sort((a, b) => b - a), fams = [...new Set(T.map(t => t.fam))], small = Math.min(...T.map(t => t.px));
    const real = T.filter(t => !t.rot && t.al !== 'center'), lefts = []; real.map(t => t.x0).sort((a, b) => a - b).forEach(v => { if (!lefts.length || v - lefts[lefts.length - 1] > 3) lefts.push(v); });
    // colour shares of the finished picture
    const fi = await load(full), s = document.createElement('canvas'); s.width = 160; s.height = Math.max(1, Math.round(160 * H / W)); const y = s.getContext('2d', { willReadFrequently: true }); y.drawImage(fi, 0, 0, s.width, s.height); const d = y.getImageData(0, 0, s.width, s.height).data, N = d.length / 4, B = {}; let L = [], neutral = 0;
    for (let i = 0; i < N; i++) { const q = [d[i * 4], d[i * 4 + 1], d[i * 4 + 2]], [l, C, h] = lch(q); L.push(l); if (C < .04) { neutral++; continue; } const k = Math.round(h / 30) % 12, b = B[k] ||= { n: 0, s: [0, 0, 0], C: 0, m: null }; b.n++; q.forEach((v, j) => b.s[j] += v); if (C > b.C) { b.C = C; b.m = q; } }
    L.sort((a, b) => a - b); const p = f => L[Math.floor((N - 1) * f)], hue = Object.values(B).sort((a, b) => b.n - a.n).filter(b => b.n / N > .004);
    out.push(`type     ${fams.length} famil${fams.length === 1 ? 'y' : 'ies'} (${fams.join(', ')}); ${sizes.length} sizes: ${sizes.slice(0, 12).join(', ')}${sizes.length > 12 ? ' ...' : ''} px; ${sizes.length > 1 ? `biggest is ${(sizes[0] / sizes[1]).toFixed(1)}x the next` : 'one size only'} (words inside pictures are not counted); smallest ${small}px = ${(small / Math.min(W, H) * 100).toFixed(1)}% of the short side`);
    out.push(`lines    ${lefts.length} different left edges for text: ${lefts.slice(0, 12).map(Math.round).join(', ')}${lefts.length > 12 ? ' ...' : ''}`);
    out.push(`words    ${T.filter(t => !t.aria).reduce((a, t) => a + t.words, 0)} on the sheet`);
    out.push(`colour   ${(neutral / N * 100).toFixed(0)}% neutral; ` + (hue.length ? hue.map(b => `${(b.n / N * 100).toFixed(1)}% around ${hx(b.s.map(v => v / b.n))} (strongest ${hx(b.m)})`).join('; ') : 'no colour'));
    out.push(`light    darkest 5% at L ${p(.05).toFixed(2)}, middle ${p(.5).toFixed(2)}, lightest 5% at ${p(.95).toFixed(2)}` + (p(.95) - p(.05) < .45 ? '  (narrow range: may look flat)' : ''));
    const U = [...new Set(flag)]; out.push(U.length ? '\nto look at:\n' + U.slice(0, 24).map(f => '- ' + f).join('\n') + (U.length > 24 ? `\n- and ${U.length - 24} more` : '') : '\nto look at: nothing measurable');
    return out.join('\n');
  }
  async function sheet(full, W, H) {
    const im = await load(full), tall = H / W > 2.4, main = Math.min(1, 1000 / Math.min(H, W * 2.4)), mw = Math.round(W * main), hh = tall ? W * 2.4 : H, mh = Math.round(hh * main), pad = 24, sw = Math.round(Math.max(240, mw * .32));
    const sh = sw * hh / W, th = Math.min(150, sw), o = document.createElement('canvas'), right = th * hh / W + 2 * sh + 4 * pad;
    o.width = mw + sw + pad * 3; o.height = Math.round(Math.max(mh + pad * 2, right + 60)); const x = o.getContext('2d'); x.fillStyle = '#8a8a8a'; x.fillRect(0, 0, o.width, o.height); x.imageSmoothingQuality = 'high';
    const src = [0, 0, im.width, im.height * hh / H]; x.drawImage(im, ...src, pad, pad, mw, mh); let y = pad; const X = mw + pad * 2; x.font = '13px system-ui, sans-serif'; const label = s => { x.fillStyle = '#111'; x.fillText(s, X, y + 10); y += 18; };
    label('as a thumbnail'); x.drawImage(im, ...src, X, y, th, th * hh / W); y += th * hh / W + pad; label('blurred: what leads?'); x.save(); x.beginPath(); x.rect(X, y, sw, sh); x.clip(); x.filter = `blur(${sw / 40}px)`; x.drawImage(im, ...src, X, y, sw, sh); x.restore(); y += sh + pad; label('greyscale: does it hold?'); x.filter = 'grayscale(1)'; x.drawImage(im, ...src, X, y, sw, sh); x.filter = 'none';
    document.body.style.margin = 0; document.body.replaceChildren(o); o.style.display = 'block'; return [o.width, o.height];
  }
  return { facts, hideText, judge, sheet };
})();
