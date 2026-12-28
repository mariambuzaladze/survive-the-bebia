import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from parts import *
reset(); m = Mesh('house')
X0, X1, Z0, Z1 = -7, 3, -11.5, -4.5; ST, PL, IN = 'stone', 'plaster', 'plaster_in'
s = .25
# ground floor, rubble stone; kitchen on the right, cellar (marani) on the left
m.wall((X0, Z1-s), (X1, Z1-s), 0, 2.7, .5, ST, IN, [(1.5, 1.1, .12, 2.15), (6.6, 1.0, .12, 2.2), (8.35, 1.0, 1.0, 2.1)])
m.wall((X1-s, Z1-.5), (X1-s, Z0+.5), 0, 2.7, .5, ST, IN)
m.wall((X1, Z0+s), (X0, Z0+s), 0, 2.7, .5, ST, IN, [(2.2, 1.1, 1.05, 2.1), (7.3, .7, 1.5, 2.0)])
m.wall((X0+s, Z0+.5), (X0+s, Z1-.5), 0, 2.7, .5, ST, IN, [(3.5, .6, 1.5, 2.0)])
# kitchen -> living room passage, then bedroom and pantry behind a thin partition
m.wall((-2.5, Z1-.5), (-2.5, Z0+.5), 0, 2.7, .3, IN, IN, [(2.12, .9, 0, 2.12)])
PZ = -8.4
m.wall((-6.5, PZ), (-2.65, PZ), 0, 2.7, .14, IN, IN, [(1.5, .8, 0, 2.1), (2.78, .8, 0, 2.1)])
m.wall((-3.95, PZ-.07), (-3.95, -11), 0, 2.7, .12, IN, IN)
for x0, x1 in ((-5.0, -4.2), (-3.72, -2.92)):
    for zz in (PZ+.075, PZ-.075):
        for x in (x0-.04, x1+.04): m.box((x, 1.1, zz), (.09, 2.0, .03), 'trim_white', along=True)
        m.box(((x0+x1)/2, 2.13, zz), (x1-x0+.17, .09, .03), 'trim_white', along=True)
for xx in (-2.335, -2.665):
    for z in (-7.08, -8.06): m.box((xx, 1.1, z), (.03, 2.02, .09), 'trim_white', along=True)
    m.box((xx, 2.15, -7.57), (.03, .09, 1.07), 'trim_white', along=True)
m.box((-4.58, 2.68, -8), (3.9, .03, 6.1), 'planks_ceiling', faces='y', step=.5, along=True)
for z in (-5.6, -6.6, -7.6, -9.3, -10.3): m.box((-4.58, 2.6, z), (3.86, .15, .13), 'beam', along=True)
m.box((-4.95, .06, Z1-.25), (1.1, .12, .5), 'concrete', step=.3); m.box((-4.95, .045, Z1+.35), (1.5, .13, .7), 'concrete', step=.4, col=True)
for x in (X0, X1):      # dressed corner stones
    for z in (Z0, Z1):
        for i in range(7): m.box((x, .2+i*.39, z), (.62 if i % 2 else .44, .37, .44 if i % 2 else .62), 'stone_dressed', tint=T(.85, 1.05))
m.box((X0+5, .06, Z0+3.5), (9.4, .12, 6.4), 'floor_wood', faces='Y', step=.5, along=True); m.cols.append((V((-2, .02, -8)), V((10, .2, 7)), None))
m.box((.1, .06, Z1-.25), (1, .12, .5), 'concrete', step=.3)
m.box((.1, .045, Z1+.45), (1.7, .13, .9), 'concrete', step=.4, col=True)
# kitchen ceiling and beams
m.box((.1, 2.68, -8), (5.2, .03, 6.2), 'planks_ceiling', faces='y', step=.5, along=True)
for i in range(6): m.box((.1, 2.6, -10.6+i*1.05), (5.1, .15, .13), 'beam', along=True)
# upper floor, plaster
m.box((-2, 2.8, -8), (10.1, .2, 7.1), 'concrete', step=1, col=True)
t = .16
m.wall((X0, Z1-t), (X1, Z1-t), 2.9, 5.55, .32, PL, IN, [(.8, 1.2, 3.8, 5.1), (2.9, 1.2, 3.8, 5.1), (5.0, 1.0, 2.9, 5.05), (7.2, 1.2, 3.8, 5.1)])
m.wall((X1-t, Z1-.32), (X1-t, Z0+.32), 2.9, 5.55, .32, PL, IN, [(1.2, 1.1, 3.8, 5.1), (4.0, 1.1, 3.8, 5.1)])
m.wall((X1, Z0+t), (X0, Z0+t), 2.9, 5.55, .32, PL, IN, [(1.6, 1.1, 3.8, 5.1), (7.2, 1.1, 3.8, 5.1)])
m.wall((X0+t, Z0+.32), (X0+t, Z1-.32), 2.9, 5.55, .32, PL, IN, [(1.2, 1.1, 3.8, 5.1), (4.0, 1.1, 3.8, 5.1)])
for x in (-6.2+.6, -3.5, .8): window(m, 'x', (x, 4.45, Z1), 1.2, 1.3, 1, glass='glass_curtain')
for z in (-4.82-1.75, -4.82-4.55):
    window(m, 'z', (X1, 4.45, z), 1.1, 1.3, 1, glass='glass_curtain')
for z in (Z0+.32+1.75, Z0+.32+4.55): window(m, 'z', (X0, 4.45, z), 1.1, 1.3, -1, glass='glass_curtain')
for x in (X1-2.15, X1-7.75): window(m, 'x', (x, 4.45, Z0), 1.1, 1.3, -1, glass='glass_curtain')
window(m, 'x', (1.85, 1.55, Z1), 1.0, 1.1, 1, glass='glass_clear', depth=.3)
window(m, 'x', (X1-2.75, 1.575, Z0), 1.1, 1.05, -1, glass='glass_clear', depth=.3)
window(m, 'x', (X1-7.65, 1.75, Z0), .7, .5, -1, sill=False, glass='glass_clear'); window(m, 'z', (X0, 1.75, Z0+.5+3.8), .6, .5, -1, sill=False, glass='glass_clear')
# lace curtains seen from inside the kitchen
for cx, z in ((1.85, Z1-.42), (X1-2.75, Z0+.42)):
    for q in (-1, 1): drape(m, V((cx+q*.42, 1.62, z+(.0))), V((1, 0, 0)), .38, 1.1, 'lace')
    m.tube([(cx-.7, 2.2, z-.02 if z > -8 else z+.02), (cx+.7, 2.2, z-.02 if z > -8 else z+.02)], [.012, .012], 'brass', 6)
# fixed doors: marani + upstairs, and kitchen door frame
def fixed(x, y, z, w, h, mat):
    d = Mesh('d'); plank_door(d, w, h, mat)
    for vs, uv, mm, nn, tt in d.f: m.f.append(([v+V((x, y, z)) for v in vs], uv, mm, nn, tt))
fixed(-2.0, 2.92, Z1-.14, 1.0, 2.12, 'paint_blue'); m.cols.append((V((-1.5, 4, Z1-.14)), V((1, 2.2, .1)), None))
for x, y, w, h, z in ((-4.95, 0, 1.1, 2.15, Z1+.02), (.1, .12, 1.0, 2.08, Z1+.02), (-1.5, 2.9, 1.0, 2.15, Z1+.02)):
    for q in (-1, 1): m.box((x+q*(w/2+.05), y+h/2, z), (.12, h+.1, .08), 'paint_blue', along=True)
    m.box((x, y+h+.05, z), (w+.3, .13, .1), 'paint_blue', along=True)
# balcony
BZ, BX = -2.55, 4.25
m.box(((X0+BX)/2, 2.86, (Z1+BZ)/2), (BX-X0, .07, BZ-Z1), 'deck', step=.6, along=True); m.cols.append((V(((X0+BX)/2, 2.8, (Z1+BZ)/2)), V((BX-X0, .2, BZ-Z1)), None))
for i in range(15): m.box((X0+.15+i*.78, 2.73, (Z1+BZ)/2), (.1, .18, BZ-Z1-.02), 'beam', along=True, step=1.2)
m.beam((X0, 2.72, BZ), (BX, 2.72, BZ), .14, .22, 'beam')
px = [X0+.08, -4.2, -1.45, 1.35, BX-.08]
for x in px:
    m.box((x, .25, BZ-.02), (.36, .5, .36), 'stone_dressed', step=.4, col=True)
    m.box((x, 1.56, BZ-.02), (.16, 2.12, .16), 'beam', along=True, col=True); m.box((x, 4.2, BZ-.02), (.14, 2.62, .14), 'paint_blue', along=True)
    m.box((x, 3.95, BZ-.02), (.19, .06, .19), 'paint_blue'); m.box((x, 5.2, BZ-.02), (.19, .06, .19), 'paint_blue')
    for q in (-1, 1):
        if X0+.2 < x+q*.5 < BX: m.beam((x, 2.1, BZ-.02), (x+q*.5, 2.62, BZ-.02), .08, .09, 'beam')
m.box((BX-.08, 4.2, Z1-.05), (.14, 2.62, .14), 'paint_blue', along=True); m.box((BX-.08, 1.4, Z1-.05), (.16, 2.7, .16), 'beam', along=True, col=True)
for a, b in zip(px, px[1:]):
    railing(m, (a+.07, 2.9, BZ-.02), (b-.07, 2.9, BZ-.02)); fringe(m, (a+.07, 0, BZ-.02), (b-.07, 0, BZ-.02), 5.5)
railing(m, (X0+.08, 2.9, Z1+.02), (X0+.08, 2.9, BZ-.1)); railing(m, (BX-.08, 2.9, Z1+.02), (BX-.08, 2.9, BZ-.1))
fringe(m, (BX-.08, 0, Z1), (BX-.08, 0, BZ-.1), 5.5); fringe(m, (X0+.08, 0, Z1), (X0+.08, 0, BZ-.1), 5.5)
m.beam((X0, 5.5, BZ-.02), (BX, 5.5, BZ-.02), .16, .14, 'beam')
# outside stairs along the east wall
sx, zb, zt, n = 3.62, -8.7, -4.5, 15
for i in range(n):
    z = zb+(i+.5)*(zt-zb)/n; y = 2.9*(i+1)/n
    m.box((sx, y-.025, z), (1.05, .05, .34), 'deck', along=True, tint=T(.8, 1.05), step=1.2)
for q in (-.5, .5): m.beam((sx+q, -.05, zb-.05), (sx+q, 2.72, zt), .06, .26, 'beam')
L = math.hypot(2.9, zt-zb); m.cols.append((V((sx, 1.45-.1, (zb+zt)/2-.05)), V((1.1, .2, L+.1)), (-math.degrees(math.atan2(2.9, zt-zb)), 0, 0)))
for i in range(0, n+1, 3):
    z = zb+i*(zt-zb)/n; y = 2.9*i/n; m.box((sx+.5, y+.5, z), (.06, 1.0, .06), 'paint_blue', along=True)
m.beam((sx+.5, .98, zb), (sx+.5, 3.88, zt), .08, .06, 'paint_blue'); m.beam((sx+.5, .5, zb), (sx+.5, 3.4, zt), .05, .05, 'paint_blue')
m.cols.append((V((sx+.52, 2, (zb+zt)/2)), V((.06, 4.0, zt-zb)), None))
# tin hip roof
e = 5.52; a, b, c, d = (-7.65, e, -1.95), (4.75, e, -1.95), (4.75, e, -12.15), (-7.65, e, -12.15); r0, r1 = (-3.1, 7.75, -7.05), (.2, 7.75, -7.05)
for q in ([a, b, r1, r0], [c, d, r0, r1]): slope(m, q, 'roof_tin', 'planks_ceiling', sub=9)
for q in ([b, c, r1], [d, a, r0]): slope(m, q, 'roof_tin', 'planks_ceiling', sub=7)
for p, q in ((a, r0), (d, r0), (b, r1), (c, r1), (r0, r1)): m.beam(V(p)+V((0, .02, 0)), V(q)+V((0, .02, 0)), .2, .05, 'roof_tin', tint=.85)
for p, q in ((a, b), (b, c), (c, d), (d, a)): m.tube([V(p)-V((0, .05, 0)), V(q)-V((0, .05, 0))], [.055, .055], 'zinc', 6)
m.tube([(4.7, 5.45, -12.05), (3.15, 5.1, -11.65), (3.15, .25, -11.65), (3.4, .1, -11.7)], [.045]*4, 'zinc', 8)
m.tube([(-7.6, 5.45, -2.0), (-7.12, 5.2, -2.45), (-7.12, .25, -2.45), (-7.3, .1, -2.3)], [.045]*4, 'zinc', 8)
m.box((1.4, 7.1, -9.3), (.55, 1.7, .55), 'brick', step=.5); m.box((1.4, 8.0, -9.3), (.7, .1, .7), 'concrete')
# lived-in details: satellite dish, meter box, cable, carpet airing on the rail, corn and peppers drying
D = V((-6.4, 6.1, -2.2)); m.tube([(-6.4, 5.5, -2.2), D], [.02, .02], 'iron', 6)
for i in range(20):
    f = lambda k, r: D+V((-.25, .15, .3))+V((math.cos(k)*r, math.sin(k)*r*.93, math.cos(k)*r*.55-.18*(1-(r/.42)**2)+math.sin(k)*r*.25))
    k0, k1 = i*math.pi/10, (i+1)*math.pi/10
    for r0_, r1_ in ((0, .22), (.22, .42)):
        q = [f(k0, r0_), f(k0, r1_), f(k1, r1_), f(k1, r0_)]
        if r0_ == 0: q.pop()
        m.poly(q, 'enamel_white'); m.poly(q[::-1], 'enamel_white', tint=.8)
m.box((2.55, 1.7, Z1+.09), (.34, .46, .16), 'zinc'); m.tube([(2.55, 1.93, Z1+.05), (2.55, 2.7, Z1+.05)], [.012]*2, 'iron', 5)
cz = BZ+.05
for s_, z in ((1, cz+.02), (-1, cz-.16)):
    q = [(-3.6, 3.02, z), (-2.1, 3.0, z), (-2.1, 3.91, z), (-3.6, 3.91, z)]; uv = [(0, 1), (1, 1), (1, .5), (0, .5)]
    m.poly(q if s_ > 0 else q[::-1], 'carpet', uv if s_ > 0 else uv[::-1])
m.poly([(-3.6, 3.91, cz+.02), (-2.1, 3.91, cz+.02), (-2.1, 3.91, cz-.16), (-3.6, 3.91, cz-.16)], 'carpet', [(0, .5), (1, .5), (1, .45), (0, .45)])
def string(x, y, z, mat, n, sz):
    m.tube([(x, y, z), (x, y-n*sz*.62, z)], [.004]*2, 'rope', 4, cap=False)
    for i in range(n):
        a_ = i*2.4; p = V((x+math.cos(a_)*.03, y-.08-i*sz*.6, z+math.sin(a_)*.03)); m.tube([p, p+V((math.cos(a_)*.035, -sz*.55, math.sin(a_)*.035)), p+V((math.cos(a_)*.045, -sz, math.sin(a_)*.045))], [sz*.16, sz*.17, .003], mat, 6, tint=T(.75, 1.1))
for i in range(4): string(-6.3+i*.28, 5.35, Z1+.25, 'corn', 9, .15)
for i in range(3): string(2.0+i*.22, 5.35, Z1+.25, 'pepper', 13, .09)
m.build(); export('assets/models/house/house.glb')
# movable leaves, origin on the hinge
reset(); m = Mesh('door_kitchen'); plank_door(m, .98, 2.05, 'paint_blue'); m.build(ground=False); export('assets/models/house/door_kitchen.glb')
reset(); m = Mesh('door_green'); plank_door(m, 1.08, 2.0, 'door_green'); m.build(ground=False); export('assets/models/house/door_green.glb')
reset(); m = Mesh('door_inner'); plank_door(m, .78, 1.96, 'trim_white', t=.035); m.build(ground=False); export('assets/models/house/door_inner.glb')
