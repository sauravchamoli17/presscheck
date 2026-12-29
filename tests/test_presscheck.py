"""Runs every tool once against small made-up files. Needs Python 3.9+ and a Chrome, Chromium or Edge. python3 tests/test_presscheck.py"""
import re, struct, subprocess, sys, tempfile, unittest, zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills/presscheck"
PC = SKILL / "scripts/pc.py"
TMP = Path(tempfile.mkdtemp())


def pc(*a):
    r = subprocess.run([sys.executable, str(PC), *map(str, a)], capture_output=True, text=True, cwd=TMP, timeout=170)
    return r.returncode, r.stdout + r.stderr


def png(path):
    """size, and rows of (r, g, b, a), for the plain 8-bit PNGs Chrome writes"""
    b = Path(path).read_bytes(); i, idat = 8, b""
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]; kind, body = b[i + 4:i + 8], b[i + 8:i + 8 + n]; i += n + 12
        if kind == b"IHDR": w, h, _, ct = struct.unpack(">IIBB", body[:10])
        if kind == b"IDAT": idat += body
    ch = {2: 3, 6: 4}[ct]; raw = zlib.decompress(idat); prev = bytearray(w * ch); rows = []
    for y in range(h):
        f, line = raw[y * (w * ch + 1)], bytearray(raw[y * (w * ch + 1) + 1:(y + 1) * (w * ch + 1)])
        for x in range(w * ch):
            a = line[x - ch] if x >= ch else 0; u = prev[x]; c = prev[x - ch] if x >= ch else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + u) & 255
            elif f == 3: line[x] = (line[x] + (a + u) // 2) & 255
            elif f == 4:
                p = a + u - c; pa, pb, pk = abs(p - a), abs(p - u), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pk else u if pb <= pk else c)) & 255
        prev = line
        rows.append([tuple(line[k:k + ch]) + (() if ch == 4 else (255,)) for k in range(0, w * ch, ch)])
    return w, h, rows


class Tools(unittest.TestCase):
    def test_every_recipe_in_the_guide_runs(self):
        text = (SKILL / "references/pictures.md").read_text()
        chains = [c for c in re.findall(r"^\| [^|`]+\| `([^`]+)` \|$", text, re.M)]
        self.assertGreater(len(chains), 6)
        code, out = pc("treat", "-", "base.png", "canvas 300 360 #fff; form orb 2; blur 20; grain .2"); self.assertEqual(code, 0, out)
        with ThreadPoolExecutor(4) as ex:
            for c, (code, out) in zip(chains, ex.map(lambda q: pc("treat", "-" if q[1].startswith("canvas") else "base.png", f"r{q[0]}.png", q[1].replace("1080 1350", "300 360")), enumerate(chains))):
                self.assertEqual(code, 0, f"{c}\n{out}")

    def test_threshold_gives_two_colours(self):
        code, out = pc("treat", "-", "two.png", "canvas 120 90 #fff; form orb; threshold 128 #112233 #ddeeff"); self.assertEqual(code, 0, out)
        w, h, rows = png(TMP / "two.png"); self.assertEqual((w, h), (120, 90))
        pure = sum(p[:3] in ((0x11, 0x22, 0x33), (0xDD, 0xEE, 0xFF)) for r in rows for p in r)
        self.assertGreater(pure, w * h * .99)  # a few edge pixels are smoothed on purpose

    def test_wrong_names_say_what_to_use(self):
        code, out = pc("treat", "-", "x.png", "canvas 50 50 #fff; halftoen 9"); self.assertNotEqual(code, 0); self.assertIn("halftone", out)
        code, out = pc("treat", "-", "x.png", "canvas 50 50 #fff; levels a b"); self.assertNotEqual(code, 0); self.assertIn("levels black white", out)

    def test_example_scenes_render_with_a_clear_background(self):
        for f in sorted((SKILL / "references/scenes").glob("*.glsl")):
            code, out = pc("scene", f, f"{f.stem}.png", "--size", "200x240", "--cut", "--samples", "8"); self.assertEqual(code, 0, out)
            w, h, rows = png(TMP / f"{f.stem}.png"); self.assertEqual((w, h), (200, 240))
            self.assertEqual(rows[2][2][3], 0, f"{f.name}: the corner should be clear"); self.assertEqual(rows[130][100][3], 255, f"{f.name}: the middle should be solid")

    def test_scene_errors_point_at_the_users_line(self):
        (TMP / "bad.glsl").write_text("vec2 scene(vec3 p){\n  return vec2(spher(p, 1.), 1.);\n}\nvoid look(float id, vec3 p, vec3 n, inout Mat m){}\n")
        code, out = pc("scene", "bad.glsl", "bad.png", "--size", "100x100", "--draft"); self.assertNotEqual(code, 0); self.assertRegex(out, r"0:2.*spher")

    def test_proof_finds_the_faults(self):
        (TMP / "bad.html").write_text("""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><style>body{margin:0;background:#fff;font:20px Helvetica,Arial}.a{color:#ccc}.b{position:absolute;top:10px;left:10px}.w{width:900px;height:9px;background:#eee}.n{font-family:Nosuchface,serif}</style>
<p class=b>First words here</p><p class=b>Other words here</p><p class=a style="margin-top:120px">Pale text nobody reads</p><p class=n>Missing font</p><div class=w></div><img src=gone.png>""")
        code, out = pc("proof", "bad.html", "--size", "400x400"); self.assertEqual(code, 0, out)
        for want in ("scrolls sideways", "contrast", "overlaps", "Nosuchface", "gone.png"): self.assertIn(want, out)
        self.assertTrue((TMP / "presscheck/bad-400x400.png").exists() and (TMP / "presscheck/bad-400x400-proof.png").exists())

    def test_proof_is_silent_on_a_clean_page(self):
        (TMP / "ok.html").write_text("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><style>body{margin:40px;background:#fff;color:#111;font:20px Helvetica,Arial}</style><h1>Clean</h1><p>Plain dark words on white.</p>")
        code, out = pc("proof", "ok.html", "--size", "400x400"); self.assertEqual(code, 0, out); self.assertIn("nothing measurable", out)

    def test_proof_measures_a_smooth_scrolling_page_where_it_is(self):
        (TMP / "long.html").write_text("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><style>html{scroll-behavior:smooth}body{margin:0;font:20px Helvetica,Arial}div{height:300px;padding:40px;box-sizing:border-box}.d{background:#111;color:#fff}.l{background:#fff;color:#111}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);color:#fff}</style><h1 class=sr>For screen readers</h1>" + "<div class=d>White on dark words</div><div class=l>Dark on white words</div>" * 8)
        code, out = pc("proof", "long.html", "--size", "390x600", "--full"); self.assertEqual(code, 0, out); self.assertIn("nothing measurable", out)

    def test_click_shows_another_state_and_close_ups_are_cut(self):
        (TMP / "tap.html").write_text("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><style>body{margin:0;background:#fff}button{position:absolute;left:200px;top:200px;width:100px;height:100px}</style><button id=b onclick=\"document.body.style.background='#c00000';this.remove()\">Go</button>")
        code, out = pc("proof", "tap.html", "--size", "400x400", "--click", "#b"); self.assertEqual(code, 0, out)
        for i in range(1, 5):
            w, h, rows = png(TMP / f"presscheck/tap-400x400-q{i}.png"); self.assertEqual((w, h), (400, 400)); self.assertEqual(rows[200][200][:3], (0xC0, 0, 0))
        code, out = pc("shot", "tap.html#b", "hash.png", "--size", "100x100"); self.assertEqual(code, 0, out)
        code, out = pc("shot", "tap.html", "x.png", "--size", "400x400", "--click", "#nope"); self.assertNotEqual(code, 0); self.assertIn("#nope", out)

    def test_rotate_crop_leaves_no_empty_corner(self):
        code, out = pc("treat", "-", "rot.png", "canvas 120 80 #336699; rotate 15 crop"); self.assertEqual(code, 0, out)
        w, h, rows = png(TMP / "rot.png"); self.assertEqual((w, h), (120, 80)); self.assertTrue(all(rows[y][x][3] == 255 for y in (0, h - 1) for x in (0, w - 1)))


class Text(unittest.TestCase):
    def test_every_file_the_skill_points_to_exists(self):
        for f in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            for ref in re.findall(r"`((?:references/)?[\w/-]+\.(?:md|glsl))`", f.read_text()):
                self.assertTrue(any((b / ref).exists() for b in (SKILL, SKILL / "references", SKILL / "references/scenes")), f"{f.name} -> {ref}")

    def test_skill_stays_short(self):
        t = (SKILL / "SKILL.md").read_text(); self.assertLess(len(t), 7000)
        self.assertLess(len(re.search(r"description: (.*)", t).group(1)), 1024)


if __name__ == "__main__":
    unittest.main()
