"""Presscheck studio for Blender 4.2+. Your own scene file starts with

    import sys; sys.path.insert(0, "SKILL/scripts"); from studio import *

and runs with  blender -b --factory-startup -P thing.py . Units are metres, z is up, the camera looks along +y.

    setup(1400, 1400)                                  size of the picture; draft=True for a quick look
    box((-1, 0, 0), (1, .4, .05), wood())              corner to corner; the grain runs along the longest side
    camera((0, -9, 1.2), (0, 0, .8), lens=85)          a long lens from far away; level=True keeps uprights upright
    light("day")                                       day, soft, dusk, night, table
    shoot("thing.png", shadow="#1d3a34")               the object cut out, its shadow in that colour, on any page
"""
import math, random
import bpy
import numpy as np
from mathutils import Matrix, Vector

D = bpy.data


def lin(h):
    v = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v) + (1,)


def _device(gpu):
    s, p = bpy.context.scene, bpy.context.preferences.addons["cycles"].preferences
    s.cycles.device = "CPU"
    for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI") if gpu else ():
        try:
            p.compute_device_type = kind
            p.get_devices()
        except TypeError:
            continue
        if any(d.type == kind for d in p.devices):
            for d in p.devices:
                d.use = d.type == kind
            s.cycles.device = "GPU"
            return


def setup(w, h, samples=160, draft=False, exposure=0, contrast="Medium High Contrast", seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(seed)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    _device(True)
    c, r = s.cycles, s.render
    c.samples, c.use_denoising, c.max_bounces, c.transparent_max_bounces = 32 if draft else samples, True, 8, 16
    c.use_adaptive_sampling, c.sample_clamp_indirect, c.tile_size = True, 6, 512
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.film_transparent = w, h, 30 if draft else 100, True
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    s.view_settings.view_transform, s.view_settings.exposure = "AgX", exposure
    s.view_settings.look = "AgX - " + contrast
    s.world = D.worlds.new("w")
    return s


# ---- materials -------------------------------------------------------------------------------------------------
class Mat:
    """A few lines of shader without the node editor: m = Mat(); m.noise(8) gives a socket, m.math('ADD', a, b) joins."""

    def __init__(self, name="m"):
        self.m = D.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.out = self.t.nodes.new("ShaderNodeOutputMaterial")

    def put(self, socket, v):
        self.t.links.new(v, socket) if isinstance(v, bpy.types.NodeSocket) else setattr(socket, "default_value", v)

    def node(self, kind, _n=0, **ins):
        n = self.t.nodes.new("ShaderNode" + kind)
        for k, v in ins.items():
            self.put(n.inputs[k.replace("_", " ")], v)
        return n

    def math(self, op, a, b=0.):
        n = self.t.nodes.new("ShaderNodeMath")
        n.operation = op
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        return n.outputs[0]

    def where(self, stretch=(1, 1, 1), shift=0.):
        """object coordinates, stretched; every object gets its own piece of the pattern"""
        n = self.t.nodes.new("ShaderNodeVectorMath")
        n.operation = "MULTIPLY_ADD"
        self.put(n.inputs[0], self.node("TexCoord").outputs["Object"])
        n.inputs[1].default_value = stretch
        r = self.node("ObjectInfo").outputs["Random"]
        self.put(n.inputs[2], self.node("CombineXYZ", X=self.math("MULTIPLY", r, 83.), Y=self.math("MULTIPLY", r, 317.), Z=shift).outputs[0])
        return n.outputs[0]

    def noise(self, scale=5., detail=3., at=None):
        return self.node("TexNoise", Vector=at or self.where(), Scale=scale, Detail=detail).outputs[0]

    def ramp(self, f, *stops):
        n = self.node("ValToRGB", Fac=f)
        e = n.color_ramp.elements
        while len(e) < len(stops):
            e.new(.5)
        for el, (p, c) in zip(e, stops):
            el.position, el.color = p, lin(c) if isinstance(c, str) else (c, c, c, 1)
        return n.outputs[0]

    def blend(self, f, a, b, mode="MIX"):
        n = self.t.nodes.new("ShaderNodeMixRGB")
        n.blend_type = mode
        for i, v in enumerate((f, a, b)):
            self.put(n.inputs[i], lin(v) if isinstance(v, str) else v)
        return n.outputs[0]

    def bump(self, height, strength=.3, depth=.003):
        return self.node("Bump", Height=height, Strength=strength, Distance=depth).outputs[0]

    def done(self, color, rough=.5, metal=0., normal=None, **more):
        n = self.node("BsdfPrincipled", Base_Color=lin(color) if isinstance(color, str) else color, Roughness=rough, Metallic=metal, **more)
        if normal:
            self.put(n.inputs["Normal"], normal)
        self.t.links.new(n.outputs[0], self.out.inputs[0])
        return self.m


def plain(color, rough=.5, metal=0., uneven=.12, coat=0.):
    """Painted, moulded or metal, never one flat value."""
    m = Mat("plain")
    n = m.noise(3., 5.)
    return m.done(m.blend(m.math("MULTIPLY", n, uneven * 2), color, m.blend(1., color, (.55, .5, .48, 1), "MULTIPLY")), m.math("ADD", rough - .06, m.math("MULTIPLY", n, .12)), metal, m.bump(m.noise(160., 2.), .06, .001), Coat_Weight=coat)


def wood(light="#ddb07a", dark="#a5703f", rings=90., rough=.6, scale=1.):
    """Sawn softwood; the grain follows the object's x axis (box() takes care of that). scale 10 for things a hand holds."""
    m, k = Mat("wood"), scale
    wide = m.noise(1., 3., m.where((1.1 * k, 5 * k, 5 * k)))
    q = m.node("SeparateXYZ", Vector=m.node("TexCoord").outputs["Object"])
    r = m.node("ObjectInfo").outputs["Random"]
    y, z = m.math("ADD", q.outputs[1], m.math("MULTIPLY", r, .12 / k)), m.math("ADD", q.outputs[2], .05 / k)
    d = m.math("SQRT", m.math("ADD", m.math("MULTIPLY", y, y), m.math("MULTIPLY", z, z)))
    f = m.math("FRACT", m.math("MULTIPLY", m.math("ADD", d, m.math("MULTIPLY", wide, .075 / k)), rings * k))
    late = m.ramp(f, (0, .35), (.12, 0.), (.45, .12), (.9, 1.), (1, .4))
    fibre = m.noise(1., 2., m.where((6 * k, 260 * k, 260 * k)))
    a = m.math("ADD", m.math("MULTIPLY", late, .6), m.math("MULTIPLY", m.math("SUBTRACT", fibre, .5), .5))
    a = m.math("ADD", a, m.math("MULTIPLY", m.math("SUBTRACT", wide, .5), .5))
    c = m.blend(1., m.blend(m.math("MINIMUM", m.math("MAXIMUM", a, 0.), 1.), light, dark), m.ramp(r, (0, .72), (1, 1.)), "MULTIPLY")
    return m.done(c, rough, 0., m.bump(m.math("ADD", m.math("MULTIPLY", late, .4), fibre), .25, .002 / k))


def cloth(color, thread=500.):
    m = Mat("cloth")
    q = m.node("SeparateXYZ", Vector=m.node("TexCoord").outputs["Object"])
    w = m.math("MULTIPLY", m.math("SINE", m.math("MULTIPLY", m.math("ADD", q.outputs[0], q.outputs[1]), thread)), m.math("SINE", m.math("MULTIPLY", q.outputs[2], thread)))
    return m.done(m.blend(m.math("MULTIPLY", m.noise(4.), .35), color, m.blend(1., color, (.6, .6, .6, 1), "MULTIPLY")), .9, 0., m.bump(w, .35, .002), Sheen_Weight=.35)


def glass(tint="#f4faf8", rough=0., ior=1.45):
    return Mat("glass").done(tint, rough, 0., Transmission_Weight=1., IOR=ior)


def glow(color, power=5.):
    m = Mat("glow")
    m.t.links.new(m.node("Emission", Color=lin(color), Strength=power).outputs[0], m.out.inputs[0])
    return m.m


def ground(color="#e6e8ee", grain=30., height=.05):
    """Snow, sand, soil, flour: give it to a sheet() that lies under the thing."""
    m = Mat("ground")
    n = m.math("ADD", m.math("MULTIPLY", m.noise(grain, 6.), .35), m.noise(grain / 12, 4.))
    return m.done(m.blend(m.math("MULTIPLY", n, .3), color, m.blend(1., color, (.7, .7, .75, 1), "MULTIPLY")), .8, 0., m.bump(n, .4, height))


# ---- shapes ----------------------------------------------------------------------------------------------------
def mesh(verts, faces, mat, smooth=False):
    m = D.meshes.new("m")
    m.from_pydata([tuple(v) for v in verts], [], faces)
    m.update()
    m.materials.append(mat)
    m.polygons.foreach_set("use_smooth", [smooth] * len(m.polygons))
    o = D.objects.new("o", m)
    bpy.context.scene.collection.objects.link(o)
    return o


def soften(o, width, steps=3):
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = width, steps, "ANGLE"
    return o


def box(lo, hi, mat, edge=.004):
    lo, hi = Vector(lo), Vector(hi)
    d = (hi - lo) / 2
    i = max(range(3), key=lambda k: d[k])
    p = [(0, 1, 2), (1, 2, 0), (2, 0, 1)][i]
    h = [d[k] for k in p]
    o = mesh([(x * h[0], y * h[1], z * h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
    m = Matrix.Identity(4)
    for a in range(3):
        for b in range(3):
            m[b][a] = 1 if b == p[a] else 0
    m.translation = (lo + hi) / 2
    o.matrix_world = m
    return soften(o, min(edge, min(d) * .8), 2) if edge else o


def turn(profile, mat, at=(0, 0, 0), seg=96):
    """Turned things (bowl, bottle, wheel, knob): a list of (radius, height) from the bottom to the top."""
    v = [(r * math.cos(t), r * math.sin(t), z) for r, z in profile for t in (2 * math.pi * k / seg for k in range(seg))]
    f = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(profile) - 1) for k in range(seg)]
    f += [tuple(range(seg))[::-1], tuple((len(profile) - 1) * seg + k for k in range(seg))]
    o = mesh(v, f, mat, True)
    o.location = at
    n = o.modifiers.new("n", "EDGE_SPLIT")
    n.split_angle = math.radians(40)
    return o


def tube(points, r, mat, closed=False, flat=None, tilt=0):
    """Rope, wire, handle, stalk through points; flat=(width, thickness) makes a strap; tilt turns it, 90 lays it down."""
    c = D.curves.new("c", "CURVE")
    c.dimensions, c.resolution_u, c.bevel_resolution, c.use_fill_caps = "3D", 40, 8, True
    s = c.splines.new("BEZIER")
    s.bezier_points.add(len(points) - 1)
    for b, p in zip(s.bezier_points, points):
        b.co, b.handle_left_type, b.handle_right_type, b.tilt = p, "AUTO", "AUTO", math.radians(tilt)
    s.use_cyclic_u = closed
    if flat:
        c.extrude, c.bevel_depth = flat[0] / 2, flat[1] / 2
    else:
        c.bevel_depth = r
    o = D.objects.new("t", c)
    bpy.context.scene.collection.objects.link(o)
    c.materials.append(mat)
    return o


def words(text, font, mat, size=1., depth=.05, at=(0, 0, 0), rot=(90, 0, 0), edge=.004):
    """Modelled lettering; font is the path of a .ttf or .otf file."""
    c = D.curves.new("w", "FONT")
    c.body, c.size, c.extrude, c.bevel_depth, c.bevel_resolution, c.align_x = text, size, depth / 2, edge, 3, "CENTER"
    c.font = D.fonts.load(font)
    o = D.objects.new("w", c)
    bpy.context.scene.collection.objects.link(o)
    c.materials.append(mat)
    o.location, o.rotation_euler = at, [math.radians(a) for a in rot]
    return o


def sheet(size, mat, z=0., waves=0., cuts=120):
    """A piece of ground, water or cloth; waves is how high it rolls."""
    from mathutils import noise
    n = cuts + 1
    p = [((i / cuts - .5) * size, (j / cuts - .5) * size) for j in range(n) for i in range(n)]
    v = [(x, y, z + waves * noise.noise((x * 1.7 / size * 3, y * 1.7 / size * 3, 3.1))) for x, y in p]
    return mesh(v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(cuts) for i in range(cuts)], mat, True)


def copy(o, at, turned=0., scale=1.):
    c = o.copy()
    bpy.context.scene.collection.objects.link(c)
    c.location, c.scale = at, [scale] * 3
    c.rotation_euler.z += math.radians(turned)
    return c


# ---- camera, light, picture ------------------------------------------------------------------------------------
def camera(at_from, at, lens=85, level=False, blur=None):
    """level=True looks straight ahead and shifts the frame instead of tilting: uprights stay upright, and the horizon
    sits at the same height in every picture of the set. blur is an f-number such as 2.8."""
    c = D.cameras.new("c")
    c.lens = lens
    o = D.objects.new("c", c)
    bpy.context.scene.collection.objects.link(o)
    a, b = Vector(at_from), Vector(at)
    d = b - a
    if level:
        c.shift_y = d.z / math.hypot(d.x, d.y) * lens / c.sensor_width
        d.z = 0
    o.location = a
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler() if math.hypot(d.x, d.y) > 1e-6 else (0, 0, 0)
    if blur:
        c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = True, (b - a).length, blur
    bpy.context.scene.camera = o
    return o


def lamp(direction, power, color="#ffffff", soft=10.):
    """Light from far away. direction points from the thing to the lamp; soft is its width in degrees."""
    l = D.lights.new("l", "SUN")
    l.energy, l.color, l.angle = power, lin(color)[:3], math.radians(soft)
    o = D.objects.new("l", l)
    o.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def sky(color, power=1.):
    w = bpy.context.scene.world
    w.use_nodes = True
    b = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if b is None:
        b, o = w.node_tree.nodes.new("ShaderNodeBackground"), w.node_tree.nodes.new("ShaderNodeOutputWorld")
        w.node_tree.links.new(b.outputs[0], o.inputs[0])
    b.inputs[0].default_value, b.inputs[1].default_value = lin(color), power


def light(kind="day"):
    """One strong light from the upper left, one weak answer. Use the same kind for every picture of a set."""
    main, side, air = {
        "day": ((-1, -.7, 1.1), 4.2, "#fff3e0", 4), "soft": ((-1, -.6, 1.4), 3., "#fff8f0", 45), "dusk": ((-1, -.5, .32), 3.4, "#ffb088", 5),
        "night": ((-.8, -.3, 1.), .5, "#9fb8e0", 6), "table": ((-1, .8, .75), 4., "#fff0dc", 9)}[kind], {"dusk": ("#8fa0d8", .5), "night": ("#30406a", .1)}.get(kind, ("#cfe0ff", .5)), {
        "day": ("#cfdcf0", .55), "soft": ("#e8ecf2", .75), "dusk": ("#c9a8b8", .4), "night": ("#1a2540", .35), "table": ("#dfe4ea", .5)}[kind]
    lamp(*main)
    lamp((1, -.4, .5), side[1], side[0], 40)
    sky(*air)


def _render(path):
    s = bpy.context.scene
    s.render.filepath = path
    try:
        bpy.ops.render.render(write_still=True)
    except RuntimeError as e:  # most often: the graphics card is out of memory
        if s.cycles.device == "CPU":
            raise
        print("studio: the graphics card gave up, rendering on the processor:", str(e).strip().splitlines()[-1])
        _device(False)
        bpy.ops.render.render(write_still=True)


def _pixels(path):
    i = D.images.load(path, check_existing=False)
    a = np.empty(len(i.pixels), dtype=np.float32)
    i.pixels.foreach_get(a)
    return a.reshape(i.size[1], i.size[0], 4)


def _save(a, path):
    i = D.images.new("out", a.shape[1], a.shape[0], alpha=True)
    i.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    i.filepath_raw, i.file_format = path, "PNG"
    i.save()


def shoot(out, shadow="#000000", strength=1., floor=0., apart=False):
    """The things cut out, and their shadow on a floor at that height, in one PNG. apart=True keeps the shadow in
    OUT-shadow.png, so words can lie between it and the thing. floor=None: no shadow (you built your own ground)."""
    import os
    out = os.path.abspath(out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    _render(out)
    if floor is not None:
        things = [o for o in bpy.context.scene.objects if o.type in ("MESH", "CURVE", "FONT")]
        f = mesh([(-60, -60, floor), (60, -60, floor), (60, 60, floor), (-60, 60, floor)], [(0, 1, 2, 3)], plain("#cccccc"))
        f.is_shadow_catcher = True
        for o in things:
            o.visible_camera = False
        tmp = out[:-4] + "-shadow.png"
        _render(tmp)
        for o in things:
            o.visible_camera = True
        D.objects.remove(f)
        s, t = _pixels(tmp), [int(shadow.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        h, w = s.shape[:2]
        y, x = np.mgrid[0:h, 0:w]
        rim = np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / (min(w, h) * .12), 0, 1)
        k = np.clip((s[..., 3] - .02) / .98, 0, 1) * strength * rim * rim * (3 - 2 * rim)  # gone before the edge of the picture
        if apart:
            _save(np.dstack([np.full((h, w), c) for c in t] + [k]), tmp)
        else:
            a = _pixels(out)
            o = a[..., 3]
            al = o + k * (1 - o)
            rgb = (a[..., :3] * o[..., None] + np.array(t) * (k * (1 - o))[..., None]) / np.maximum(al, 1e-5)[..., None]
            _save(np.dstack([rgb, al]), out)
            os.remove(tmp)
    print("studio:", out, "  look at it before you use it")
