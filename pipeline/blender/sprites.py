"""Renders our own transparent foliage sprites (no third-party source material)."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
import numpy as np
which = sys.argv[-1].split(','); r = random.Random(11)
OUT = os.path.join(ROOT, 'assets/foliage')
class S:
    def __init__(s): s.v = []; s.f = []; s.c = []
    def poly(s, pts, col):
        i = len(s.v); s.v += [tuple(p) for p in pts]; s.f.append(tuple(range(i, i+len(pts)))); s.c.append(col)
    def leaf(s, p, ang, L, W, col, z=0, lobes=0, tilt=None):
        """flat-ish leaf in the XZ plane of Blender (camera looks along +Y)"""
        ca, sa = math.cos(ang), math.sin(ang); tl = tilt if tilt is not None else r.uniform(-.6, .6)
        def pt(u, w): return (p[0]+ca*u-sa*w, z+abs(w)*tl+u*tl*.4, p[1]+sa*u+ca*w)
        n = 9 if not lobes else 21; prof = []
        for i in range(n+1):
            t = i/n; w = math.sin(math.pi*t**.75)*W/2
            if lobes: w *= .72+.42*abs(math.cos(t*math.pi*lobes))
            prof.append((t*L, w))
        for sd in (1, -1):
            k = .82 if sd > 0 else 1.12; c = tuple(min(1, q*k) for q in col)
            for (u0, w0), (u1, w1) in zip(prof, prof[1:]): s.poly([pt(u0, 0), pt(u1, 0), pt(u1, sd*w1), pt(u0, sd*w0)], c)
    def line(s, a, b, w0, w1, col, z=0):
        d = V((b[0]-a[0], b[1]-a[1])); n = V((-d.y, d.x)).normalized()
        s.poly([(a[0]+n.x*w0, z, a[1]+n.y*w0), (b[0]+n.x*w1, z, b[1]+n.y*w1), (b[0]-n.x*w1, z, b[1]-n.y*w1), (a[0]-n.x*w0, z, a[1]-n.y*w0)], col)
    def disc(s, p, R, col, z=0, n=14):
        s.poly([(p[0]+R*math.cos(2*math.pi*i/n), z, p[1]+R*math.sin(2*math.pi*i/n)) for i in range(n)], col)
    def obj(s):
        me = bpy.data.meshes.new('s'); me.from_pydata(s.v, [], s.f); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        a.data.foreach_set('color', [q for f, c in zip(s.f, s.c) for _ in f for q in (*c, 1)])
        m = bpy.data.materials.new('s'); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; nt.links.new(at.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1
        me.materials.append(m); o = bpy.data.objects.new('s', me); bpy.context.collection.objects.link(o); return o
def g(base, v=.25): k = r.uniform(1-v, 1+v); y = r.uniform(-.02, .04); return (max(0, (base[0]+y)*k), base[1]*k, base[2]*k)
def shoot(name, w=1, h=1, res=512, cz=.5, objs=None):
    sc = bpy.context.scene; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(w, h); cam.location = (0, -30, cz); cam.rotation_euler = (math.pi/2, 0, 0); cam.data.clip_end = 100; sc.camera = cam
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .75
    sun = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); sun.data.energy = 1.3; sun.rotation_euler = (math.radians(50), 0, math.radians(-20)); sun.data.angle = .3; sc.collection.objects.link(sun)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3
    sc.render.film_transparent = True; sc.render.resolution_x = round(res*w/max(w, h)); sc.render.resolution_y = round(res*h/max(w, h)); sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; p = f'{OUT}/{name}.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p); W, H = im.size; a = np.array(im.pixels[:], np.float32).reshape(H, W, 4)
    rgb, al = a[..., :3].copy(), a[..., 3]; ok = al > .35; avg = rgb[ok].mean(0); step = 0   # bleed colour outwards so mipmaps have no dark fringe
    while not ok.all() and step < 24:
        acc = np.zeros_like(rgb); cnt = np.zeros((H, W), np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            o2 = np.roll(ok, (dy, dx), (0, 1)); acc += np.roll(rgb, (dy, dx), (0, 1))*o2[..., None]; cnt += o2
        new = ~ok & (cnt > 0); rgb[new] = acc[new]/cnt[new][:, None]; ok |= new; step += 1
    rgb[~ok] = avg; a[..., :3] = rgb; im.pixels[:] = a.ravel(); im.save(); print('SPRITE', name, 'coverage %.2f' % (al > .5).mean())
GREEN, DARK, VINE, GR = (.13, .27, .05), (.045, .12, .04), (.17, .34, .06), (.20, .33, .07)
def broad(s, fruit=None):
    for k in range(11):
        t = k/10; a = math.radians(90+(-1)**k*(62-38*t)); p = (0+.03*math.sin(k), .04+t*.62); L = .47-.2*t
        e = (p[0]+math.cos(a)*L, p[1]+math.sin(a)*L); s.line(p, e, .006, .002, (.12, .08, .04))
        for j in range(11):
            u = (j+1)/11; q = (p[0]+(e[0]-p[0])*u, p[1]+(e[1]-p[1])*u); s.leaf(q, a+(-1)**j*r.uniform(.4, 1.1), r.uniform(.11, .16), r.uniform(.05, .07), g(GREEN, .4), r.uniform(-.1, .1))
    s.line((0, 0), (0, .7), .012, .004, (.12, .08, .04))
for name in which:
    reset(); s = S()
    if name == 'branch_broad': broad(s); s.obj(); shoot(name)
    elif name == 'branch_pine':
        for k in range(15):
            t = k/14; a = math.radians(90+(-1)**k*(68-40*t)); p = (0, .03+t*.72); L = .46*(1-t*.62); e = (p[0]+math.cos(a)*L, p[1]+math.sin(a)*L-.03); s.line(p, e, .006, .003, (.16, .09, .05))
            for j in range(80):
                u = r.random()**.7; q = (p[0]+(e[0]-p[0])*u, p[1]+(e[1]-p[1])*u); b = a+r.choice((-1, 1))*r.uniform(.25, 1.0); l = r.uniform(.06, .105)
                s.line(q, (q[0]+math.cos(b)*l, q[1]+math.sin(b)*l), .0032, .0012, g(DARK, .5), r.uniform(-.05, .05))
        s.line((0, 0), (0, .8), .011, .004, (.16, .09, .05)); s.obj(); shoot(name)
    elif name == 'vine':
        for i in range(150):
            p = (r.uniform(-.42, .42), r.uniform(.08, .92))
            if abs(p[0]) > .33 and r.random() < .5: continue
            s.leaf(p, r.uniform(-2.6, -.5), r.uniform(.12, .19), r.uniform(.12, .18), g(VINE, .4), r.uniform(-.2, .2), lobes=3)
        s.obj(); shoot(name)
    elif name in ('grass', 'grass_flowers'):
        for i in range(170):
            x = r.gauss(0, .085); x = max(-.2, min(.2, x)); h = r.uniform(.25, .92)*(1-abs(x)*1.1); b = r.uniform(-.24, .24)+x*.9; c = g(GR, .35); z = r.uniform(-.1, .1); w = r.uniform(.006, .012)
            if r.random() < .12: c = (.42, .36, .16)
            P = [(x+b*t*t, h*t*(1-.12*t*abs(b)*3)) for t in (0, .35, .7, 1)]
            for (a, c0) in zip(range(3), (.55, .85, 1.1)): s.line(P[a], P[a+1], w*(1-a*.3), w*(1-(a+1)*.32), tuple(q*c0 for q in c), z)
            if name == 'grass_flowers' and i % 14 == 0:
                q = P[3]; col = r.choice(((.85, .85, .8), (.85, .65, .08), (.45, .25, .6)))
                for k in range(8): s.leaf(q, k*math.pi/4, .034, .02, col, -.3, tilt=0)
                s.disc(q, .012, (.8, .5, .05), -.31)
        s.obj(); shoot(name)
    elif name == 'marigold':
        for i in range(130): s.leaf((r.uniform(-.36, .36), r.uniform(0, .5)), r.uniform(.5, 2.6), r.uniform(.1, .2), .035, g((.08, .2, .04), .4), r.uniform(-.1, .1))
        for i in range(17):
            q = (r.uniform(-.36, .36), r.uniform(.4, .84)); s.line((q[0]*.8, .2), q, .006, .005, (.1, .22, .05), .05); col = r.choice(((.95, .32, .02), (.95, .5, .03), (.8, .12, .02)))
            z0 = -.2-i*.012
            for R, z in ((.07, z0), (.05, z0-.003), (.028, z0-.006)):
                for k in range(12): s.leaf(q, k*math.pi/6+R*20, R, .034, tuple(c*r.uniform(.75, 1.1) for c in col), z-k*.0002, tilt=0)
        s.obj(); shoot(name)
    elif name == 'tomato':
        s.line((0, 0), (.02, .85), .012, .006, (.15, .25, .07))
        for i in range(120):
            y = r.uniform(.08, .92); x = r.gauss(0, .17); s.leaf((x, y), r.uniform(-1.2, 4.2), r.uniform(.09, .17), .075, g((.10, .23, .05), .4), r.uniform(-.1, .1), lobes=3)
        for i in range(15):
            q = (r.uniform(-.26, .26), r.uniform(.14, .66)); c = r.choice(((.72, .05, .02), (.8, .1, .02), (.72, .32, .04), (.25, .4, .08)))
            z = -.25-i*.004; s.disc(q, .042, tuple(k*.6 for k in c), z); s.disc((q[0]-.005, q[1]+.006), .034, c, z-.001); s.disc((q[0]-.012, q[1]+.014), .012, tuple(min(1, k*1.6+.05) for k in c), z-.002)
        s.obj(); shoot(name)
    elif name == 'corn_plant':
        s.line((0, 0), (0, .8), .014, .007, (.2, .34, .09))
        for i in range(11):
            y = .08+i*.066; sd = (-1)**i; c = g((.14, .30, .06), .25); P = [(sd*x*.42*(1-i*.03), y+.17*math.sin(x*2.6)-.14*x*x) for x in (0, .25, .5, .75, 1)]
            for a in range(4): s.line(P[a], P[a+1], (.012, .024, .022, .013)[a], (.024, .022, .013, .002)[a], tuple(q*(.8+.12*a) for q in c), r.uniform(-.1, .1))
        for k in range(9): s.line((0, .78), ((k-4)*.022, .97-abs(k-4)*.014), .004, .003, (.6, .45, .18))
        s.leaf((.02, .4), 1.25, .2, .06, (.45, .45, .12), -.2); s.obj(); shoot(name)
    elif name == 'greens':
        for i in range(90): x = r.gauss(0, .13); s.leaf((x*.6, r.uniform(0, .15)), math.pi/2-x*3.4+r.uniform(-.3, .3), r.uniform(.28, .5), r.uniform(.07, .13), g((.13, .33, .07), .35), r.uniform(-.2, .2))
        s.obj(); shoot(name, res=256)
    elif name.startswith('pine_far') or name == 'tree_far':
        # photograph of our own 3D tree, used for the distant forest
        import trees; w, h = (6.2, 12.4) if 'pine' in name else (8, 8); trees.for_impostor(name); shoot(name, w, h, 512, h/2-.1)
