# Blender

Use it when Blender is installed (`command -v blender`, or `/Applications/Blender.app/Contents/MacOS/Blender` on a Mac) and the picture needs wood, cloth, sand, snow, crumbs, modelled letters, or one family of objects for a whole site. Otherwise the studio in `pictures.md` needs nothing installed.

`scripts/studio.py` has the parts that take longest to get right. A scene file:

```python
import sys; sys.path.insert(0, "SKILL/scripts"); from studio import *
setup(1400, 1000, draft=True)                     # drop draft for the final picture
w = wood()                                        # scale=10 for things a hand holds
for i in range(4): box((-1.1, -.3 + i*.16, .5), (1.1, -.16 + i*.16, .56), w)
for x in (-.9, .9): box((x - .05, -.28, 0), (x + .05, .3, .5), w)
turn([(0,.56), (.09,.56), (.13,.62), (.14,.72), (.12,.8), (.11,.8), (.1,.72), (0,.6)], plain("#2f6f5a", .25, coat=.6), at=(-.4, 0, 0))
camera((-3.2, -7, 1.7), (0, 0, .42), lens=95)
light("day")                                      # day soft dusk night table
shoot("bench.png", shadow="#1d3a34")              # cut out, with a shadow in a deep shade of the page's colour
```

Run `blender -b --factory-startup -P bench.py`, about 10 s for a draft and 30–90 s for a final. One render at a time.

- **Shapes:** `box turn tube words sheet copy soften mesh`. **Materials:** `plain wood cloth glass glow ground`, or `Mat()` for your own. Read the file's comments; everything returns the Blender object, so you can go on with `bpy`.
- **A family of pictures** (a site, an app): put camera, light and materials in one file and import it in each scene, so all pictures share them. `camera(…, level=True)` keeps the horizon at one height from picture to picture.
- **Layers:** `shoot(…, apart=True)` saves the shadow by itself, so a headline can lie between shadow and thing. Render far, middle and near as separate pictures if they should slide against each other.
- **From above:** `camera((0, 0, 9), (0, 0, 0))` with `light("table")`: tools, food, parts on a table, all easy to keep consistent.
- **Real things:** measure them. Look up or recall true sizes, list the parts, then model the five that show. Bevel every edge a little. Two hero objects, well made, beat ten.
- **What goes wrong:** smoothing (subdivision) on a face with a hundred corners hangs for minutes; the same board repeated with the same knots (give each object its own place, `wood()` does this); hair and pale grains coming out darker than their colour; letters modelled too thick; shadows from two directions; a very low sun, whose shadow leaves the picture.
- A small fault needs only its own region again: set `scene.render.use_border` and paste the piece in.
