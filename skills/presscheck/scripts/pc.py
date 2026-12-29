#!/usr/bin/env python3
"""Presscheck tools: make and treat pictures, render a design, make a proof sheet to look at.
Needs Python 3.9+ and Chrome, Chromium or Edge. Nothing to install, no network of its own.

  pc.py treat IN|- OUT.png "op args, op args, ..."   picture treatments (see: pc.py treatments)
  pc.py proof PAGE.html --size 1080x1350             render + proof sheet + measurements
  pc.py walk  SITE.html | 1.html 2.html ... --size 390x844   a whole site screen by screen, or several app screens side by side
  pc.py film  PAGE.html --size 1440x900 [--click S | --scroll]   motion as a strip of stills
  pc.py shot  PAGE.html OUT.png --size 390x844       render only
  pc.py scene SCENE.glsl OUT.png --size 1200x1200 --cut   light and photograph an object you describe in code
  pc.py treatments                                   list every treatment with its arguments
"""
import argparse, base64, glob, json, os, re, shutil, signal, socket, struct, subprocess, sys, tempfile, time, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def die(msg):
    sys.exit("pc: " + msg)


def find_chrome():
    env = os.environ.get("CHROME_PATH")
    if env:
        return env if Path(env).exists() else die(f"CHROME_PATH points to nothing: {env}")
    cands = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium",
             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    cands += [shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome")]
    for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        if os.environ.get(v):
            cands += [os.environ[v] + r"\Google\Chrome\Application\chrome.exe", os.environ[v] + r"\Microsoft\Edge\Application\msedge.exe"]
    home = str(Path.home())
    for base in (os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or "", home + "/.cache/ms-playwright", home + "/Library/Caches/ms-playwright", "/opt/pw-browsers"):
        if base:
            cands += sorted(glob.glob(base + "/chromium-*/chrome-*/chrome") + glob.glob(base + "/chromium-*/chrome-*/*.app/Contents/MacOS/*"), reverse=True)
    for c in cands:
        if c and Path(c).exists():
            return c
    die("no Chrome, Chromium or Edge found. Install one, or set CHROME_PATH to its program file.")


class Chrome:
    """A throwaway headless browser, driven over its own debugging socket on this machine only."""

    click = None  # a selector to click before the picture is taken
    fill = None  # SELECTOR=TEXT, typed before the clicks

    def __enter__(self):
        self.dir = tempfile.mkdtemp(prefix="presscheck-")
        args = [find_chrome(), "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={self.dir}", "--no-first-run", "--no-default-browser-check",
                "--hide-scrollbars", "--force-color-profile=srgb", "--allow-file-access-from-files", "--disable-extensions", "--mute-audio", "--enable-unsafe-swiftshader", "about:blank"]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            args.insert(1, "--no-sandbox")
        self.p = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        f = Path(self.dir, "DevToolsActivePort")
        end = time.time() + 30
        while not (f.exists() and f.read_text().count("\n") >= 1):
            if self.p.poll() is not None:
                die("Chrome closed at once. If this is a sandbox or container, set CHROME_PATH to a Chromium that can run headless.")
            if time.time() > end:
                die("Chrome did not start within 30 s.")
            time.sleep(.05)
        port = int(f.read_text().split()[0])
        tabs = json.load(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://127.0.0.1:{port}/json"))
        path = urllib.parse.urlparse(next(t for t in tabs if t["type"] == "page")["webSocketDebuggerUrl"]).path
        self.s = socket.create_connection(("127.0.0.1", port), timeout=90)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall(f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
        self.buf = b""
        while b"\r\n\r\n" not in self.buf:
            self.buf += self.s.recv(4096)
        self.buf = self.buf.split(b"\r\n\r\n", 1)[1]
        self.n, self.events = 0, []
        self("Page.enable")
        return self

    def __exit__(self, *a):
        try:
            self.s.close()
        finally:
            self.p.terminate()
            try:
                self.p.wait(10)
            except subprocess.TimeoutExpired:
                self.p.kill()
            shutil.rmtree(self.dir, ignore_errors=True)

    def _read(self, n):
        parts, have = [self.buf], len(self.buf)
        while have < n:
            b = self.s.recv(1 << 20)
            if not b:
                die("Chrome closed the connection.")
            parts.append(b)
            have += len(b)
        data = b"".join(parts)
        self.buf = data[n:]
        return data[:n]

    def _recv(self):
        out = b""
        while True:
            a, b = self._read(2)
            n = b & 127
            if n == 126:
                n = struct.unpack(">H", self._read(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._read(8))[0]
            data = self._read(n)
            if a & 15 in (0, 1):
                out += data
                if a & 128:
                    return json.loads(out)

    def __call__(self, method, **params):
        self.n += 1
        data = json.dumps({"id": self.n, "method": method, "params": params}).encode()
        n = len(data)
        head = b"\x81" + (bytes([128 | n]) if n < 126 else bytes([254]) + struct.pack(">H", n) if n < 65536 else bytes([255]) + struct.pack(">Q", n))
        self.s.sendall(head + b"\0\0\0\0" + data)
        while True:
            m = self._recv()
            if m.get("id") == self.n:
                if "error" in m:
                    die(f"{method}: {m['error']['message']}")
                return m["result"]
            if "method" in m:
                self.events.append(m["method"])

    def js(self, code):
        r = self("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r:
            e = r["exceptionDetails"]
            die((e.get("exception", {}).get("description") or e["text"]).split("\n")[0])
        return r["result"].get("value")

    def goto(self, url):
        self.events.clear()
        r = self("Page.navigate", url=url)
        if r.get("errorText"):
            die(f"could not open {url}: {r['errorText']}")
        for _ in range(300):
            if "Page.loadEventFired" in self.events or self.js("document.readyState") == "complete":
                break
            time.sleep(.05)

    def view(self, w, h, scale=1, mobile=False):
        self("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=scale, mobile=mobile)

    def png(self, w=None, h=None, x=0, y=0, scale=1):
        a = {"clip": {"x": x, "y": y, "width": w, "height": h, "scale": scale}, "captureBeyondViewport": True} if w else {}
        return base64.b64decode(self("Page.captureScreenshot", format="png", **a)["data"])


def data_url(path):
    p = Path(path)
    if not p.is_file():
        die(f"no such picture: {path}")
    kind = {"jpg": "jpeg", "svg": "svg+xml"}.get(p.suffix[1:].lower(), p.suffix[1:].lower() or "png")
    return f"data:image/{kind};base64," + base64.b64encode(p.read_bytes()).decode()


def treat(a):
    steps = [s.split() for s in a.recipe.replace("\n", ",").replace("|", ",").replace(";", ",").split(",") if s.strip()]
    files = {s[1]: data_url(s[1]) for s in steps if s[0] in ("layer", "inside") and len(s) > 1}
    src = None if a.input == "-" else data_url(a.input)
    with Chrome() as c:
        c.js((HERE / "press.js").read_text(encoding="utf-8") + ";0")
        w, h, d = c.js(f"press({json.dumps(src)},{json.dumps(files)},{json.dumps(steps)},{json.dumps(str(a.output).lower().endswith('.webp'))})")
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    Path(a.output).write_bytes(base64.b64decode(d.split(",", 1)[1]))
    print(f"{a.output}  {w}x{h}   look at it before you use it")


def scene(a):
    w, h = parse_size(a.size)
    if not Path(a.scene).is_file():
        die(f"no such scene file: {a.scene}")
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", a.behind) or die(f'--behind is a colour like #e9e4da (got "{a.behind}")')
    rgb = list(bytes.fromhex(m[1]))
    s = re.fullmatch(r"#?([0-9a-fA-F]{6})(?:[ ,]+([01]?\.?\d+))?", a.shadow.strip()) or die(f'--shadow is a colour and a strength, like "#1d3a34 .7" (got "{a.shadow}")')
    n = 24 if a.draft else a.samples
    if a.draft:
        k = min(1, 520 / max(w, h))
        w, h = round(w * k), round(h * k)
    with Chrome() as c:
        c.s.settimeout(a.limit + 120)
        c.js((HERE / "scene.js").read_text(encoding="utf-8") + f";window.studioLimit={a.limit * 1000};0")
        d, got, ms = c.js(f"studio({json.dumps(Path(a.scene).read_text(encoding='utf-8'))},{w},{h},{n},{json.dumps(a.cut)},{json.dumps(rgb)},{json.dumps(list(bytes.fromhex(s[1])))},{float(s[2] or 1)})")
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    Path(a.output).write_bytes(base64.b64decode(d.split(",", 1)[1]))
    print(f"{a.output}  {w}x{h}, {got} samples in {ms / 1000:.0f} s" + ("  (stopped at --limit; it may look grainy)" if got < n else "") + "   look at it before you use it")


def parse_size(s):
    try:
        w, h = s.lower().split("x")
        return int(w), int(h)
    except ValueError:
        die(f'--size is WIDTHxHEIGHT in pixels, for example 1080x1350 (got "{s}")')


def address(page):
    file, tail = re.fullmatch(r"([^#?]*)(.*)", page).groups()  # app.html#held and page.html?day=2 are pages too
    return page if "://" in page else Path(file).resolve().as_uri() + tail if Path(file).exists() else die(f"no such page: {page}")


def open_page(c, page, w, h, scale, wait):
    c.view(w, h, scale, w < 600)
    c.goto(address(page))
    for f in c.fill or []:
        m = re.fullmatch(r"((?:\[[^\]]*\]|[^=\[])+)=(.*)", f, re.S) or die(f"--fill is a selector, an equals sign and the text, like '#name=Ana Berg' (got {f})")
        if not c.js("((e,v)=>{if(!e)return 0;if(/^(checkbox|radio)$/.test(e.type))e.checked=v!=='';else Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e),'value')?.set.call(e,v);for(const n of['input','change'])e.dispatchEvent(new Event(n,{bubbles:true}));return 1})(document.querySelector(%s),%s)" % (json.dumps(m[1]), json.dumps(m[2]))):
            die(f"--fill found nothing for {m[1]}")
    for s in c.click or []:
        if not c.js(f"(e=>e?(e.click(),new Promise(r=>setTimeout(r,250,1))):0)(document.querySelector({json.dumps(s)}))"):
            die(f"--click found nothing for {s}")
    late = c.js("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager');Promise.race([document.fonts.ready.then(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>0)))).then(()=>0),new Promise(r=>setTimeout(r,20000,1))]).then(v=>new Promise(r=>setTimeout(r,%d,v)))" % int(wait * 1000))
    if getattr(c, "at", None) and not c.js(f"(e=>e?(e.scrollIntoView({{block:'center',behavior:'instant'}}),new Promise(r=>setTimeout(r,{int(wait * 1000)},1))):0)(document.querySelector({json.dumps(c.at)}))"):
        die(f"--at found nothing for {c.at}")
    if late:
        print("fonts or pictures were still loading after 20 s; the picture may show fallbacks. Run it again.", file=sys.stderr)


def render(c, page, w, h, scale, wait, full):
    open_page(c, page, w, h, scale, wait)
    if full:  # let scroll reveals run before measuring the whole page
        c.js("(async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=innerHeight*.7){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,120))}scrollTo({top:0,behavior:'instant'});await new Promise(r=>setTimeout(r,300))})()")
        h = max(h, min(c.js("document.documentElement.scrollHeight"), 14000))
    return h, c.png(w, h) if full or not getattr(c, "at", None) else c.png()


def shot(a):
    w, h = parse_size(a.size)
    with Chrome() as c:
        c.click, c.fill, c.at = a.click, a.fill, a.at
        h, png = render(c, a.page, w, h, a.scale, a.wait, a.full)
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    Path(a.output).write_bytes(png)
    print(f"{a.output}  {w}x{h} at {a.scale}x")


def proof(a):
    w, h = parse_size(a.size)
    out = Path(a.out) if a.out else Path("presscheck") / f"{re.sub(r'[^A-Za-z0-9]+', '-', Path(a.page).name.replace('.html', '')).strip('-') or 'page'}-{w}x{h}"
    out = out.with_suffix("") if out.suffix == ".png" else out
    out.parent.mkdir(parents=True, exist_ok=True)
    probe = (HERE / "probe.js").read_text(encoding="utf-8")
    with Chrome() as c:
        c.click, c.fill = a.click, a.fill
        h, png = render(c, a.page, w, h, a.scale, a.wait, a.full)
        Path(f"{out}.png").write_bytes(png)
        if not a.full:  # close-ups at twice the size: faults hide when a whole design is looked at in one go
            for i in range(4):
                Path(f"{out}-q{i + 1}.png").write_bytes(c.png(w / 2, h / 2, i % 2 * w / 2, i // 2 * h / 2, 2))
        c.js(probe + ";0")
        facts = c.js(f"probe.facts({w},{h})")
        c.js("probe.hideText()")
        bare = c.png(w, h)
        c.goto("about:blank")
        c.js(probe + ";0")
        b64 = lambda b: json.dumps("data:image/png;base64," + base64.b64encode(b).decode())
        res = c.js(f"probe.judge({b64(png)},{b64(bare)},{json.dumps(facts)},{w},{h})")
        W, H = c.js(f"probe.sheet({b64(png)},{w},{h})")
        c.view(W, H, 1)
        Path(f"{out}-proof.png").write_bytes(c.png(W, H))
    print(f"{out}.png         the design, {w}x{h} at {a.scale}x\n{out}-proof.png   proof sheet: design, thumbnail, blur, greyscale" + ("" if a.full else f"\n{out}-q1..q4.png    close-ups, left to right, top to bottom") + "\n")
    print(res)
    print("\nNumbers cannot see. Open the pictures now, close-ups too, and answer the questions in SKILL.md, step 5.")


def board(c, pngs, names, size, out, cols=0):
    """One picture with all of them, small, to compare."""
    w, h = size
    cols = min(len(pngs), cols or (5 if h > w * 1.2 else 3))
    c.goto("about:blank")
    c.js((HERE / "walk.js").read_text(encoding="utf-8") + ";0")
    urls = json.dumps(["data:image/png;base64," + base64.b64encode(b).decode() for b in pngs])
    W, H = c.js(f"walk.board({urls},{json.dumps(names)},{cols},{min(w, 1800 // cols - 20)})")
    c.view(W, H, 1)
    Path(out).write_bytes(c.png(W, H))


def walk(a):
    w, h = parse_size(a.size)
    names = [Path(re.split(r"[?#]", p)[0]).stem + "".join(re.findall(r"[?#].*", p)) for p in a.pages]
    out = Path(a.out) if a.out else Path("presscheck") / f"walk-{re.sub(r'[^A-Za-z0-9]+', '-', names[0])}-{w}x{h}"
    out.parent.mkdir(parents=True, exist_ok=True)
    code = (HERE / "walk.js").read_text(encoding="utf-8") + ";0"
    pics, facts, labels = [], [], []
    with Chrome() as c:
        c.click = a.click
        for page, name in zip(a.pages, names):
            open_page(c, page, w, h, 1, a.wait)
            if len(a.pages) == 1:
                H = c.js("document.documentElement.scrollHeight")
                stops = list(range(0, max(1, H - h // 5), h))[:a.screens]
                for i, y in enumerate(stops):
                    c.js(f"scrollTo({{top:{y},behavior:'instant'}});new Promise(r=>setTimeout(r,{int(a.wait * 1000)}))")
                    pics.append(c.png())
                    labels.append(f"screen {i + 1}")
                if stops[-1] + h < H - h // 5:
                    print(f"stopped after {len(stops)} screens of {-(-H // h)}; --screens takes more", file=sys.stderr)
            else:
                pics.append(c.png())
                labels.append(name)
            c.js(code)
            facts.append(c.js("walk.facts()"))
        for i, b in enumerate(pics):
            Path(f"{out}-{i + 1}.png").write_bytes(b)
        board(c, pics, labels, (w, h), f"{out}.png")
        res = c.js(f"walk.report({json.dumps(facts)},{json.dumps(names)})")
    print(f"{out}.png   all {len(pics)} side by side\n{out}-1..{len(pics)}.png   each one at full size\n\n{res}\n\nOpen the overview first, then every full-size picture, and answer the questions in references/system.md.")


def film(a):
    w, h = parse_size(a.size)
    try:
        at = [int(v) for v in a.at.split(",")]
    except ValueError:
        die(f'--at is a list of milliseconds, for example 0,100,300 (got "{a.at}")')
    name = re.sub(r"[^A-Za-z0-9]+", "-", Path(a.page).name.replace(".html", "")).strip("-")
    out = Path(a.out) if a.out else Path("presscheck") / f"film-{name}{'-scroll' if a.scroll else '-click' if a.click else ''}-{w}x{h}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    url = address(a.page)
    pics, labels = [], []
    with Chrome() as c:
        c.view(w, h, 1, w < 600)

        def advance(ms):
            c.js(f"__advance({ms})")

        c("Page.addScriptToEvaluateOnNewDocument", source=(HERE / "clock.js").read_text(encoding="utf-8"))
        c.goto(url)
        c.js("__settle()")
        if a.click or a.scroll:
            advance(int(a.wait * 1000))
        if a.scroll:
            H = c.js("document.documentElement.scrollHeight") - h
            lo, hi = (int(v) for v in a.scroll.split("-")) if "-" in a.scroll else (0, H)
            n = max(2, len(at))
            for i in range(n):
                y = round(lo + (min(hi, H) - lo) * i / (n - 1))
                c.js(f"scrollTo({{top:{y},behavior:'instant'}});0")
                advance(500)
                pics.append(c.png())
                labels.append(f"scrolled {y} px")
        else:
            for s in a.click or []:
                if not c.js(f"(e=>e?(e.click(),1):0)(document.querySelector({json.dumps(s)}))"):
                    die(f"--click found nothing for {s}")
            last = 0
            for t in at:
                advance(t - last)
                last = t
                pics.append(c.png())
                labels.append(f"{t} ms")
    with Chrome() as c:  # a fresh browser with a normal clock lays out the strip
        board(c, pics, labels, (w, h), out, 4 if h <= w * 1.2 else 8)
    print(f"{out}   {len(pics)} moments. Does every single one look composed? Does the last one stand alone?")


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # so a stopped run still closes its browser
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="treat|scene|proof|walk|film|shot|treatments")
    p = sub.add_parser("treat", help="run picture treatments in order")
    p.add_argument("input", help="a picture, or - to start from nothing (first op: canvas W H #hex)")
    p.add_argument("output", help="a .png, or a .webp for a small file on a real page")
    p.add_argument("recipe", help='for example "size 1080 1350, mono, levels 30 210, halftone 8 45 #1a1a1a #f3f0ea"')
    p.set_defaults(f=treat)
    p = sub.add_parser("scene", help="render an object from a GLSL scene file (see references/pictures.md)")
    p.add_argument("scene")
    p.add_argument("output")
    p.add_argument("--size", required=True, help="WIDTHxHEIGHT in pixels")
    p.add_argument("--cut", action="store_true", help="transparent background, so type can sit behind the object")
    p.add_argument("--behind", default="#9a9ca0", help="backdrop colour; use the page's colour so edges blend; for glass use a neutral grey, which it would otherwise be tinted by (default a mid grey)")
    p.add_argument("--shadow", default="#000000", help="with --cut: the shadow's colour and strength, for example '#1d3a34 .7'; a deep shade of the page's colour looks right, black looks dirty")
    p.add_argument("--draft", action="store_true", help="small and grainy, in a second or two: use it until shape, light and framing are right")
    p.add_argument("--samples", type=int, default=240, help="more is smoother (default 240)")
    p.add_argument("--limit", type=int, default=100, help="stop after this many seconds and keep what is there (default 100). Large glass scenes can need 300: run those in the background, one at a time")
    p.set_defaults(f=scene)
    for name, fn in (("proof", proof), ("shot", shot)):
        p = sub.add_parser(name)
        p.add_argument("page", help="HTML file, or a URL you own such as http://localhost:3000")
        if name == "shot":
            p.add_argument("output")
            p.add_argument("--at", metavar="SELECTOR", help="scroll to this first, for example --at '#form' after a --click")
        else:
            p.add_argument("--out", help="name for the files, without ending (default: presscheck/PAGE-WIDTHxHEIGHT)")
        p.add_argument("--size", required=True, help="WIDTHxHEIGHT in CSS pixels")
        p.add_argument("--scale", type=float, default=2 if name == "shot" else 1, help="pixels per CSS pixel")
        p.add_argument("--full", action="store_true", help="the whole page, not only the first screen")
        p.add_argument("--wait", type=float, default=.8, help="seconds to wait for load animations")
        p.add_argument("--fill", metavar="SELECTOR=TEXT", action="append", help="type into a field before the clicks, for example --fill '#name=Ana Berg' --click '#send'")
        p.add_argument("--click", metavar="SELECTOR", action="append", help="click this first, to see another state, for example --click '#reserve'; repeat it for several steps")
        p.set_defaults(f=fn)
    p = sub.add_parser("walk", help="a whole site screen by screen, or several app screens side by side, with what differs between them")
    p.add_argument("pages", nargs="+", metavar="page", help="one page to scroll through, or several to compare")
    p.add_argument("--size", default="1440x900", help="WIDTHxHEIGHT in CSS pixels, 1440x900 if left out")
    p.add_argument("--out", help="name for the files, without ending")
    p.add_argument("--wait", type=float, default=.7, help="seconds to wait on every screen, so reveals have finished")
    p.add_argument("--screens", type=int, default=16, help="most screens to take of one page (default 16)")
    p.add_argument("--click", metavar="SELECTOR", action="append", help="click this first")
    p.set_defaults(f=walk)
    p = sub.add_parser("film", help="motion as a strip of stills, on an exact clock")
    p.add_argument("page")
    p.add_argument("--size", default="1440x900", help="WIDTHxHEIGHT in CSS pixels, 1440x900 if left out")
    p.add_argument("--at", default="0,80,160,260,400,600,900,1400", help="moments in milliseconds after loading, or after the click")
    p.add_argument("--click", metavar="SELECTOR", action="append", help="film what this click sets off")
    p.add_argument("--scroll", nargs="?", const="all", metavar="FROM-TO", help="film a scroll scene instead, for example --scroll 900-2700 (default the whole page)")
    p.add_argument("--wait", type=float, default=1.5, help="seconds before a click or a scroll, so the opening has finished")
    p.add_argument("--out", help="name of the picture")
    p.set_defaults(f=film)
    p = sub.add_parser("treatments", help="list every treatment")
    p.set_defaults(f=lambda a: print(subprocess_help()))
    a = ap.parse_args()
    a.f(a)


def subprocess_help():
    with Chrome() as c:
        c.js((HERE / "press.js").read_text(encoding="utf-8") + ";0")
        return c.js("pressHelp()")


if __name__ == "__main__":
    main()
