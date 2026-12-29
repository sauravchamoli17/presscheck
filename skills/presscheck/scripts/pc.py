#!/usr/bin/env python3
"""Presscheck tools: make and treat pictures, render a design, make a proof sheet to look at.
Needs Python 3.9+ and Chrome, Chromium or Edge. Nothing to install, no network of its own.

  pc.py treat IN|- OUT.png "op args, op args, ..."   picture treatments (see: pc.py treatments)
  pc.py proof PAGE.html --size 1080x1350             render + proof sheet + measurements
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
        w, h, d = c.js(f"press({json.dumps(src)},{json.dumps(files)},{json.dumps(steps)})")
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    Path(a.output).write_bytes(base64.b64decode(d.split(",", 1)[1]))
    print(f"{a.output}  {w}x{h}   look at it before you use it")


def scene(a):
    w, h = parse_size(a.size)
    if not Path(a.scene).is_file():
        die(f"no such scene file: {a.scene}")
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", a.behind) or die(f'--behind is a colour like #e9e4da (got "{a.behind}")')
    rgb = list(bytes.fromhex(m[1]))
    n = 24 if a.draft else a.samples
    if a.draft:
        k = min(1, 520 / max(w, h))
        w, h = round(w * k), round(h * k)
    with Chrome() as c:
        c.s.settimeout(a.limit + 120)
        c.js((HERE / "scene.js").read_text(encoding="utf-8") + f";window.studioLimit={a.limit * 1000};0")
        d, got, ms = c.js(f"studio({json.dumps(Path(a.scene).read_text(encoding='utf-8'))},{w},{h},{n},{json.dumps(a.cut)},{json.dumps(rgb)})")
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    Path(a.output).write_bytes(base64.b64decode(d.split(",", 1)[1]))
    print(f"{a.output}  {w}x{h}, {got} samples in {ms / 1000:.0f} s" + ("  (stopped at --limit; it may look grainy)" if got < n else "") + "   look at it before you use it")


def parse_size(s):
    try:
        w, h = s.lower().split("x")
        return int(w), int(h)
    except ValueError:
        die(f'--size is WIDTHxHEIGHT in pixels, for example 1080x1350 (got "{s}")')


def open_page(c, page, w, h, scale, wait):
    file, tail = re.fullmatch(r"([^#?]*)(.*)", page).groups()  # app.html#held and page.html?day=2 are pages too
    url = page if "://" in page else Path(file).resolve().as_uri() + tail if Path(file).exists() else die(f"no such page: {page}")
    c.view(w, h, scale, w < 600)
    c.goto(url)
    for s in c.click or []:
        if not c.js(f"(e=>e?(e.click(),new Promise(r=>setTimeout(r,250,1))):0)(document.querySelector({json.dumps(s)}))"):
            die(f"--click found nothing for {s}")
    late = c.js("Promise.race([document.fonts.ready.then(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>0)))).then(()=>0),new Promise(r=>setTimeout(r,20000,1))]).then(v=>new Promise(r=>setTimeout(r,%d,v)))" % int(wait * 1000))
    if late:
        print("fonts or pictures were still loading after 20 s; the picture may show fallbacks. Run it again.", file=sys.stderr)


def render(c, page, w, h, scale, wait, full):
    open_page(c, page, w, h, scale, wait)
    if full:  # let scroll reveals run before measuring the whole page
        c.js("(async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=innerHeight*.7){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,120))}scrollTo({top:0,behavior:'instant'});await new Promise(r=>setTimeout(r,300))})()")
        h = max(h, min(c.js("document.documentElement.scrollHeight"), 14000))
    return h, c.png(w, h)


def shot(a):
    w, h = parse_size(a.size)
    with Chrome() as c:
        c.click = a.click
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
        c.click = a.click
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


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # so a stopped run still closes its browser
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="treat|scene|proof|shot|treatments")
    p = sub.add_parser("treat", help="run picture treatments in order")
    p.add_argument("input", help="a picture, or - to start from nothing (first op: canvas W H #hex)")
    p.add_argument("output")
    p.add_argument("recipe", help='for example "size 1080 1350, mono, levels 30 210, halftone 8 45 #1a1a1a #f3f0ea"')
    p.set_defaults(f=treat)
    p = sub.add_parser("scene", help="render an object from a GLSL scene file (see references/pictures.md)")
    p.add_argument("scene")
    p.add_argument("output")
    p.add_argument("--size", required=True, help="WIDTHxHEIGHT in pixels")
    p.add_argument("--cut", action="store_true", help="transparent background, so type can sit behind the object")
    p.add_argument("--behind", default="#9a9ca0", help="backdrop colour; use the page's colour so edges blend; for glass use a neutral grey, which it would otherwise be tinted by (default a mid grey)")
    p.add_argument("--draft", action="store_true", help="small and grainy, in a second or two: use it until shape, light and framing are right")
    p.add_argument("--samples", type=int, default=240, help="more is smoother (default 240)")
    p.add_argument("--limit", type=int, default=100, help="stop after this many seconds and keep what is there (default 100). Large glass scenes can need 300: run those in the background, one at a time")
    p.set_defaults(f=scene)
    for name, fn in (("proof", proof), ("shot", shot)):
        p = sub.add_parser(name)
        p.add_argument("page", help="HTML file, or a URL you own such as http://localhost:3000")
        if name == "shot":
            p.add_argument("output")
        else:
            p.add_argument("--out", help="name for the files, without ending (default: presscheck/PAGE-WIDTHxHEIGHT)")
        p.add_argument("--size", required=True, help="WIDTHxHEIGHT in CSS pixels")
        p.add_argument("--scale", type=float, default=2 if name == "shot" else 1, help="pixels per CSS pixel")
        p.add_argument("--full", action="store_true", help="the whole page, not only the first screen")
        p.add_argument("--wait", type=float, default=.8, help="seconds to wait for load animations")
        p.add_argument("--click", metavar="SELECTOR", action="append", help="click this first, to see another state, for example --click '#reserve'; repeat it for several steps")
        p.set_defaults(f=fn)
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
