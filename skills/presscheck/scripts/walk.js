// Presscheck: what holds a site or a set of screens together, and the clock used to film motion.
window.walk = (() => {
  const seen = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && +s.opacity > 0; };
  const solid = c => { const m = c.match(/[\d.]+/g); return m && (m.length < 4 || +m[3] > .05); };
  const count = (o, k, n = 1) => { o[k] = (o[k] || 0) + n; };
  function sections() {
    let e = document.body;
    for (;;) { const k = [...e.children].filter(c => seen(c) && !/^(SCRIPT|STYLE)$/.test(c.tagName)), H = e.getBoundingClientRect().height, one = k.find(c => c.getBoundingClientRect().height > H * .8); if (!one) { return k.flatMap(c => { const inner = [...c.children].filter(x => seen(x) && /^(SECTION|ARTICLE|HEADER|FOOTER)$/.test(x.tagName)); return inner.length > 1 && !/^(SECTION|HEADER|FOOTER)$/.test(c.tagName) ? inner : [c]; }).filter(c => c.getBoundingClientRect().height > 100 && getComputedStyle(c).position !== 'fixed'); } if (!one.children.length) return []; e = one; }
  }
  // the build of a section: how its heading sits and whether a row of equal boxes carries it
  function build(s) {
    const h = s.querySelector('h1,h2,h3'), W = innerWidth; let cols = 0;
    for (const p of [s, ...s.querySelectorAll('*')]) {
      const k = [...p.children].filter(c => seen(c) && c.getBoundingClientRect().width > W * .12 && c.getBoundingClientRect().height > 90); if (k.length < 3) continue;
      const a = k[0].getBoundingClientRect(), same = k.filter(c => { const r = c.getBoundingClientRect(); return Math.abs(r.top - a.top) < 3 && Math.abs(r.width - a.width) < 3 && c.innerText && c.innerText.trim(); }).length; if (same >= 3) cols = Math.max(cols, same);
    }
    let mid = false; if (h) { const g = document.createRange(); g.selectNodeContents(h); const r = g.getBoundingClientRect(); mid = r.width < W * .8 && Math.abs(r.left + r.width / 2 - W / 2) < 12; }
    return { h: h ? h.textContent.trim().replace(/\s+/g, ' ').slice(0, 34) : '', mid, cols, px: Math.round(s.getBoundingClientRect().height) };
  }
  function facts() {
    const faces = {}, sizes = {}, buttons = {}, corners = {}, shadows = {}, inks = {}, tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (tw.nextNode()) { const t = tw.currentNode.data.trim(), e = tw.currentNode.parentElement; if (!t || !seen(e) || /^(SCRIPT|STYLE|NOSCRIPT)$/.test(e.tagName)) continue; const s = getComputedStyle(e); count(faces, s.fontFamily.split(',')[0].replace(/["']/g, '') + ' ' + s.fontWeight, t.length); count(sizes, Math.round(parseFloat(s.fontSize)), t.length); count(inks, s.color, t.length); }
    for (const e of document.body.querySelectorAll('*')) {
      if (!seen(e) || e.closest('svg')) continue; const s = getComputedStyle(e), r = e.getBoundingClientRect(), box = solid(s.backgroundColor) || s.backgroundImage !== 'none' || (parseFloat(s.borderTopWidth) > 0 && parseFloat(s.borderLeftWidth) > 0);
      if (!box || r.width < 24 || r.height < 16) continue;
      const rad = parseFloat(s.borderTopLeftRadius) >= Math.min(r.width, r.height) / 2 ? 'round' : Math.round(parseFloat(s.borderTopLeftRadius)) + ' px';
      if (e.matches('button,a,[role=button],input[type=submit]') && r.height >= 28 && r.height <= 96 && e.innerText && /\p{L}{2}/u.test(e.innerText) && e.innerText.trim().length < 40 && !e.closest('table,[role=grid]')) count(buttons, `${Math.round(r.height)} high, corner ${rad}, ${solid(s.backgroundColor) ? 'filled ' + s.backgroundColor : 'outlined'}`);
      count(corners, rad); if (s.boxShadow !== 'none') count(shadows, s.boxShadow);
    }
    return { faces, sizes, buttons, corners, shadows, inks, sections: sections().map(build), H: document.documentElement.scrollHeight };
  }
  function report(F, names) {
    const join = k => { const o = {}; F.forEach(f => Object.entries(f[k]).forEach(([a, n]) => count(o, a, n))); return Object.entries(o).sort((a, b) => b[1] - a[1]); }, out = [], flag = [], list = (a, n) => a.slice(0, n).map(x => x[0]).join(', ') + (a.length > n ? ` and ${a.length - n} more` : '');
    const faces = join('faces'), sizes = join('sizes'), b = join('buttons'), c = join('corners'), sh = join('shadows');
    out.push(`faces    ${faces.length}: ${list(faces, 8)}`, `sizes    ${sizes.length}, ${sizes.filter(x => +x[0] < 40).length} of them below 40: ${sizes.map(x => +x[0]).sort((a, b) => b - a).join(', ')} px`, `buttons  ${b.length} look${b.length === 1 ? '' : 's'}${b.length ? ': ' + b.slice(0, 6).map(x => x[0]).join(' | ') : ''}`, `corners  ${c.length}: ${list(c, 8)}`, `shadows  ${sh.length}`);
    const low = sizes.filter(x => +x[0] < 40).length; if (low > 7) flag.push(`${low} text sizes below 40 px: seven are enough`);
    if (faces.length > 6) flag.push(`${faces.length} combinations of family and weight`);
    if (b.length > 4) flag.push(`${b.length} different buttons: keep one filled, one quiet, and their small versions`);
    if (c.length > 4) flag.push(`${c.length} corner sizes`);
    if (F.length === 1) {
      const S = F[0].sections; out.push('sections ' + S.length + S.map((s, i) => `\n  ${i + 1}. ${s.px} px  ${s.h ? `"${s.h}"` : 'no heading'}${s.mid ? ', centred' : ''}${s.cols ? `, ${s.cols} equal boxes in a row` : ''}`).join(''));
      const boxes = S.filter(s => s.cols >= 3); if (boxes.length > 1) flag.push(`${boxes.length} sections are a row of equal boxes`);
      S.forEach((s, i) => { const n = S[i + 1]; if (n && s.h && n.h && s.mid && n.mid && !!s.cols === !!n.cols) flag.push(`sections ${i + 1} and ${i + 2} are built the same way (centred heading${s.cols ? ' over equal boxes' : ''})`); });
    } else for (const k of ['faces', 'buttons']) { const all = Object.keys(F[0][k]); F.slice(1).forEach((f, i) => { const extra = Object.keys(f[k]).filter(x => !F.some((g, j) => j !== i + 1 && x in g[k])); if (extra.length) flag.push(`only on ${names[i + 1]}: ${k === 'faces' ? 'type ' : 'button '}${extra.slice(0, 3).join(' | ')}`); }); }
    out.push(flag.length ? '\nto look at:\n' + flag.map(f => '- ' + f).join('\n') : '\nto look at: nothing measurable'); return out.join('\n');
  }
  // pictures side by side with a line of text over each
  async function board(pics, names, cols, tile) {
    const im = await Promise.all(pics.map(s => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = s; }))), pad = 20, lab = 20, th = Math.round(tile * im[0].height / im[0].width), rows = Math.ceil(im.length / cols), o = document.createElement('canvas');
    o.width = pad + Math.min(cols, im.length) * (tile + pad); o.height = pad + rows * (th + lab + pad); const x = o.getContext('2d'); x.fillStyle = '#8a8a8a'; x.fillRect(0, 0, o.width, o.height); x.imageSmoothingQuality = 'high'; x.font = '13px system-ui, sans-serif';
    im.forEach((p, i) => { const X = pad + i % cols * (tile + pad), y = pad + Math.floor(i / cols) * (th + lab + pad); x.fillStyle = '#111'; x.fillText(names[i], X, y + 12); x.drawImage(p, X, y + lab, tile, th); });
    document.body.style.margin = 0; document.body.replaceChildren(o); o.style.display = 'block'; return [o.width, o.height];
  }
  return { facts, report, board };
})();
