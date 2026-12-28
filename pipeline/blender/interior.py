import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from parts import *
Y = .12
def jar(m, x, y, z, mat, h=.2, r=.055):
    m.lathe((x, y, z), [(0, .001), (r*.95, 0), (r, .02), (r, h*.75), (r*.72, h*.88), (r*.72, h*.9)], mat, 12, tint=T(.85, 1.1)); m.lathe((x, y, z), [(r*.78, h*.88), (r*.78, h*.98), (0, h)], 'jar_lid', 12)
reset(); m = Mesh('kitchen_furniture')
# base counter with enamel sink under north window; interior x -2.35..2.5, z -11..-5
m.box((.35, Y+.43, -10.68), (2.6, .82, .55), 'cabinet', step=.4, faces='xXZ', col=True)
for i in range(5):
    x = -.95+.26+i*.52; m.box((x, Y+.42, -10.395), (.49, .72, .025), 'cabinet', tint=1.08, step=.4); m.tube([(x+.17, Y+.62, -10.375), (x+.17, Y+.54, -10.35), (x+.17, Y+.46, -10.375)], [.007]*3, 'brass', 5)
m.box((.35, Y+.86, -10.67), (2.68, .045, .62), 'worktop', step=.3, along=True)
m.box((.25, Y+.887, -10.68), (.62, .012, .46), 'enamel_white', step=.2); m.box((.25, Y+.8945, -10.68), (.52, .004, .36), 'sink_in', step=.2, tint=.8)
m.tube([(.25, Y+.88, -10.93), (.25, Y+1.16, -10.93), (.25, Y+1.2, -10.87), (.25, Y+1.12, -10.8)], [.013]*4, 'zinc', 8)
# splash tiles
m.box((.35, Y+1.0, -10.985), (2.7, .24, .02), 'tiles', step=.4, faces='Z')
# old rounded fridge
fx, fz = 2.12, -10.62
m.box((fx, Y+.78, fz), (.6, 1.44, .58), 'enamel_white', step=.3, col=True); m.box((fx, Y+.8, fz+.31), (.57, 1.36, .05), 'enamel_white', step=.3, tint=1.03); m.box((fx, Y+.03, fz), (.54, .06, .5), 'iron')
m.tube([(fx-.22, Y+1.12, fz+.34), (fx-.22, Y+1.1, fz+.385), (fx-.22, Y+.88, fz+.385), (fx-.22, Y+.86, fz+.34)], [.012]*4, 'zinc', 7); m.box((fx+.1, Y+1.38, fz+.338), (.16, .035, .006), 'zinc')
# crocheted runner and jars on the fridge
m.box((fx, Y+1.505, fz), (.62, .008, .6), 'lace_solid', step=.3)
for i, c in enumerate(('jar_compote', 'jar_tkemali', 'jar_compote')): jar(m, fx-.18+i*.18, Y+1.51, fz-.05+.05*(i % 2), c, .26, .068)
# open wall shelf with preserves over the counter's left end and west wall
for yy in (1.55, 1.9): m.box((-2.24, Y+yy, -8.97), (.24, .03, 1.7), 'worktop', along=True)
for z in (-9.72, -8.22): m.box((-2.24, Y+1.73, z), (.22, .5, .03), 'worktop', along=True)
kinds = ('jar_tkemali', 'jar_compote', 'jar_pickle', 'jar_honey', 'jar_ajika')
for i in range(11): jar(m, -2.24+rnd.uniform(-.03, .03), Y+1.565, -9.62+i*.133, kinds[(i*7+i//3) % 5], rnd.choice((.19, .23)), .052)
for i in range(9): jar(m, -2.24+rnd.uniform(-.03, .03), Y+1.915, -9.57+i*.16, kinds[(i*3+1) % 5], rnd.choice((.19, .25)), .056)
# dining table with oilcloth, centre right
m.box((1.15, Y+.76, -7.35), (1.42, .012, .92), 'oilcloth', faces='Y', step=.4)
for z, q in ((-6.89, 1), (-7.81, -1)): m.grid((1.15-.71*q, Y+.6, z), (1.42*q, 0, 0), (0, .166, 0), 'oilcloth')
for x, q in ((1.86, -1), (.44, 1)): m.grid((x, Y+.6, -7.35-.46*q), (0, 0, .92*q), (0, .166, 0), 'oilcloth')
m.box((1.15, Y+.72, -7.35), (1.36, .06, .86), 'worktop', col=True)
for x in (.54, 1.76):
    for z in (-7.7, -7.0): m.box((x, Y+.35, z), (.065, .7, .065), 'worktop', along=True)
# khachapuri, plates, bread
def plate(x, y, z, r=.13): m.lathe((x, y, z), [(0, .004), (r*.6, .003), (r, .02), (r*.97, .025), (r*.6, .009), (0, .009)], 'enamel_white', 18)
plate(1.15, Y+.77, -7.35, .19); m.lathe((1.15, Y+.782, -7.35), [(.165, 0), (.172, .014), (.16, .028), (.11, .034), (0, .03)], 'khachapuri', 22)
for x, z in ((.75, -7.1), (1.55, -7.1), (.78, -7.62)): plate(x, Y+.77, z, .11)
# churchkhela and garlic on the wall
for i in range(6):
    z = -6.75+i*.12; x = -2.3; m.tube([(x, Y+2.0, z), (x, Y+1.9, z)], [.003]*2, 'rope', 4, cap=False)
    n = 9; pts = [(x+.005*math.sin(k), Y+1.9-k*.034, z) for k in range(n)]; m.tube(pts, [.006]+[.0155+.004*(k % 2) for k in range(n-2)]+[.006], 'churchkhela' if i % 3 else 'churchkhela_light', 8)
m.tube([(-2.33, Y+2.0, -6.8), (-2.33, Y+2.0, -6.05)], [.012]*2, 'worktop', 6)
# woven rug
m.box((.1, Y+.008, -5.95), (2.0, .014, 1.15), 'kilim', faces='XxZz'); m.poly([(-.9, Y+.016, -5.375), (1.1, Y+.016, -5.375), (1.1, Y+.016, -6.525), (-.9, Y+.016, -6.525)], 'kilim', [(0, 0), (1, 0), (1, 1), (0, 1)])
# carpet hung on the wall, as in most village living rooms
m.poly([(2.485, Y+.85, -6.55), (2.485, Y+.85, -8.15), (2.485, Y+2.05, -8.15), (2.485, Y+2.05, -6.55)][::-1], 'carpet', [(0, 1), (1, 1), (1, .25), (0, .25)][::-1])
# lamp with enamel shade over the table
m.tube([(1.15, Y+2.48, -7.35), (1.15, Y+1.98, -7.35)], [.006]*2, 'iron', 5)
m.lathe((1.15, Y+1.82, -7.35), [(.2, 0), (.17, .05), (.06, .14), (.03, .18)], 'shade_green', 20); m.lathe((1.15, Y+1.82, -7.35), [(.03, .175), (.055, .135), (.165, .045), (.195, 0)][::1], 'enamel_white', 20); m.lathe((1.15, Y+1.83, -7.35), [(0, 0), (.035, .03), (.035, .07), (.015, .11)], 'bulb', 10)
# stovepipe for the wood stove in the west corner
m.tube([(-1.8, Y+.95, -10.35), (-1.8, Y+2.1, -10.35), (-1.8, Y+2.2, -10.45), (-1.8, Y+2.2, -11.05)], [.06]*4, 'soot', 10)
m.box((-1.8, Y+.01, -10.35), (1.0, .02, 1.0), 'zinc', step=.3)
# icon corner
m.box((2.36, Y+1.95, -5.12), (.22, .02, .2), 'worktop'); m.box((2.43, Y+2.1, -5.1), (.02, .26, .2), 'icon', faces='x', step=1); m.lathe((2.34, Y+1.96, -5.14), [(.02, 0), (.025, .03), (.018, .05)], 'jar_ajika', 8)
m.build(dist=1.0); export('assets/models/house/kitchen_furniture.glb')
# laundry: the sweater bebia washed "just in case"
exec(open(os.path.join(os.path.dirname(__file__), 'rooms.py')).read())
reset(); m = Mesh('laundry')
def cloth(x, w, h, mat, z=-2.3, y=1.88, tint=1):
    N = 10
    for i in range(N):
        f = lambda t, v: (x+(t-.5)*w, y-h*(1-v), z+.05*math.sin(t*9+x)*(1.2-v))
        for j in range(3):
            q = [f(i/N, j/3), f((i+1)/N, j/3), f((i+1)/N, (j+1)/3), f(i/N, (j+1)/3)]; uv = [(i/N, 1-j/3), ((i+1)/N, 1-j/3), ((i+1)/N, 1-(j+1)/3), (i/N, 1-(j+1)/3)]
            m.poly(q, mat, uv, tint=tint); m.poly(q[::-1], mat, uv[::-1], tint=tint*.9)
cloth(-11.5, 1.3, 1.25, 'sheet'); cloth(-9.9, 1.25, 1.2, 'sheet_flower'); cloth(-7.75, .5, .6, 'towel', -2.9); cloth(-11.9, .5, .65, 'towel', -2.9, tint=.8); cloth(-10.6, 1.3, 1.1, 'sheet', -2.9)
z, y, x = -2.3, 1.9, -8.45   # sweater silhouette
S = [(-.24, -.66), (.24, -.66), (.26, -.2), (.5, -.62), (.6, -.55), (.36, -.03), (.12, 0), (-.12, 0), (-.36, -.03), (-.6, -.55), (-.5, -.62), (-.26, -.2)]
for tri in ((0, 1, 2, 11), (11, 2, 5, 8), (2, 3, 4, 5), (8, 9, 10, 11), (8, 5, 6, 7)):
    q = [(x+S[k][0], y+S[k][1], z+.03*math.sin(S[k][0]*6)) for k in tri]; uv = [(S[k][0]*2, -S[k][1]*2) for k in tri]
    m.poly(q, 'sweater', uv); m.poly(q[::-1], 'sweater', uv[::-1])
m.build(ao=False); export('assets/models/yard/laundry.glb')
