# Living room, bedroom and pantry furniture. Run from interior.py (shares its helpers).
# Living x -6.5..-2.65, z -8.33..-5 | bedroom x -6.5..-4.0, z -11..-8.47 | pantry x -3.89..-2.65, z -11..-8.47
W = 'furniture_wood'
def solid(c, s): m.cols.append((V(c), V(s), None))
def frame(c, w, h, axis, sgn, cell, fr=W):
    """framed family photo; axis = wall direction, sgn = which way it faces, cell = picture 0..3"""
    c = V(c); n = V((0, 0, sgn)) if axis == 'x' else V((sgn, 0, 0)); a = V((0, 1, 0)).cross(n)
    for u in (-1, 1): abox(m, axis, c+a*u*w/2+n*.012, (.03, h+.03, .025), fr); abox(m, axis, c+V((0, u*h/2, 0))+n*.012, (w+.03, .03, .025), fr)
    p = c+n*.008; u0, v0 = (cell % 2)*.5, (cell//2)*.5
    m.poly([p-a*w/2-V((0, h/2, 0)), p+a*w/2-V((0, h/2, 0)), p+a*w/2+V((0, h/2, 0)), p-a*w/2+V((0, h/2, 0))], 'photos', [(u0+.01, v0+.49), (u0+.49, v0+.49), (u0+.49, v0+.01), (u0+.01, v0+.01)])
def lamp(x, z, mat):
    m.tube([(x, 2.6, z), (x, 2.2, z)], [.006]*2, 'iron', 5); m.lathe((x, 2.02, z), [(.19, 0), (.16, .1), (.07, .17), (.03, .19)], mat, 16); m.lathe((x, 2.02, z), [(.025, .185), (.065, .165), (.155, .095), (.185, 0)], 'enamel_white', 16); m.lathe((x, 2.04, z), [(0, 0), (.035, .03), (.03, .08), (.015, .11)], 'bulb', 8)
def cushion(c, s, mat, rot=None): # pillow: a squashed, slightly domed box
    c = V(c); R = Euler([math.radians(q) for q in rot]).to_matrix() if rot else Matrix.Identity(3); N = 5
    f = lambda i, j, k: (lambda u, v: c+R@V((u*s[0]/2, k*s[1]/2*(max(0, (1-u**4)*(1-v**4)))**.5, v*s[2]/2)))(i/N*2-1, j/N*2-1)
    for i in range(N):
        for j in range(N):
            q = [f(i, j+1, 1), f(i+1, j+1, 1), f(i+1, j, 1), f(i, j, 1)]; uv = [(i/N*s[0], (j+1)/N*s[2]), ((i+1)/N*s[0], (j+1)/N*s[2]), ((i+1)/N*s[0], j/N*s[2]), (i/N*s[0], j/N*s[2])]; m.poly(q, mat, uv)
            m.poly([f(i, j, -1), f(i+1, j, -1), f(i+1, j+1, -1), f(i, j+1, -1)], mat, uv)
reset(); m = Mesh('living_room')
# sofa along the west wall, crocheted cover on the back
sx, sz = -6.06, -6.05
m.box((sx, Y+.2, sz), (.82, .24, 1.9), 'sofa_cloth', step=.3); m.box((sx-.31, Y+.55, sz), (.2, .62, 1.9), 'sofa_cloth', step=.3, rot=(0, 0, 8))
for q in (-1, 1): m.box((sx+.02, Y+.36, sz+q*.88), (.8, .5, .15), 'sofa_cloth', step=.25); m.tube([(sx-.36, Y+.62, sz+q*.88), (sx+.42, Y+.62, sz+q*.88)], [.085]*2, 'sofa_cloth', 10)
for q in (-.4, .4): cushion((sx+.08, Y+.37, sz+q), (.64, .2, .82), 'sofa_cloth')
cushion((sx-.1, Y+.56, sz-.55), (.4, .16, .4), 'kilim', (0, 0, -62)); cushion((sx-.1, Y+.56, sz+.5), (.4, .16, .4), 'sheet_flower', (0, 0, -62))
m.box((sx-.33, Y+.875, sz), (.27, .012, 1.0), 'lace_solid', step=.3, rot=(0, 0, 8)); m.box((sx-.19, Y+.75, sz), (.012, .24, 1.0), 'lace', step=.3, rot=(0, 0, 8))
for q in (-.85, .85): m.box((sx+.3, Y+.04, sz+q), (.06, .08, .06), W)
solid((sx, Y+.35, sz), (.84, .7, 1.95))
# carpet above it
m.poly([(-6.485, Y+1.02, sz+.98), (-6.485, Y+1.02, sz-.98), (-6.485, Y+2.2, sz-.98), (-6.485, Y+2.2, sz+.98)], 'carpet', [(0, .95), (1, .95), (1, .3), (0, .3)]) if False else m.poly([(-6.485, Y+1.0, sz+.62), (-6.485, Y+1.0, sz-.2), (-6.485, Y+2.25, sz-.2), (-6.485, Y+2.25, sz+.62)], 'carpet', [(.1, 1), (.9, 1), (.9, 0), (.1, 0)])
# upright piano on the kitchen wall: photographs, lace and a vase
px, pz = -2.95, -6.05
m.box((px, Y+.62, pz), (.34, 1.22, 1.42), W, step=.35); m.box((px-.01, Y+1.245, pz), (.42, .035, 1.5), W, step=.4); m.box((px-.26, Y+.66, pz), (.26, .09, 1.42), W, step=.4)
for q in (-1, 1): m.box((px-.26, Y+.36, pz+q*.66), (.12, .7, .07), W); m.box((px-.24, Y+.77, pz+q*.68), (.3, .16, .05), W)
m.box((px-.3, Y+.715, pz), (.15, .02, 1.28), 'enamel_white', step=.5); 
for i in range(29): m.box((px-.375, Y+.71, pz-.64+i*1.28/28), (.004, .03, .004), 'iron', faces='x')
for i in range(28):
    if i % 7 not in (2, 6): m.box((px-.26, Y+.732, pz-.64+(i+1)*1.28/28), (.085, .018, .02), 'piano_black', faces='xYzZ')
m.box((px-.185, Y+.95, pz), (.02, .2, .5), W, rot=(0, 0, 12)); m.box((px-.2, Y+.96, pz), (.006, .19, .3), 'paper', rot=(0, 0, 12), faces='x')
for q in (-.12, .12): m.box((px-.3, Y+.06, pz+q), (.12, .02, .05), 'brass')
m.box((px-.01, Y+1.267, pz), (.3, .006, 1.1), 'lace_solid', step=.3); m.grid((px-.165, Y+1.13, pz-.5), (0, 0, 1.0), (0, .137, 0), 'lace')
m.lathe((px, Y+1.27, pz+.5), [(.04, 0), (.065, .06), (.05, .15), (.03, .19), (.045, .22)], 'vase_blue', 14); solid((px-.08, Y+.65, pz), (.6, 1.3, 1.5))
m.lathe((px-.72, Y, pz), [(.16, 0), (.15, .03), (.04, .05), (.035, .4), (.17, .44), (.18, .5), (0, .51)], W, 16); solid((px-.72, Y+.25, pz), (.3, .5, .3))
for z, w, h, k in ((-5.55, .3, .38, 0), (-6.02, .24, .32, 1), (-6.45, .32, .26, 2)): frame((-2.66, Y+1.78, z), w, h, 'z', -1, k)
frame((-6.0, 1.75, -5.012), .34, .42, 'x', -1, 3)
# servant: glass-fronted cabinet with the good glasses
cx, cz = -5.82, -8.12
m.box((cx, Y+.4, cz), (1.24, .8, .38), W, step=.35); m.box((cx, Y+.82, cz), (1.3, .035, .42), W); m.box((cx, Y+1.36, cz-.17), (1.2, 1.05, .02), 'lace_solid', step=.4); m.box((cx, Y+1.9, cz), (1.28, .05, .4), W)
for q in (-.6, 0, .6): m.box((cx+q, Y+1.36, cz+.13 if q == 0 else cz), (.035, 1.05, .03 if q == 0 else .34), W)
for q in (-.31, .31):
    m.box((cx+q, Y+.4, cz+.195), (.56, .66, .015), W, tint=1.2); m.tube([(cx+q*.2, Y+.45, cz+.205), (cx+q*.2, Y+.4, cz+.225), (cx+q*.2, Y+.35, cz+.205)], [.008]*3, 'brass', 5); m.poly([(cx+q-.28, Y+.86, cz+.145), (cx+q+.28, Y+.86, cz+.145), (cx+q+.28, Y+1.86, cz+.145), (cx+q-.28, Y+1.86, cz+.145)], 'glass_clear')
for lv in (.84, 1.2, 1.54):
    if lv > 1: m.box((cx, Y+lv-.008, cz-.02), (1.18, .014, .28), W)
    for i in range(11):
        x = cx-.5+i*.1; k = (i+int(lv*10)) % 5
        if k == 4: m.lathe((x, Y+lv, cz-.03), [(.025, 0), (.055, .04), (.05, .1), (.03, .12)], 'vase_blue' if i % 2 else 'enamel_white', 10)
        else: m.lathe((x, Y+lv, cz-.05+.06*(i % 2)), [(.026, 0), (.005, .008), (.005, .07), (.03, .1), (.027, .16)], 'crystal', 8)
for i in range(3): m.lathe((cx-.42+i*.2, Y+1.925, cz), [(.03, 0), (.055, .05), (.03, .14), (.035, .16)], ('brass', 'enamel_white', 'jar_ajika')[i], 10)
solid((cx, Y+.95, cz), (1.3, 1.9, .42))
# low table, rug, ceiling lamp
m.box((-5.2, Y+.42, -7.12), (.46, .035, .76), W, step=.4); m.box((-5.2, Y+.44, -7.12), (.3, .006, .5), 'lace_solid', step=.2)
for x in (-5.38, -5.02):
    for z in (-7.44, -6.8): m.box((x, Y+.2, z), (.045, .4, .045), W)
solid((-5.2, Y+.22, -7.12), (.46, .44, .76)); m.lathe((-5.2, Y+.445, -7.0), [(.04, .0), (.1, .02), (.13, .06), (.12, .055), (.04, .015), (0, .012)], 'crystal', 14)
for i in range(6): m.lathe((-5.2+.05*math.cos(i*1.1), Y+.475, -7.0+.05*math.sin(i*1.1)), [(0, -.02), (.018, 0), (0, .02)], ('jar_honey', 'jar_ajika', 'jar_pickle')[i % 3], 6)
m.poly([(-5.75, Y+.012, -5.95), (-3.55, Y+.012, -5.95), (-3.55, Y+.012, -7.55), (-5.75, Y+.012, -7.55)], 'carpet', [(0, 0), (1, 0), (1, .72), (0, .72)]); lamp(-4.5, -6.7, 'shade_cream')
m.build(dist=1.0); export('assets/models/house/living_room.glb')

reset(); m = Mesh('bedroom')
# iron bed with ball finials, tower of pillows, wool blanket
bx, z0, z1 = -5.98, -10.93, -8.98
for z, h in ((z0, 1.08), (z1, .82)):
    for q in (-.45, .45): m.tube([(bx+q, Y, z), (bx+q, Y+h, z)], [.02]*2, 'bed_metal', 8); m.lathe((bx+q, Y+h-.01, z), [(.012, 0), (.036, .035), (.036, .05), (0, .085)], 'brass', 10)
    for y in (h-.08, .42): m.tube([(bx-.45, Y+y, z), (bx+.45, Y+y, z)], [.014]*2, 'bed_metal', 6)
    for i in range(7): m.tube([(bx-.33+i*.11, Y+.42, z), (bx-.33+i*.11, Y+h-.08, z)], [.008]*2, 'bed_metal', 5)
zc = (z0+z1)/2; m.box((bx, Y+.3, zc), (.9, .1, 1.9), 'bed_metal', step=.6); m.box((bx, Y+.44, zc), (.92, .2, 1.88), 'sheet', step=.3); cushion((bx, Y+.55, zc+.3), (1.0, .14, 1.35), 'blanket'); m.box((bx+.468, Y+.4, zc+.3), (.012, .3, 1.22), 'blanket', step=.3); m.box((bx, Y+.585, zc-.33), (.94, .05, .22), 'sheet', step=.2)
for i, (mt, w) in enumerate((('sheet', .78), ('sheet_flower', .66), ('sheet', .5))): cushion((bx, Y+.62+i*.15, z0+.3), (w, .19, .46-i*.05), mt, (0, i*7-5, 0))
solid((bx, Y+.4, zc), (.98, .8, 2.0))
m.poly([(-6.485, Y+1.0, zc+.75), (-6.485, Y+1.0, zc-.75), (-6.485, Y+2.05, zc-.75), (-6.485, Y+2.05, zc+.75)], 'kilim', [(0, 1), (1, 1), (1, 0), (0, 0)])
# wardrobe, suitcase and preserves on top because there is always space
wx, wz = -4.28, -9.97
m.box((wx, Y+.98, wz), (.5, 1.86, 1.0), W, step=.4); m.box((wx-.02, Y+1.93, wz), (.58, .05, 1.08), W); m.box((wx, Y+.03, wz), (.46, .06, .96), 'piano_black')
for q in (-1, 1): m.box((wx-.258, Y+1.0, wz+q*.245), (.02, 1.68, .46), W, step=.4, tint=1.2); m.box((wx-.27, Y+1.0, wz+q*.245), (.012, 1.46, .32), W, step=.4, tint=.9); m.tube([(wx-.27, Y+1.05, wz+q*.04), (wx-.3, Y+1.0, wz+q*.04), (wx-.27, Y+.95, wz+q*.04)], [.007]*3, 'brass', 5)
m.box((wx, Y+2.06, wz-.12), (.38, .2, .6), 'suitcase', step=.3); m.box((wx-.2, Y+2.07, wz-.12), (.02, .03, .14), 'brass'); jar(m, wx, Y+1.955, wz+.32, 'jar_compote', .24, .065); jar(m, wx+.05, Y+1.955, wz+.46, 'jar_honey', .2, .055); solid((wx-.01, Y+1, wz), (.54, 2, 1.04))
# bedside: table lamp, books, glass of water; the student's backpack on the floor; slippers
nx, nz = -5.24, -10.78
m.box((nx, Y+.5, nz), (.4, .03, .36), W); m.box((nx, Y+.4, nz), (.36, .16, .32), W); m.box((nx, Y+.2, nz), (.34, .02, .3), W); solid((nx, Y+.26, nz), (.4, .52, .36))
for x in (-.17, .17):
    for z in (-.15, .15): m.box((nx+x, Y+.24, nz+z), (.03, .48, .03), W)
m.lathe((nx-.06, Y+.515, nz-.05), [(.055, 0), (.05, .015), (.012, .03), (.012, .2)], 'brass', 12); m.lathe((nx-.06, Y+.68, nz-.05), [(.12, 0), (.07, .15)], 'shade_cream', 16); m.lathe((nx-.06, Y+.7, nz-.05), [(0, 0), (.025, .03), (0, .08)], 'bulb', 8)
for i, c in enumerate(('jar_ajika', 'vase_blue', 'paper')): m.box((nx+.09, Y+.53+i*.03, nz+.07), (.15, .028, .2), c, rot=(0, 12-i*15, 0))
B = V((-5.2, Y, -8.72)); cushion(B+V((0, .22, 0)), (.32, .28, .44), 'backpack', (90, 0, 0)); cushion(B+V((0, .15, -.14)), (.24, .14, .2), 'backpack', (90, 0, 0)); solid(B+V((0, .2, 0)), (.32, .4, .26))
for q in (0, .13): cushion((-5.35+q, Y+.03, -9.75-q*.3), (.1, .07, .25), 'blanket')
m.box((-4.95, Y+.008, -9.7), (.7, .012, 1.1), 'kilim', faces='xXzZ'); m.poly([(-5.3, Y+.015, -9.15), (-4.6, Y+.015, -9.15), (-4.6, Y+.015, -10.25), (-5.3, Y+.015, -10.25)], 'kilim', [(0, 0), (0, .63), (1, .63), (1, 0)])
for q in (-1, 1): drape(m, V((-4.65+q*.33, 1.7, -10.97)), V((1, 0, 0)), .28, .72, 'lace')
m.tube([(-5.15, 2.08, -10.97), (-4.15, 2.08, -10.97)], [.01]*2, 'brass', 6); frame((-5.75, Y+1.62, -8.478), .3, .38, 'x', -1, 1); lamp(-5.0, -9.6, 'shade_cream')
m.build(dist=1.0); export('assets/models/house/bedroom.glb')

reset(); m = Mesh('pantry')
SX = -3.75   # shelves on the west side, 0.28 deep
for lv in (.1, .55, .98, 1.4, 1.8): m.box((SX, Y+lv, -9.95), (.28, .028, 2.05), 'fence_wood', along=True, step=.6)
for z in (-10.95, -9.95, -8.94):
    for x in (SX-.12, SX+.12): m.box((x, Y+.95, z), (.035, 1.9, .035), 'fence_wood', along=True)
for lv, r_, h_ in ((.98, .055, (.19, .24)), (1.4, .052, (.18, .22)), (1.8, .05, (.17, .21))):
    for i in range(15):
        for d in (-.06, .06):
            skip, tall = rnd.random() < .12, None
            if skip: continue
            tall = rnd.choice(h_)
            if lv == .98 and 8 < i < 13 and d > 0: continue   # room for the two tkemali jars of the story
            jar(m, SX+d, Y+lv+.015, -10.88+i*.131, kinds[(i*3+int(lv*7)+(d > 0)) % 5], tall, r_)
for i in range(6): m.lathe((SX, Y+.565, -10.8+i*.2), [(0, 0), (.075, .005), (.085, .1), (.08, .24), (.05, .28), (.05, .3), (0, .31)], ('clay', 'enamel_white', 'clay')[i % 3], 12, tint=T())
for i in range(5): m.box((SX, Y+.66, -9.5+i*.115), (.2, .18, .1), ('paper', 'jar_ajika', 'vase_blue', 'paper', 'jar_pickle')[i])
solid((SX, Y+1, -9.95), (.28, 2, 2.05))
# grandfather's wine: glass demijohns in the far corner, sacks of flour and potatoes
def sack(x, z, h, R, mat, op=True):
    m.lathe((x, Y, z), [(R*.85, 0), (R*1.08, h*.2), (R*1.05, h*.6), (R*.82, h*.9), (R*.95, h)], mat, 13, tint=T(.9, 1.05)); m.lathe((x, Y, z), [(R*.9, h), (R*.7, h*.88), (0, h*.9)], mat, 13, tint=.8)
sack(-3.35, -10.72, .6, .2, 'burlap'); sack(-3.32, -10.27, .48, .18, 'flour_sack')
for i in range(9): a_ = i*2.4; m.lathe((-3.35+.09*math.cos(a_)*(i > 0), Y+.555+.02*(i % 2), -10.72+.09*math.sin(a_)*(i > 0)), [(0, -.04), (.045, 0), (0, .04)], 'potato', 7, tint=T())
for x, z in ((-2.9, -10.72), (-2.9, -10.3)):
    m.lathe((x, Y, z), [(.15, 0), (.19, .06), (.2, .26)], 'burlap', 14); m.lathe((x, Y, z), [(.195, .26), (.18, .36), (.09, .47), (.04, .5), (.04, .6), (.05, .62)], 'wine_glass', 14); m.lathe((x, Y+.6, z), [(.03, 0), (.028, .06), (0, .065)], 'log_end', 8)
solid((-3.12, Y+.3, -10.55), (.84, .6, .86))
# garlic, onions and peppers hanging on the kitchen-side wall, bulb without a shade
for k, z in enumerate((-9.95, -9.7, -9.4, -9.15)):
    x = -2.72; m.tube([(x, Y+2.15, z), (x, Y+1.35, z)], [.006]*2, 'rope', 4, cap=False)
    for i in range(13): a_ = i*2.4; m.lathe((x+.02+.015*math.cos(a_), Y+2.02-i*.053, z+.026*math.sin(a_)), [(0, -.034), (.03, -.02), (.036, .004), (.008, .04)], ('garlic', 'onion', 'pepper', 'garlic')[k], 7, tint=T())
m.tube([(-3.3, 2.6, -9.6), (-3.3, 2.32, -9.6)], [.005]*2, 'iron', 4); m.lathe((-3.3, 2.22, -9.6), [(0, 0), (.035, .03), (.03, .08), (.015, .11)], 'bulb', 8)
# curtain pulled aside in the doorway
m.tube([(-3.75, 2.14, -8.52), (-2.9, 2.14, -8.52)], [.01]*2, 'brass', 6); drape(m, V((-3.63, 1.14, -8.52)), V((1, 0, 0)), .2, 1.96, 'sheet_flower', .035, 4)
m.build(dist=.9); export('assets/models/house/pantry.glb')
