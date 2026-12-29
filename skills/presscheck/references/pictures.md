# Pictures

## Which kind

1. **A picture was given** → treat it. Never place it as it came.
2. **A real, solid object is the idea** → render it in the studio (below). This is the strongest option when no photo exists.
3. **A material or phenomenon** (water, light, sound, heat, cloth, terrain) → a canvas or WebGL field you write (two layers, ground and water, let type sit between them; keep a still picture as the fallback), or `PC treat - out.png "canvas …; field …"`, then treated like a photo.
4. **A drawing** → only in a look with its own marks: cut paper, woodblock, stencil, engraving, enamel. Build it from many irregular paths, with one light direction and overlaps, not from default shapes: thousands of small directed cuts, denser in the shade of a simple rounded form, make a convincing linocut in canvas.
5. **The words** → `type.md`, last section.
6. **Free archives,** if network and time allow and the user is fine with it: NASA, The Met, Rijksmuseum, Cleveland Museum of Art, Biodiversity Heritage Library. Check the licence of the single picture, keep the credit line.

Draw nothing flat that you cannot draw well: hands, faces, animals and whole vehicles usually fail. Show a part, a shadow, a tool, a trace, or a tight crop instead.

## Treat a photo

`PC treat in.jpg out.png "op a b; op c; …"` runs from left to right; `PC treatments` lists all operations with their arguments. Order that works: `size` → `levels` → colour (`mono`, `map`) → optics (`blur`, `smear`, `bloom`, `fluted`) → screen (`halftone`, `lines`, `bitmap`) → `grain` or `paper` last.

| Result | Chain to start from |
|---|---|
| One family of colour | `size 1080 1350 .5 .4; levels 20 235; map #14080a #a3261c #f0a04a #fbeed2; grain .1` |
| Two-ink print | `mono; levels 30 225; halftone 9 35 #1d2f6f #f2ead8; paper .5; misprint 2` |
| Photocopy | `mono; levels 60 190; threshold 128 #111 #e9e4d8; grain .15` |
| Picture melting into paper | `mono; levels 30 220; fade top .45 #fff; halftone 11 45 #7c1f16 #efe6d6` |
| X-ray | `mono; invert; levels 40 210; map #05070a #8fa6b5 #f4f8fa` |
| Night, one light | `mono; levels 110 255 .7; map #04070c #14303f #7fa9b5 #eef4ee; vignette .7; light .5 .45 .3 #ffb86b .55; bloom 35 .6 150; grain .1` |
| Engraving | `mono; levels 20 230; lines 6 20 #1b1b1b #efe9dc` |
| Grainy gradient, no photo | `canvas 1080 1350 #fff; form arc 3; blur 90; map #0c1026 #c2374a #f3a55c #e9e4da; grain .14` |

Grain is counted in real pixels: on a picture made at twice the shown size use half the amount.

Then look at the result alone. It should be good without any type. A strong picture has a real dark, a real light, and one shape you could draw from memory.

Cut a subject out with `key` when it stands on a plain ground; otherwise draw a `clip-path` or SVG mask round it, a hair inside the edge.

## The studio: render an object

`PC scene thing.glsl out.png --size 1400x1400 --cut --behind '#E9B7A8'`

If Blender is installed, the tested starter in `blender.md` gives wood, cloth, sand, modelled letters and whole families of objects; prefer it for a site with several pictures. The advice under "Make it look real" holds for both.

You write the shapes and materials, it traces real light: soft shadows, glass, metal, glaze. Start from a file in `references/scenes/` (`pear.glsl` for organic things and skin, `bottle.glsl` for glass and liquid, `vase.glsl` for turned, fluted and glazed things, `key.glsl` for metal and for things lying flat, seen from above) and change it.

```glsl
vec2 scene(vec3 p){ … return vec2(distance, id); }        // id 0 = invisible floor that only catches the shadow
void look(float id, vec3 p, vec3 n, inout Mat m){ … }     // color rough metal glass ior glow coat
void camera(out vec3 from, out vec3 at, out float fov, out float blur){ … }   // optional
vec3 studio(vec3 d){ … }                                  // optional: the lights, built from softbox(d, towards, size, edge)
```

Helpers: `sphere(p,r)` `box(p,half,round)` `torus(p,R,r)` `cyl(p,r,halfHeight,round)` `capsule(p,a,b,r)` `cone(p,r1,r2,halfHeight)`; `join(a,b)` puts two things together, `smin/smax(a,b,k)` melt or cut softly; `rot(a)` for `p.xz *= rot(.4)`; `ringOf(p,n)` repeats round the y axis; `noise(p)` `fbm(p)`; `hex(0xRRGGBB)`. y is up, 1 unit is about a hand; the default camera sits 6 away. Move a part with `p - vec3(x,y,z)`.

**Make it look real**
- Work with `--draft` until silhouette, framing and light are right, then run once at full size: 20–60 s for a plain object at 1400 px, several minutes for glass, polished metal or 2000 px (background, one at a time).
- Real things have thickness, a small rounding on each edge, seams, and slight unevenness (`+ .01*fbm(p*3.)`). Copy proportions from the true object; list its parts first.
- Colour varies: mix two close colours with `fbm`, add specks, wear at the edges. Nothing real is one flat value.
- Multiply distances by .5–.9 when bending, twisting or adding ridges, or holes appear.
- One big softbox high on one side, a weak cool one opposite. For drama, raise the first, drop the base light to .03.
- Low camera (`from.y` .3–.8) and a long lens (`fov` 20–30, far away) look like product photography; high and close looks like a toy.
- Fine repeating relief (ridges, weave) turns to moiré when shown small: make it coarser than 4 px on the sheet, or leave it out.
- Glass: keep whatever is inside clear of the wall, and render with a neutral `--behind`.
- Chrome and polished metal mirror `--behind`, so with the page's own colour their edges vanish into it. Give a much darker neutral one together with `--cut`.
- Words on an object: set them in HTML over the render with `transform` and `mix-blend-mode: multiply`, or avoid the need.
- Look at the finished render in close-ups before you place it: contact points, rims, where two parts meet, where liquid meets its vessel. Render the phone crop again if its framing differs, and inspect that one too.
- Three to seven parts are enough. Put the effort in one hero object and repeat it if you need many.

## Put it on the sheet

```html
<div class="sheet">                 <!-- background: the same colour as --behind -->
  <h1>BIG WORD</h1>                 <!-- z-index 1 -->
  <img src="thing.png" alt="…">     <!-- z-index 2, made with --cut, covers part of a letter -->
  <h1 aria-hidden="true" class="front">BIG WORD</h1>   <!-- optional z-index 3, clip-path to one letter: the object now threads through -->
  <p class="small">…</p>
</div>
```

- `--cut` keeps the shadow, so it falls on the word behind it as well. On a coloured page give it a deep shade of that colour: `--shadow '#1d3a34 .8'`. It only knows a floor, y up: for something hanging on a wall, lay it on the floor and shoot from straight above. Place the object where a word stays readable with a part covered: middles of letters, not their left edges.
- Render at 1.5–2 times the size you show. Crop with the sheet's edge, not with a frame.
- Grade the whole sheet together at the end: one grain layer over picture and ground, not over small type.
- Words that stand on something in the picture (a shelf, a step, a wall): use a level camera facing it squarely and a round scale, such as 1 unit = 100 px, so positions in the scene are positions in CSS.
- Every word stays clear of busy detail. If the object needs the space where the small print sits, move the object, not the contrast.
- Several objects: one scene, or one file each with the same `camera()` and `studio()` copied over, so light and shadows agree.
- For a real site finish with `PC treat thing.png thing.webp "size 1400 1400"`: a tenth of the weight, transparency kept.
