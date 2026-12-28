import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from parts import *
# ---------- fences + gate frame ----------
reset(); m = Mesh('fences')
F = 12.0
def stonebase(x0, x1):
    m.box(((x0+x1)/2, .2, F), (x1-x0, .6, .34), 'stone', step=.6); m.cols.append((V(((x0+x1)/2, .2, F)), V((x1-x0, .6, .34)), None))
stonebase(-14, 3.05); stonebase(8.3, 14)
pickets(m, (-14, F), (3.05, F), 1.15, .48); pickets(m, (8.3, F), (14, F), 1.15, .48)
pickets(m, (14, F), (14, -16), 1.4); pickets(m, (14, -16), (-14, -16), 1.4); pickets(m, (-14, -16), (-14, F), 1.4)
for x in (3.2, 4.72, 8.2):
    m.box((x, 1.1, F), (.3, 2.3, .3), 'stone_dressed', step=.4, col=True); m.box((x, 2.29, F), (.4, .09, .4), 'concrete')
# little tin roof over the pedestrian gate
for q in (-1, 1): m.beam((3.2, 2.35, F+q*.42), (4.72, 2.35, F+q*.42), .06, .08, 'beam')
for x in (3.2, 3.96, 4.72): m.beam((x, 2.36, F-.5), (x, 2.36, F+.5), .06, .07, 'beam'); m.beam((x, 2.36, F), (x, 2.72, F), .06, .06, 'beam')
slope(m, [(2.85, 2.38, F+.62), (5.07, 2.38, F+.62), (5.07, 2.78, F), (2.85, 2.78, F)], 'roof_tin', 'planks_ceiling', sub=3)
slope(m, [(5.07, 2.38, F-.62), (2.85, 2.38, F-.62), (2.85, 2.78, F), (5.07, 2.78, F)], 'roof_tin', 'planks_ceiling', sub=3)
def sheet_gate(m, x, w, h, y=.08, z=0, mat='gate_green'):
    for q in (-1, 1): m.box((x+w/2, y+h/2, z+q*.012), (w, h, .004), mat, step=.5, faces='Z' if q > 0 else 'z')
    for yy in (y, y+h*.55, y+h): m.beam((x, yy, z), (x+w, yy, z), .05, .05, mat, tint=.85)
    for xx in (x+.025, x+w-.025): m.beam((xx, y, z), (xx, y+h, z), .05, .05, mat, tint=.85)
    for q in (-1, 1):   # sunburst of rods in the upper panel and a diamond below
        for i in range(7):
            a = math.pi*(i+.5)/7; r = min(w/2/max(abs(math.cos(a)), .01), h*.43/math.sin(a))*.94
            m.beam((x+w/2, y+h*.56, z+q*.025), (x+w/2+math.cos(a)*r, y+h*.56+math.sin(a)*r, z+q*.025), .012, .018, 'paint_white')
        P = [(x+w/2+dx*w*.3, y+h*.27+dy*h*.17, z+q*.025) for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))]
        for i in range(4): m.beam(P[i], P[(i+1) % 4], .012, .018, 'paint_white')
    n = int(w/.16)
    for i in range(n+1):    # spear tops
        X = x+w*i/n; m.tube([(X, y+h, z), (X, y+h+.13, z), (X, y+h+.2, z)], [.009, .009, .001], mat, 5, cap=False)
sheet_gate(m, 4.9, 1.54, 1.85, z=F); sheet_gate(m, 6.5, 1.54, 1.85, z=F); m.cols.append((V((6.45, 1.1, F)), V((3.3, 2.4, .12)), None))
# village bench by the gate - the birzha
for x in (.4, 2.0): m.box((x, .22, F+.75), (.14, .44, .34), 'beam')
for q in (-.1, .1): m.box((1.2, .46, F+.75+q), (2.1, .05, .18), 'fence_wood', along=True, tint=T())
m.cols.append((V((1.2, .25, F+.75)), V((2.1, .5, .4)), None))
m.build(); export('assets/models/yard/fences.glb')
reset(); m = Mesh('gate_leaf'); sheet_gate(m, 0, 1.16, 1.85)
for s in (-1, 1): m.tube([(1.06, .95, s*.03), (1.06, .95, s*.08), (.94, .95, s*.085)], [.012]*3, 'iron', 6)
m.build(ground=False); export('assets/models/yard/gate_leaf.glb')

# ---------- outdoor kitchen: hearth, tone, counter ----------
reset(); m = Mesh('outdoor_kitchen')
X0, X1, Z0, Z1 = 8.4, 13.2, -12.2, -8.2
m.box((10.8, .04, -10.2), (5.0, .12, 4.2), 'concrete', step=.5, faces='xXYzZ', col=True)
for x in (8.6, 10.8, 13.0):
    for z, h in ((Z0+.2, 2.25), (Z1-.2, 2.65)): m.box((x, h/2+.08, z), (.15, h, .15), 'beam', along=True, col=True)
for z, y in ((Z0+.2, 2.36), (Z1-.2, 2.76)): m.beam((X0, y, z), (X1, y, z), .12, .14, 'beam')
for i in range(6): m.beam((X0+.1+i*.92, 2.42, Z0-.2), (X0+.1+i*.92, 2.86, Z1+.3), .08, .09, 'beam')
slope(m, [(8.1, 2.92, -7.7), (13.5, 2.92, -7.7), (13.5, 2.42, -12.55), (8.1, 2.42, -12.55)], 'roof_corrugated', 'roof_corrugated', sub=7)
for i in range(26): m.box((8.65+i*.174, 1.2, Z0+.12), (.165, 2.25, .03), 'fence_wood', tint=T(.7, 1.05), step=1.2)
for i in range(18): m.box((X1-.12, 1.2, Z0+.3+i*.174), (.03, 2.25, .165), 'fence_wood', tint=T(.7, 1.05), step=1.2)
m.cols += [(V((10.8, 1.3, Z0+.12)), V((4.8, 2.6, .1)), None), (V((X1-.12, 1.3, -10.6)), V((.1, 2.6, 3.4)), None)]
# hearth
m.box((9.7, .45, -11.55), (1.7, .75, .85), 'brick', step=.3, col=True); m.box((9.7, .85, -11.55), (1.8, .06, .95), 'concrete', step=.3)
m.box((9.7, .5, -11.115), (.7, .5, .02), 'soot'); m.box((9.7, 1.25, -11.9), (1.7, .75, .16), 'brick', step=.3)
for x in (9.3, 10.1): m.box((x, .95, -11.55), (.1, .14, .6), 'brick')
m.box((10.75, 1.7, -11.85), (.32, 3.2, .32), 'brick', step=.5)
# tone: clay bread oven
m.lathe((12.2, .1, -11.1), [(.62, 0), (.68, .25), (.66, .6), (.55, .82), (.42, .9), (.36, .9), (.34, .82), (.44, .5), (.45, .1), (0, .1)], 'clay', 22)
m.cols.append((V((12.2, .5, -11.1)), V((1.2, .9, 1.2)), None))
m.box((12.2, .3, -10.25), (.5, .1, .3), 'brick')
# work counter + shelf
for x in (11.4, 12.9): m.box((x, .5, -9.0), (.08, .8, .5), 'beam')
m.box((12.15, .92, -9.0), (1.8, .05, .62), 'fence_wood', along=True, col=True); m.box((12.15, .35, -9.0), (1.6, .03, .5), 'fence_wood', along=True)
m.box((11.9, 1.75, Z0+.27), (2.0, .04, .26), 'fence_wood', along=True)
for x in (11.1, 12.7): m.beam((x, 1.5, Z0+.15), (x, 1.73, Z0+.36), .03, .03, 'iron')
m.build(); export('assets/models/yard/outdoor_kitchen.glb')

# ---------- pergola ----------
reset(); m = Mesh('pergola')
for x in (5.2, 7.6, 10.0):
    for z in (-4.6, -1.9, .8):
        if (x, z) == (7.6, -1.9): continue   # the table stands here
        m.tube([(x, 0, z), (x, 2.45, z)], [.035, .035], 'paint_blue', 8); m.box((x, .05, z), (.26, .16, .26), 'concrete'); m.cols.append((V((x, 1.2, z)), V((.1, 2.4, .1)), None))
    m.tube([(x, 2.45, -5.0), (x, 2.45, 1.2)], [.028]*2, 'paint_blue', 6)
for i in range(8): m.tube([(4.8, 2.49, -4.8+i*.8), (10.4, 2.49, -4.8+i*.8)], [.015]*2, 'iron', 5)
# grapevine trunks climbing the posts
for x, z, k in ((5.2, .8, 1), (10.0, .8, 2), (7.6, -4.6, 3), (10.0, -4.6, 4)):
    r = random.Random(k); pts = [V((x+.22, 0, z+.1))]
    for i in range(1, 9): pts.append(V((x+.09*math.cos(i*1.3+k), i*.31, z+.09*math.sin(i*1.3+k))))
    for i in range(1, 6): pts.append(V((x+(7.6-x)*.12*i+r.uniform(-.1, .1), 2.53, z+(-1.9-z)*.17*i)))
    m.tube(pts, [.05-.0026*i for i in range(len(pts))], 'bark', 7)
# long table with oilcloth
m.box((7.6, .74, -1.9), (3.3, .05, .95), 'fence_wood', along=True, col=True)
for x in (6.2, 9.0):
    for z in (-2.25, -1.55): m.box((x, .36, z), (.09, .72, .09), 'beam', along=True)
m.box((7.6, .772, -1.9), (3.42, .012, 1.05), 'oilcloth', faces='Y', step=.6)
for z, q in ((-1.375, 1), (-2.425, -1)): m.grid((7.6-1.71*q, .60, z), (3.42*q, 0, 0), (0, .178, 0), 'oilcloth')
for x, q in ((9.31, -1), (5.89, 1)): m.grid((x, .60, -1.9-.525*q*-1*1), (0, 0, -1.05*-q if q > 0 else -1.05), (0, .178, 0), 'oilcloth') if False else m.grid((x, .60, -1.375 if q < 0 else -2.425), (0, 0, -1.05 if q < 0 else 1.05), (0, .178, 0), 'oilcloth')
for z in (-1.0, -2.8):
    m.box((7.6, .45, z), (3.1, .05, .3), 'fence_wood', along=True, tint=.95, col=True)
    for x in (6.4, 8.8): m.box((x, .22, z), (.07, .44, .24), 'beam')
m.tube([(7.6, 2.45, -1.9), (7.6, 2.02, -1.9)], [.006]*2, 'iron', 4); m.lathe((7.6, 1.9, -1.9), [(0, 0), (.035, .02), (.04, .06), (.02, .11), (.02, .14)], 'bulb', 10)
m.build(); export('assets/models/yard/pergola.glb')

# ---------- everyday yard objects ----------
reset(); m = Mesh('yard_objects')
def shed(x, z, w, d, h, door=True, roof='roof_corrugated', wood='fence_wood'):
    n = int(w/.17)
    for i in range(n):
        X = x-w/2+(i+.5)*w/n
        m.box((X, h/2, z-d/2), (w/n-.006, h-.1, .03), wood, tint=T(.65, 1.05), step=1); 
        if not (door and abs(X-x) < .38): m.box((X, h/2+.07, z+d/2), (w/n-.006, h+.08, .03), wood, tint=T(.65, 1.05), step=1)
    n = int(d/.17)
    for i in range(n):
        for q in (-1, 1): m.box((x+q*w/2, h/2, z-d/2+(i+.5)*d/n), (.03, h, d/n-.006), wood, tint=T(.65, 1.05), step=1)
    if door:
        for i in range(4): m.box((x-.28+i*.185, .95, z+d/2-.03), (.18, 1.8, .03), 'door_green', tint=T(.85, 1.05), step=1)
        m.box((x+.25, 1, z+d/2+.02), (.03, .14, .03), 'iron')
    slope(m, [(x-w/2-.2, h+.25, z+d/2+.3), (x+w/2+.2, h+.25, z+d/2+.3), (x+w/2+.2, h-.05, z-d/2-.2), (x-w/2-.2, h-.05, z-d/2-.2)], roof, roof, sub=4)
    m.cols.append((V((x, h/2, z)), V((w, h, d)), None))
shed(-12.4, -14.3, 1.3, 1.4, 2.0)            # outside toilet
shed(-11.6, -9.2, 2.4, 1.8, 1.25, door=False)  # hen house
m.box((-11.6, .35, -8.28), (.4, .5, .02), 'soot'); m.beam((-11.6, .12, -8.25), (-11.6, 0, -7.4), .3, .03, 'fence_wood')
# woodpile against the back of the stairs
r = random.Random(3)
for row in range(9):
    for i in range(8):
        z = -11.3+i*.155+(row % 2)*.07; y = .09+row*.135; R = r.uniform(.055, .078); x = 3.55+r.uniform(-.04, .04)
        m.tube([(x-.24, y, z), (x+.24, y, z)], [R, R], 'bark', 6, cap=False, tint=T(.7, 1))
        for q in (-1, 1): m.lathe((0, 0, 0), [], 'x') if False else m.poly([V((x+q*.24, y+R*math.sin(-q*k*math.pi/3), z+R*math.cos(-q*k*math.pi/3))) for k in range(6)], 'log_end', [(.5+.5*math.cos(k*math.pi/3), .5+.5*math.sin(k*math.pi/3)) for k in range(6)], tint=T(.75, 1.05))
m.cols.append((V((3.55, .6, -10.75)), V((.6, 1.3, 1.3)), None))
# yard tap with stone basin
m.box((-1.2, .22, -.6), (.85, .5, .65), 'stone_dressed', step=.25, faces='xXzZ', col=True); m.box((-1.2, .47, -.6), (.85, .02, .65), 'concrete', step=.2); m.box((-1.2, .483, -.6), (.62, .005, .42), 'water')
m.tube([(-1.2, 0, -1.0), (-1.2, .98, -1.0), (-1.2, 1.06, -.95), (-1.2, 1.06, -.78), (-1.2, .98, -.74)], [.022]*5, 'zinc', 8); m.box((-1.2, 1.12, -.9), (.13, .015, .03), 'iron')
# clothesline
for x in (-12.6, -7.2): m.tube([(x, 0, -2.6), (x, 2.05, -2.6)], [.04, .035], 'fence_wood', 7); m.beam((x, 1.95, -2.95), (x, 1.95, -2.25), .05, .05, 'fence_wood'); m.cols.append((V((x, 1, -2.6)), V((.12, 2, .12)), None))
for z in (-2.9, -2.3): m.tube([(-12.6+5.4*i/10, 1.98-.13*math.sin(math.pi*i/10), z) for i in range(11)], [.005]*11, 'rope', 4, cap=False)
# vegetable beds, tomato stakes, bean poles
for i in range(5):
    x = -12.2+i*1.75
    for j in range(10):
        z = 1.2+j*.9; H = lambda q: .19+.035*math.sin(q*2.1+i); h, h2 = H(j), H(j+1)
        for p, q in ((-.5, 0), (0, .5)):
            for u0, u1 in ((0, .35), (.35, .75), (.75, 1)):
                X = lambda u: x+p+(q-p)*u; Yh = lambda u, hh: hh*math.sin(math.pi/2*(u if p < 0 else 1-u))-.01
                nn = lambda u: V(((-1 if p < 0 else 1)*(1-(u if p < 0 else 1-u))*.8, 1, 0)).normalized()
                m.poly([(X(u0), Yh(u0, h2), z+.9), (X(u1), Yh(u1, h2), z+.9), (X(u1), Yh(u1, h), z), (X(u0), Yh(u0, h), z)], 'soil', normals=[nn(u0), nn(u1), nn(u1), nn(u0)])
for j in range(11):
    for x in (-12.2, -10.45):
        m.tube([(x+r.uniform(-.04, .04), 0, 1.6+j*.8), (x+r.uniform(-.06, .06), 1.35, 1.6+j*.8)], [.014, .011], 'fence_wood', 5, tint=T(.7, 1.1))
# stepping path stones
for i in range(11):
    t = i/10; x = 3.9+(-.0-3.4)*max(0, t-.35)/.65+r.uniform(-.1, .1); z = 11.1-t*14.0
    k = 7; R = r.uniform(.3, .42); a0 = r.random()*6
    m.poly([V((x+R*math.cos(-a0-2*math.pi*j/k)*r.uniform(.85, 1.1), .045, z+R*math.sin(-a0-2*math.pi*j/k)*r.uniform(.8, 1))) for j in range(k)], 'stone_flat', tint=T(.85, 1.1))
m.build(); export('assets/models/yard/yard_objects.glb')

# ---------- power pole ----------
reset(); m = Mesh('power_pole')
m.tube([(0, 0, 0), (0, 7.2, 0)], [.12, .085], 'beam', 9); m.box((0, 6.8, 0), (.1, .1, 1.5), 'beam'); m.cols.append((V((0, 2, 0)), V((.26, 4, .26)), None))
for z in (-.65, 0, .65): m.lathe((0, 6.86 if z else 7.2, z), [(.02, 0), (.045, .03), (.03, .07), (.045, .1), (0, .14)], 'enamel_white', 8)
m.build(ao=False); export('assets/models/yard/power_pole.glb')

# ---------- neighbours (background only) ----------
for name, W, D, wall_, roof_, bal in (('neighbour_a', 9, 7, 'plaster_ochre', 'roof_corrugated', 1), ('neighbour_b', 8, 8, 'plaster_white', 'roof_tin', 0)):
    reset(); m = Mesh(name)
    m.box((0, 1.35, 0), (W, 2.7, D), 'stone', faces='xXzZ', step=.9, col=True); m.box((0, 4.05, 0), (W-.1, 2.7, D-.1), wall_, faces='xXzZ', step=.9)
    for i in range(3): window(m, 'x', (-W/2+W*(i+.5)/3, 4.2, D/2-.05), 1.1, 1.3, 1, glass='glass_curtain', depth=-.01)
    for i in range(2): window(m, 'x', (-W/2+W*(i+.5)/2.6, 1.5, D/2), .9, 1, 1, depth=-.01); window(m, 'z', (W/2-.05, 4.2, -D/2+D*(i+.5)/2), 1.1, 1.3, 1, glass='glass_curtain', depth=-.01); window(m, 'z', (-W/2+.05, 4.2, -D/2+D*(i+.5)/2), 1.1, 1.3, -1, glass='glass_curtain', depth=-.01)
    zf = D/2+(1.7 if bal else 0)
    if bal:
        m.box((0, 2.75, D/2+.85), (W, .14, 1.7), 'deck', step=1.5)
        for i in range(4):
            x = -W/2+.1+(W-.2)*i/3; m.box((x, 1.35, zf-.1), (.15, 2.7, .15), 'beam', along=True); m.box((x, 4.1, zf-.1), (.12, 2.7, .12), 'paint_blue', along=True)
        m.beam((-W/2, 3.75, zf-.1), (W/2, 3.75, zf-.1), .09, .07, 'paint_blue')
        for i in range(34): m.box((-W/2+.15+(W-.3)*i/33, 3.3, zf-.1), (.07, .85, .02), 'paint_blue', step=2, faces='zZ')
    a, b, c, d = (-W/2-.5, 5.4, zf+.45), (W/2+.5, 5.4, zf+.45), (W/2+.5, 5.4, -D/2-.5), (-W/2-.5, 5.4, -D/2-.5); zc = (zf-D/2)/2
    r0, r1 = (-W/2+3, 7.5, zc), (W/2-3, 7.5, zc)
    for q in ([a, b, r1, r0], [c, d, r0, r1], [b, c, r1], [d, a, r0]): slope(m, q, roof_, 'planks_ceiling', sub=3)
    m.box((1, 7.2, -1.2), (.5, 1.4, .5), 'brick')
    m.build(rays=16); export(f'assets/models/yard/{name}.glb')
