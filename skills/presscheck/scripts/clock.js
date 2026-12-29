// Runs before a page being filmed. Scripts, timers, CSS animations and transitions all follow one clock that only moves when told.
(() => {
  const realFrame = requestAnimationFrame.bind(window), realTimer = setTimeout.bind(window), realEvery = setInterval.bind(window), day = Date.now(), RealDate = Date, seen = new WeakMap();
  let t = 0, id = 1e6, timers = new Map(), frames = new Map();
  performance.now = () => t;
  window.Date = class extends RealDate { constructor(...a) { a.length ? super(...a) : super(day + t); } static now() { return day + t; } };
  const add = every => (f, ms = 0, ...a) => { timers.set(++id, { f: typeof f === 'function' ? () => f(...a) : () => (0, eval)(f), at: t + Math.max(+ms || 0, 1), every: every ? Math.max(+ms || 0, 4) : 0 }); return id; };
  window.setTimeout = add(false); window.setInterval = add(true); window.clearTimeout = window.clearInterval = i => { timers.delete(i); };
  window.requestAnimationFrame = f => { frames.set(++id, f); return id; }; window.cancelAnimationFrame = i => { frames.delete(i); };
  const run = f => { try { f(); } catch (e) { console.error(e); } };
  function css() {
    for (const a of document.getAnimations ? document.getAnimations() : []) {
      if (!(a.timeline instanceof DocumentTimeline)) continue;
      if (!seen.has(a)) { if (a.playState === 'paused') continue; a.pause(); a.currentTime = 0; seen.set(a, t); }
      const at = t - seen.get(a), end = a.effect ? a.effect.getComputedTiming().endTime : 0;
      try { if (end !== Infinity && at >= end) a.finish(); else a.currentTime = at; } catch (e) { /* its element is gone */ }
    }
  }
  realEvery(css, 4);
  window.__advance = async ms => {
    const end = t + ms; let n = 0;
    while (t < end) {
      t = Math.min(end, t + 16);
      for (const [i, x] of [...timers]) if (x.at <= t && timers.has(i)) { if (x.every) x.at = t + x.every; else timers.delete(i); run(x.f); }
      const now = [...frames.values()]; frames.clear(); now.forEach(f => run(() => f(t))); css();
      if (++n % 4 === 0) await new Promise(r => realTimer(r, 0));
    }
    await new Promise(r => realFrame(() => realFrame(r))); css();
  };
  window.__settle = () => Promise.race([document.fonts.ready.then(() => Promise.all([...document.images].filter(i => i.loading !== 'lazy').map(i => i.decode().catch(() => 0)))), new Promise(r => realTimer(r, 20000))]).then(() => 0);
})();
