"""Neighbouring houses and the lived-in details around them. Everything sits on terrain.height()."""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
from parts import *
import parts, terrain
from terrain import height, road_z
r = random.Random(77)
def roof(m, kind, W, zf, zb, y, h, mat, e=.5):
    a, b, c, d = (-W/2-e, y, zf+e), (W/2+e, y, zf+e), (W/2+e, y, zb-e), (-W/2-e, y, zb-e); zc = (zf+zb)/2; k = min((zf-zb)/2, W/2-.6)*.85 if kind == 'hip' else 0
    r0, r1 = (-W/2-e+k+(e if k else 0), y+h, zc), (W/2+e-k-(e if k else 0), y+h, zc)
    slope(m, [a, b, r1, r0], mat, 'planks_ceiling', sub=3); slope(m, [c, d, r0, r1], mat, 'planks_ceiling', sub=3)
    if k: slope(m, [b, c, r1], mat, 'planks_ceiling', sub=3); slope(m, [d, a, r0], mat, 'planks_ceiling', sub=3)
    return zc
def shell(m, W, D, y0, y1, mat): m.box((0, (y0+y1)/2, 0), (W, y1-y0, D), mat, faces='xXzZ', step=.9)
def win(m, W, D, y, n, sides=True, trim='paint_blue', cas='paint_white', back=True, w=1.0, h=1.25, skip=()):
    for i in range(n):
        if i not in skip: window(m, 'x', (-W/2+W*(i+.5)/n, y, D/2), w, h, 1, trim, 'glass_curtain', cas, depth=-.01)
        if back and i % 2 == 0: window(m, 'x', (-W/2+W*(i+.5)/n, y, -D/2), w, h, -1, trim, 'glass_curtain', cas, depth=-.01)
    if sides:
        for q in (-1, 1): window(m, 'z', (q*W/2, y, 0), w, h, q, trim, 'glass_curtain', cas, depth=-.01)
def fdoor(m, x, y, z, mat, w=.95, h=2.05):
    for i in range(6): m.box((x-w/2+(i+.5)*w/6, y+h/2, z+.02), (w/6-.008, h, .04), mat, tint=T(.85, 1.05), step=1.2, along=True)
    for q in (-1, 1): m.box((x+q*(w/2+.05), y+h/2, z+.03), (.1, h+.08, .07), 'paint_white', along=True)
    m.box((x, y+h+.05, z+.03), (w+.24, .1, .08), 'paint_white', along=True); m.box((x+w*.36, y+1, z+.05), (.03, .14, .03), 'iron')
def finish(m, W, D, H, name):
    m.cols.append((V((0, H/2, 0)), V((W, H, D)), None)); m.build(rays=16); export(f'assets/models/village/{name}.glb')
def posts(m, W, z, y0, y1, n, mat, rail=True):
    for i in range(n): m.box((-W/2+.08+(W-.16)*i/(n-1), (y0+y1)/2, z), (.12, y1-y0, .12), mat, step=2, along=True)
    if rail:
        m.beam((-W/2, y0+.92, z), (W/2, y0+.92, z), .08, .06, mat); m.beam((-W/2, y0+.12, z), (W/2, y0+.12, z), .06, .05, mat); k = int(W/.24)
        for i in range(k): m.box((-W/2+W*(i+.5)/k, y0+.52, z), (.065, .78, .02), mat, faces='zZ', step=2)

# single-storey green house with a deep front porch
reset(); m = Mesh('house_porch'); W, D = 9.5, 5.6
shell(m, W, D, -1.2, .5, 'stone'); shell(m, W-.06, D-.06, .5, 3.3, 'plaster_green'); win(m, W-.06, D-.06, 2.05, 3, skip=(1,)); fdoor(m, 0, .5, D/2, 'paint_brown')
m.box((0, .2, D/2+1), (W, .6, 2), 'concrete', step=1); m.box((0, -.6, D/2+1), (W-.1, 1.2, 1.9), 'stone', faces='xXZ')
for i in range(3): m.box((0, .33-i*.17, D/2+2.15+i*.28), (1.5, .17, .3), 'concrete')
posts(m, W, D/2+1.9, .5, 3.25, 5, 'paint_white', False)
for sg in (-1, 1): m.beam((sg*.85, 1.35, D/2+1.9), (sg*W/2, 1.35, D/2+1.9), .08, .06, 'paint_white'); [m.box((sg*(.95+i*.24), .95, D/2+1.9), (.07, .8, .02), 'paint_white', faces='zZ', step=2) for i in range(16)]
roof(m, 'gable', W, D/2+2, -D/2, 3.3, 1.9, 'roof_corrugated'); zc = 1
for sg in (-1, 1): m.poly([(sg*(W/2-.03), 3.3, D/2+2), (sg*(W/2-.03), 3.3, -D/2), (sg*(W/2-.03), 5.0, zc)][::sg], 'fence_wood')
m.box((-2, 4.9, -.4), (.5, 1.4, .5), 'brick'); finish(m, W, D, 3.3, 'house_porch')

# two storeys with a glazed gallery (shushabandi)
reset(); m = Mesh('house_gallery'); W, D = 8.6, 7
shell(m, W, D, -1.2, 2.8, 'plaster_white'); shell(m, W-.06, D-.06, 2.8, 5.5, 'plaster_pink'); win(m, W, D, 1.55, 3, w=.85, h=1.0, skip=(0,), trim='paint_brown'); fdoor(m, -W/3, 0, D/2, 'paint_brown'); win(m, W-.06, D-.06, 4.2, 3, skip=(0, 1, 2), trim='paint_brown')
gz = D/2+1.5; m.box((0, 2.75, D/2+.75), (W, .16, 1.5), 'deck', step=1.5)
for i in range(4): m.box((-W/2+.12+(W-.24)*i/3, .8, gz-.1), (.17, 3.9, .17), 'beam', step=2, along=True)
for z0, ax, c, ln in ((gz, 'x', (0, 0), W), (0, 'z', (-W/2, D/2+.75), 1.5), (0, 'z', (W/2, D/2+.75), 1.5)):
    n = round(ln/.72)
    for i in range(n+1):
        u = -ln/2+ln*i/n; p = (u, gz) if ax == 'x' else (c[0], c[1]+u); m.box((p[0], 4.15, p[1]), (.07, 2.7, .07), 'paint_blue', step=2, along=True)
    pc = (0, gz) if ax == 'x' else c
    abox(m, ax, (pc[0], 3.3, pc[1]), (ln, .95, .04), 'paint_blue', step=1); [abox(m, ax, (pc[0], y, pc[1]), (ln, .05, .06), 'paint_blue', step=2) for y in (3.8, 4.7, 5.4)]; abox(m, ax, (pc[0], 4.6, pc[1]), (ln-.02, 1.6, .012), 'glass_dark', step=1.5)
roof(m, 'hip', W, gz, -D/2, 5.5, 2.0, 'roof_green'); m.box((1.5, 7.3, .2), (.5, 1.3, .5), 'brick'); finish(m, W, D+0, 5.5, 'house_gallery')

# old plank house, a little crooked
reset(); m = Mesh('house_wooden'); W, D = 6.6, 5
shell(m, W+.1, D+.1, -1.2, .7, 'stone')
for q in (-1, 1):
    for i in range(int(W/.2)): m.box((-W/2+(i+.5)*.2, 2.0, q*D/2), (.192, 2.6, .04), 'fence_wood', faces='zZ', tint=T(.62, .95), step=1.3)
    for i in range(int(D/.2)): m.box((q*W/2, 2.0, -D/2+(i+.5)*.2), (.04, 2.6, .192), 'fence_wood', faces='xX', tint=T(.62, .95), step=1.3)
win(m, W, D, 2.0, 3, w=.8, h=1.0, skip=(1,)); fdoor(m, 0, .7, D/2+.02, 'paint_blue', h=1.95); [m.box((0, .5-i*.2, D/2+.3+i*.28), (1.3, .2, .32), 'stone_dressed') for i in range(3)]
roof(m, 'gable', W, D/2, -D/2, 3.3, 2.1, 'roof_tin', .45); [m.poly([(sg*(W/2), 3.3, D/2), (sg*(W/2), 3.3, -D/2), (sg*(W/2), 5.35, 0)][::sg], 'fence_wood', tint=.8) for sg in (-1, 1)]
m.box((-1.4, 4.9, -.7), (.45, 1.5, .45), 'brick'); finish(m, W, D, 3.3, 'house_wooden')

# the cousin's house: concrete block, "finished next summer" since 2009
reset(); m = Mesh('house_unfinished'); W, D = 9, 7.5
shell(m, W, D, -1.2, 2.8, 'plaster_blue'); shell(m, W-.05, D-.05, 3.0, 5.7, 'block'); m.box((0, 2.9, 0), (W+.3, .2, D+.3), 'concrete', step=1.2); win(m, W, D, 1.55, 3, w=1.1, h=1.2, skip=(1,), trim='paint_white'); fdoor(m, 0, 0, D/2, 'gate_blue')
for i in range(3):
    for z, f in ((D/2, 1), (-D/2, -1)): m.box((-W/2+W*(i+.5)/3, 4.3, z), (1.2, 1.35, .03), 'soot' if (i, f) != (1, 1) else 'fence_wood', faces='zZ')
for q in (-1, 1): m.box((q*(W/2-.02), 4.3, 0), (.03, 1.35, 1.2), 'soot', faces='xX')
m.box((0, 5.78, 0), (W+.2, .16, D+.2), 'concrete', step=1.2)
for x in (-W/2+.2, 0, W/2-.2):
    for z in (-D/2+.2, D/2-.2): m.box((x, 6.05, z), (.3, .4, .3), 'concrete'); [m.tube([(x+a, 6.2, z+b), (x+a+r.uniform(-.05, .05), 6.85, z+b)], [.012]*2, 'roof_tin', 4) for a, b in ((-.09, -.09), (.09, .09), (.09, -.09))]
finish(m, W, D, 5.8, 'house_unfinished')

# hillside chapel with a drum and conical dome
reset(); m = Mesh('chapel'); shell(m, 5, 7.4, -2, 4.2, 'stone_dressed'); C8 = lambda R, y: [V((R*math.cos(math.pi/8+k*math.pi/4), y, R*math.sin(math.pi/8+k*math.pi/4))) for k in range(8)]
for sg in (-1, 1): m.poly([(sg*2.9, 4.1, 4), (sg*2.9, 4.1, -4), (0, 6.0, -4), (0, 6.0, 4)][::-sg], 'zinc'); m.poly([(-2.5, 4.2, sg*3.7), (2.5, 4.2, sg*3.7), (0, 5.9, sg*3.7)][::sg], 'stone_dressed')
lo, hi, ev = C8(1.45, 4.6), C8(1.45, 7.6), C8(1.75, 7.5)
for k in range(8): q = (k+1) % 8; m.poly([lo[q], lo[k], hi[k], hi[q]], 'stone_dressed'); m.poly([ev[q], ev[k], V((0, 10.4, 0))], 'zinc'); mid = (lo[k]+lo[q])/2*1.005; a = (lo[q]-lo[k]).normalized()*.16; m.poly([V((mid.x, 5.7, mid.z))+a, V((mid.x, 5.7, mid.z))-a, V((mid.x, 7.1, mid.z))-a, V((mid.x, 7.1, mid.z))+a], 'soot')
m.box((0, 10.9, 0), (.07, 1.1, .07), 'brass'); m.box((0, 11.05, 0), (.5, .07, .07), 'brass'); m.box((0, 1.2, 3.71), (1.1, 2.4, .05), 'paint_brown'); m.build(rays=12); export('assets/models/village/chapel.glb')

# ---------------- placements ----------------
H = [('house_gallery', -1.5, 32.5, 178), ('house_wooden', 38.5, 30.5, 186), ('house_unfinished', -40, 30.5, 174), ('house_porch', -30.5, 1.5, 6), ('house_gallery', 33.5, 3.0, -8), ('house_wooden', -50, 5.5, 12), ('house_porch', 53, 29.5, 184), ('house_unfinished', 54, 4, -6),
     ('house_wooden', -62, -34, 30), ('house_porch', 58, -36, -35), ('chapel', -48, -72, 25)]
out = [[n, x, round(height(x, z)-.05, 2), z, a] for n, x, z, a in H]
json.dump(out, open(os.path.join(ROOT, 'pipeline/village.json'), 'w')); print(out)

# ---------------- yards and road life, world coordinates, split west/middle/east for culling ----------------
sheds = 0
def at(m, x, z, yaw, fn):
    """run fn(sub-mesh) around the origin, then place it on the ground at x,z"""
    d = Mesh('d'); fn(d); R = Matrix.Rotation(math.radians(yaw), 3, 'Y'); o = V((x, height(x, z), z))
    for vs, uv, mm, nn, tt in d.f: m.f.append(([R@v+o for v in vs], uv, mm, [R@V(n) for n in nn] if nn else None, tt))
    for c, s, rot in d.cols: m.cols.append((R@V(c)+o, s, (0, yaw+(rot[1] if rot else 0), 0)))
def fence_run(m, a, b, style, h=1.2):
    A, B = V((a[0], 0, a[1])), V((b[0], 0, b[1])); L = (B-A).length; n = max(1, round(L/2.4)); d = (B-A)/L; yaw = math.degrees(math.atan2(-d.z, d.x))
    for i in range(n):
        p, q = A.lerp(B, i/n), A.lerp(B, (i+1)/n); yp, yq = height(p.x, p.z), height(q.x, q.z); y = min(yp, yq); l = L/n; c = (p+q)/2
        if style == 'picket' or style == 'picket_blue':
            mt = 'fence_wood' if style == 'picket' else 'paint_blue'
            for k in range(10):
                u = (k+.5)/10; w = p.lerp(q, u); hh = h+r.uniform(-.08, .07); m.box((w.x, yp+(yq-yp)*u+hh/2, w.z), (.12, hh, .022), mt, rot=(0, yaw, r.gauss(0, 1.5)), faces='xXzZ', step=3, tint=T(.65, 1.05))
            for v in (.3, h-.3): m.beam((p.x, yp+v, p.z), (q.x, yq+v, q.z), .04, .07, mt, tint=.75)
        elif style == 'sheet': m.box((c.x, y+h*.55, c.z), (l-.02, h*1.1, .03), 'gate_blue', rot=(0, yaw, 0), faces='zZxX', step=1.3, tint=T(.88, 1.05))
        elif style == 'stone': m.box((c.x, y+h*.3, c.z), (l+.03, h*.9, .36), 'stone', rot=(0, yaw, 0), step=.8, tint=T(.88, 1.02))
        elif style == 'block': m.box((c.x, y+h*.4, c.z), (l+.02, h*1.1, .2), 'block', rot=(0, yaw, 0), step=.8, tint=T(.85, 1.02))
        elif style == 'mesh':
            for k in range(9): u = k/9; w = p.lerp(q, u); m.beam((w.x, yp+.05, w.z), (w.x+d.x*.3, yq+h, w.z+d.z*.3), .008, .008, 'zinc'); m.beam((w.x+d.x*.3, yp+.05, w.z+d.z*.3), (w.x, yq+h, w.z), .008, .008, 'zinc')
            for v in (.05, h): m.beam((p.x, yp+v, p.z), (q.x, yq+v, q.z), .02, .02, 'zinc')
        if style != 'stone': m.box((p.x, yp+h*.5, p.z), (.1, h+.2, .1), 'beam' if 'picket' in style else ('concrete' if style == 'block' else 'zinc'), step=3)
    m.cols.append(((A+B)/2+V((0, height(*((A+B)/2).xz)+1, 0)), V((L, 2.6, .2)), (0, yaw, 0)))
def gate(m, x, z, mat, w=1.2, yaw=0):
    def g_(d):
        for q in (-1, 1): d.box((q*(w/2+.12), .95, 0), (.2, 2.0, .2), 'stone_dressed', step=1)
        d.box((0, .95, 0), (w, 1.7, .04), mat, step=.8); d.cols.append((V((0, 1, 0)), V((w+.4, 2, .2)), None))
        for i in range(5): d.beam((0, 1.0, .03), (w*.46*math.cos(math.pi*(i+.5)/5), 1.0+.72*math.sin(math.pi*(i+.5)/5), .03), .012, .014, 'paint_white')
    at(m, x, z, yaw, g_)
def hay(d):
    d.lathe((0, -.2, 0), [(1.5, 0), (1.75, .6), (1.5, 1.5), (.8, 2.4), (.12, 3.0), (0, 3.05)], 'hay', 14); d.tube([(0, 2.6, 0), (0, 3.6, 0)], [.04, .03], 'fence_wood', 5); d.cols.append((V((0, 1.2, 0)), V((2.6, 2.6, 2.6)), None))
def privy(d):
    for i in range(6):
        for s in (-1, 1): d.box((-.5+i*.2, 1, s*.55), (.19, 2, .03), 'fence_wood', faces='zZ', tint=T(.6, 1), step=2); d.box((s*.6, 1, -.5+i*.2), (.03, 2, .19), 'fence_wood', faces='xX', tint=T(.6, 1), step=2)
    slope(d, [(-.8, 2.2, .8), (.8, 2.2, .8), (.8, 1.95, -.75), (-.8, 1.95, -.75)], 'roof_corrugated', 'roof_corrugated', sub=1); d.cols.append((V((0, 1, 0)), V((1.2, 2, 1.1)), None))
def barn(d):
    for s in (-1, 1):
        for i in range(17): d.box((-1.7+i*.21, 1.1, s*1.4), (.2, 2.2, .03), 'fence_wood', faces='zZ', tint=T(.6, 1), step=2)
        for i in range(13): d.box((s*1.8, 1.1, -1.3+i*.21), (.03, 2.2, .2), 'fence_wood', faces='xX', tint=T(.6, 1), step=2)
    slope(d, [(-2.1, 2.55, 1.8), (2.1, 2.55, 1.8), (2.1, 2.1, -1.7), (-2.1, 2.1, -1.7)], 'roof_tin', 'planks_ceiling', sub=2); d.box((.4, .95, 1.43), (1.2, 1.9, .03), 'paint_brown'); d.cols.append((V((0, 1.1, 0)), V((3.6, 2.2, 2.8)), None))
def hives(d):
    for i in range(5): y = .3; d.box((i*.85, y+.27, 0), (.48, .5, .48), ('hive_blue', 'hive_yellow', 'paint_white')[i % 3]); d.box((i*.85, y+.55, 0), (.58, .06, .58), 'zinc'); d.box((i*.85, .15, 0), (.4, .3, .4), 'fence_wood'); d.box((i*.85, y+.08, .243), (.2, .03, .01), 'soot')
    d.cols.append((V((1.7, .5, 0)), V((4, 1, .6)), None))
def line(d, L=4.5):
    for s in (-1, 1): d.tube([(s*L/2, 0, 0), (s*L/2, 2, 0)], [.04, .035], 'fence_wood', 6)
    d.tube([(-L/2+L*i/8, 1.95-.14*math.sin(math.pi*i/8), 0) for i in range(9)], [.006]*9, 'rope', 4, cap=False); x = -L/2+.35
    while x < L/2-.8:
        w = r.uniform(.45, .95); h = r.uniform(.5, 1.1); drape(d, V((x+w/2, 1.8-h/2, 0)), V((1, 0, 0)), w, h, r.choice(('sheet', 'sheet_flower', 'towel', 'blanket', 'sweater')), .03, 2); x += w+.12
def bench(d):
    for q in (-.65, .65): d.box((q, .21, 0), (.12, .42, .32), 'beam')
    d.box((0, .45, 0), (1.8, .05, .36), 'fence_wood', along=True); d.cols.append((V((0, .24, 0)), V((1.8, .48, .4)), None))
def logs(d, n=9, rows=6):
    for j in range(rows):
        for i in range(n):
            x = i*.17+(j % 2)*.08; R = r.uniform(.06, .08); d.tube([(x, .08+j*.145, -.22), (x, .08+j*.145, .22)], [R, R], 'bark', 5, cap=False, tint=T(.7, 1)); [d.poly([V((x+q*R*math.cos(k*1.2566), .08+j*.145+R*math.sin(k*1.2566), q*.22)) for k in range(5)], 'log_end', [(.5+.4*math.cos(k*1.2566), .5+.4*math.sin(k*1.2566)) for k in range(5)], tint=T(.75, 1.05)) for q in (-1, 1)]
    d.cols.append((V((n*.085, .45, 0)), V((n*.17, .95, .5)), None))
def spring(d):   # roadside drinking spring
    d.box((0, .8, 0), (2.2, 1.7, .5), 'stone', step=.5); d.box((0, 1.72, 0), (2.5, .14, .7), 'stone_dressed', step=.6); d.box((0, .2, .7), (1.7, .5, .9), 'stone_dressed', step=.5); d.box((0, .46, .72), (1.4, .012, .62), 'water', faces='Y')
    d.tube([(0, .95, .2), (0, .95, .45), (0, .9, .5)], [.03]*3, 'zinc', 8); d.tube([(0, .9, .5), (0, .47, .56)], [.012, .02], 'crystal', 6, cap=False); d.box((0, 1.3, .26), (.5, .3, .02), 'stone_flat'); d.cols += [(V((0, .9, 0)), V((2.2, 1.8, .5)), None), (V((0, .25, .7)), V((1.7, .5, .9)), None)]
def car(d):      # boxy old sedan, no brand
    P = 'car_paint'; W2 = .78
    prof = [(-2.0, .42), (-2.03, .62), (-1.98, .82), (-1.05, .9), (-.62, 1.36), (.72, 1.38), (1.2, .94), (1.95, .88), (2.02, .62), (2.0, .42)]
    for (x0, y0), (x1, y1) in zip(prof, prof[1:]):
        i0 = .1 if y0 > 1.2 else 0; i1 = .1 if y1 > 1.2 else 0; gl = (i0 != i1); q = [(x0, y0, W2-i0), (x1, y1, W2-i1), (x1, y1, -W2+i1), (x0, y0, -W2+i0)]; d.poly(q, 'glass_dark' if gl else P)
    d.poly([(-2, .42, -W2), (2, .42, -W2), (2, .42, W2), (-2, .42, W2)], 'soot')
    for s in (-1, 1):
        low = [(-2.0, .42), (2.0, .42), (2.02, .62), (1.95, .88), (1.2, .94), (-1.05, .9), (-1.98, .82), (-2.03, .62)]; d.poly([(x, y, s*W2) for x, y in low][::s], P)
        top = [(-1.05, .9, 0), (1.2, .94, 0), (.72, 1.38, .1), (-.62, 1.36, .1)]; d.poly([(x, y, s*(W2-i)) for x, y, i in top][::s], P); gls = [(-.9, .95, .012), (-.02, .95, .012), (-.02, 1.31, .088), (-.58, 1.31, .088)]; d.poly([(x, y, s*(W2-i+.012)) for x, y, i in gls][::s], 'glass_dark')
        gls = [(.06, .95, .012), (1.02, .96, .012), (.69, 1.32, .088), (.06, 1.32, .088)]; d.poly([(x, y, s*(W2-i+.012)) for x, y, i in gls][::s], 'glass_dark')
        for x in (-1.28, 1.25): 
            d.tube([(x, .31, s*.6), (x, .31, s*.8)], [.31, .31], 'rubber', 16); d.tube([(x, .31, s*.795), (x, .31, s*.812)], [.17, .15], 'zinc', 12)
        for e, c in ((-2.03, 'enamel_white'), (2.02, 'pepper')): d.box((e, .68, s*.58), (.05, .14, .22), c)
        d.box((.25, .84, s*(W2+.008)), (.14, .025, .02), 'zinc')
    for e in (-2.08, 2.07): d.box((e, .5, 0), (.08, .1, 1.6), 'zinc')
    d.box((-2.02, .68, 0), (.03, .16, .85), 'iron'); d.cols.append((V((0, .6, 0)), V((4.1, 1.3, 1.6)), None))
def flowers_tyre(d): [d.tube([(i*.75, .02, 0), (i*.75, .24, 0)], [.34, .34], 'rubber', 12) for i in range(3)]
def gas(m, x0, x1, z, gates):   # yellow village gas pipe, hopping over every gate
    y = lambda x: height(x, z); pts = []; x = x0
    while x <= x1:
        up = any(abs(x-g_) < 1.6 for g_ in gates); h = 2.9 if up else 1.45
        if pts and abs(pts[-1][1]-y(pts[-1][0])-h) > .3: pts.append((x, y(x)+(1.45 if h > 2 else 2.9), z))
        pts.append((x, y(x)+h, z)); x += 1.6
    m.tube(pts, [.035]*len(pts), 'gas_pipe', 6, vs=1)
    for i, p in enumerate(pts):
        if i % 3 == 0: m.tube([(p[0], y(p[0])-.1, z), p], [.025]*2, 'gas_pipe', 5)
S = 21.9    # fence line on the south side of the road
reset(); m = Mesh('village_west')
fence_run(m, (-47, S+.6), (-41.2, S+.3), 'block'); fence_run(m, (-39.6, S+.3), (-33.5, S), 'block'); gate(m, -40.4, S+.3, 'gate_blue'); fence_run(m, (-33.5, S), (-33.5, 34), 'mesh'); fence_run(m, (-26, S), (-19.4, S), 'picket_blue'); fence_run(m, (-17.8, S), (-11.5, S), 'picket_blue'); gate(m, -18.6, S, 'paint_blue'); fence_run(m, (-11.5, S), (-11.5, 34), 'picket')
fence_run(m, (-37, 12.4), (-30.8, 12.4), 'stone'); fence_run(m, (-29.2, 12.4), (-17, 12.4), 'stone'); gate(m, -30, 12.4, 'gate_green'); fence_run(m, (-17, 12.4), (-17, -6), 'mesh'); fence_run(m, (-55, 13), (-44, 13), 'picket')
at(m, -22.5, 3.5, 20, hay); at(m, -20.3, -3.5, 90, barn); at(m, -24, 8.7, 8, line); at(m, -35.4, 9.6, 0, logs); at(m, -27.2, 13.1, 0, bench); at(m, -13.6, 27.5, 90, privy); at(m, -24.5, 24.6, 0, lambda d: logs(d, 11, 7)); at(m, -30, 27.5, 15, hives); at(m, -23.5, 31, 80, line); at(m, -45, 26.5, 0, lambda d: [d.box((i*.45, .12+.24*j, 0), (.4, .2, .2), 'block', tint=T()) for i in range(5) for j in range(4-i//2)]); at(m, -36.2, 25.4, 10, lambda d: d.lathe((0, 0, 0), [(1.6, 0), (.9, .5), (.2, .85), (0, .9)], 'stone_flat', 12)); at(m, -33, 20.0, 3, car); at(m, -15.2, 23.2, 0, flowers_tyre)
gas(m, -48, -10, S-.45, (-40.4, -18.6)); m.build(rays=14); export('assets/models/village/village_west.glb')
reset(); m = Mesh('village_middle')
fence_run(m, (-7.5, S), (-2.6, S), 'stone'); fence_run(m, (-1, S), (5.4, S), 'stone'); gate(m, -1.8, S, 'paint_brown'); fence_run(m, (-7.5, S), (-7.5, 38), 'mesh'); fence_run(m, (5.4, S), (5.4, 38), 'picket')
at(m, 3.3, 31.0, 75, line); at(m, -5.9, 27, 0, hives) if False else at(m, -6.2, 30, 90, privy); at(m, 2.0, S-.65, 0, bench); at(m, 2.7, 25.6, 0, logs); at(m, 8.3, 22.4, 180, spring); at(m, -5.6, 23.2, 0, flowers_tyre)
gas(m, -10, 6, S-.45, (-1.8,)); m.build(rays=14); export('assets/models/village/village_middle.glb')
reset(); m = Mesh('village_east')
fence_run(m, (12, S), (17.2, S), 'picket'); fence_run(m, (18.8, S), (24.5, S), 'picket'); gate(m, 18, S, 'gate_green'); fence_run(m, (12, S), (12, 36), 'picket'); fence_run(m, (31.5, S+.2), (37, S+.4), 'picket'); fence_run(m, (38.6, S+.4), (46, S+.8), 'picket'); gate(m, 37.8, S+.4, 'paint_blue'); fence_run(m, (31.5, S), (31.5, 36), 'mesh')
fence_run(m, (17.5, 12.4), (31.6, 12.4), 'sheet', 1.4); fence_run(m, (33.2, 12.4), (46, 12.6), 'sheet', 1.4); gate(m, 32.4, 12.4, 'gate_blue'); fence_run(m, (17.5, 12.4), (17.5, -8), 'picket')
at(m, 22.5, 5.5, -12, line); at(m, 21.8, -4.5, -90, barn); at(m, 25.2, 9.3, 0, hives); at(m, 27, -7.5, 0, hay); at(m, 14.3, 26, 0, hay); at(m, 22.7, 25.5, -90, privy); at(m, 20.7, 20.9, 0, bench); at(m, 28.3, 11.2, 0, lambda d: logs(d, 12, 6)); at(m, 26.6, 13.9, 178, car); at(m, 34.5, 25.5, 40, line); at(m, 43, 26, 0, hay); at(m, 34.3, 13.4, 0, bench)
gas(m, 11, 46, S-.45, (18, 37.8)); m.build(rays=14); export('assets/models/village/village_east.glb')
