import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
def card(m, base, d, L, W, mat, up=None, centre=None, tint=1.0, roll=0, bend=0.0):
    """leaf card from base along d; normals point out of the crown for soft lighting"""
    base, d = V(base), V(d).normalized(); s = d.cross(up or V((0, 1, 0)))
    if s.length < .05: s = d.cross(V((1, 0, 0)))
    s.normalize(); s = Matrix.Rotation(roll, 3, d)@s; n = s.cross(d)
    mid = base+d*L*.5+n*bend*L; tip = base+d*L
    rows = [base, mid, tip] if bend else [base, tip]; k = len(rows)-1
    for i in range(k):
        q = [rows[i]-s*W/2, rows[i]+s*W/2, rows[i+1]+s*W/2, rows[i+1]-s*W/2]; uv = [(0, 1-i/k), (1, 1-i/k), (1, 1-(i+1)/k), (0, 1-(i+1)/k)]
        nn = [((p-centre).normalized()+V((0, .35, 0))).normalized() if centre else V((0, 1, 0)) for p in q]
        m.poly(q, mat, uv, nn, tint)
def pine(m, H, seed, levels=15, mat='leaf_pine'):
    r = random.Random(seed); lean = r.uniform(-.25, .25); at = lambda y: V((lean*(y/H)**2, y, .1*math.sin(y*.5)))
    m.tube([at(H*i/6) for i in range(7)], [.19*(1-i/6.6)*H/11 for i in range(7)], 'bark_pine', 7, cap=False)
    y0 = H*.2
    for i in range(levels):
        t = i/(levels-1); y = y0+(H*.95-y0)*t; R = (1-t)**.8*H*.235*r.uniform(.8, 1.12)+.35; n = max(3, round(7-3.5*t)); a0 = r.random()*6
        for k in range(n):
            a = a0+2*math.pi*k/n+r.uniform(-.3, .3); d = V((math.cos(a), .32-.62*(1-t)+r.uniform(-.1, .1), math.sin(a))); cen = V((0, y-1.4, 0))
            for ro in ((.35, -.75) if t < .85 else (.2,)): card(m, at(y), d, R, R*.8, mat, centre=cen, tint=r.uniform(.6, 1.05)*(.75+.3*t), roll=ro, bend=-.04)
    card(m, at(H*.88), (0, 1, 0), H*.13, H*.09, mat, centre=V((0, H*.7, 0))); card(m, at(H*.88), (.01, 1, 0), H*.13, H*.09, mat, centre=V((0, H*.7, 0)), roll=1.57)
def broad(m, H, seed, crown, fruit=None, mat='leaf_broad', n=130, trunk=.16):
    r = random.Random(seed); cy = H*.66; C = V((0, cy, 0)); top = V((r.uniform(-.2, .2), H*.38, r.uniform(-.2, .2)))
    m.tube([(0, -.1, 0), (.03, .3, 0), top*.6+V((.05, 0, .04)), top], [trunk*1.45, trunk, trunk*.85, trunk*.75], 'bark', 9, cap=False)
    for i in range(7):
        a = i*2*math.pi/7+r.uniform(-.3, .3); e = C+V((math.cos(a)*crown[0]*.7, r.uniform(-.25, .6)*crown[1], math.sin(a)*crown[0]*.7)); mid = top.lerp(e, .5)+V((0, .25, 0))
        m.tube([top-V((0, r.uniform(0, .3), 0)), mid, e], [trunk*.5, trunk*.3, .02], 'bark', 6, cap=False)
    for i in range(n):
        z = 1-2*(i+.5)/n; a = i*2.399963; q = math.sqrt(1-z*z); u = V((q*math.cos(a), z, q*math.sin(a))); 
        if u.y < -.72: continue
        lump = 1+.16*math.sin(a*3+seed)*math.cos(z*5+seed); rad = r.uniform(.5, .92)*lump; p = C+V((u.x*crown[0]*rad, u.y*crown[1]*rad, u.z*crown[0]*rad))
        d = (u+V((r.uniform(-.7, .7), r.uniform(-.45, .35), r.uniform(-.7, .7)))).normalized(); L = r.uniform(.9, 1.3)*crown[0]*.46
        ao = .45+.55*min(1, rad/.9)*(.72+.28*(u.y*.5+.5)); card(m, p-d*L*.45, d, L, L*.95, mat, centre=C-V((0, crown[1]*.4, 0)), tint=ao*r.uniform(.8, 1.1), roll=r.uniform(-1.5, 1.5), bend=.08)
        if fruit and i % 3 == 0:
            f = p+u*.12-V((0, .12, 0)); m.lathe(f, [(0, -.045), (.034, -.03), (.045, 0), (.034, .03), (0, .042)], fruit, 7)
def for_impostor(name):
    """render-ready version with real sprite textures"""
    m = Mesh('imp')
    if 'pine' in name: pine(m, 12, 5 if name.endswith('b') else 1); spr = {'leaf_pine': 'branch_pine'}
    else: broad(m, 7.6, 3, (3.5, 2.9), n=190); spr = {'leaf_broad': 'branch_broad'}
    m.build(ao=False)
    for mt in bpy.data.materials:
        mt.use_nodes = True; nt = mt.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = 1
        if mt.name in spr:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{ROOT}/assets/foliage/{spr[mt.name]}.png'); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(vc.outputs[0], mx.inputs[7])
            nt.links.new(mx.outputs[2], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha'])
        else: b.inputs['Base Color'].default_value = (.12, .07, .04, 1)
def cross(name, W, H, mat, n=2, tilt=0.0, seg=False):
    reset(); m = Mesh(name)
    for i in range(n):
        a = math.pi*i/n+.2; s = V((math.cos(a), 0, math.sin(a)))*W/2; t = V((-s.z, 0, s.x))*tilt
        q = [-s, s, s+V((0, H, 0))+t, -s+V((0, H, 0))+t]; m.poly(q, mat, [(0, 1), (1, 1), (1, 0), (0, 0)], [V((0, 1, 0))]*4)
    m.build(ao=False); export(f'assets/models/plants/{name}.glb')
if __name__ == '__main__':
    P = 'assets/models/plants/'
    for i, (h, sd) in enumerate(((12, 1), (14.5, 5))): reset(); m = Mesh(f'pine_{"ab"[i]}'); pine(m, h, sd); m.cols.append((V((0, 1.5, 0)), V((.4, 3, .4)), None)); m.build(ao=False); export(P+f'pine_{"ab"[i]}.glb')
    for nm, h, sd, cr, fr, n, tr in (('walnut', 7.6, 3, (3.5, 2.9), None, 190, .24), ('plum', 3.9, 8, (1.65, 1.35), 'plum', 95, .09), ('apple', 4.3, 12, (1.8, 1.45), 'apple', 100, .1)):
        reset(); m = Mesh(nm); broad(m, h, sd, cr, fr, n=n, trunk=tr); m.cols.append((V((0, 1, 0)), V((tr*2.2, 2, tr*2.2)), None)); m.build(ao=False); export(P+nm+'.glb')
    # bush for hedges and forest edge
    reset(); m = Mesh('bush'); r = random.Random(2)
    for i in range(26):
        a = i*2.4; u = V((math.cos(a)*r.uniform(.2, 1), r.uniform(.3, 1.2), math.sin(a)*r.uniform(.2, 1))); card(m, u*.15, u, r.uniform(.8, 1.15), .8, 'leaf_broad', centre=V((0, -.2, 0)), tint=r.uniform(.6, 1), roll=r.uniform(-1, 1), bend=.08)
    m.build(ao=False); export(P+'bush.glb')
    # vine canopy laid over the pergola, with hanging edges and grapes
    reset(); m = Mesh('vine_canopy'); r = random.Random(9)
    for i in range(170):
        x, z = r.uniform(4.9, 10.3), r.uniform(-4.9, 1.1); e = min(x-4.9, 10.3-x, z+4.9, 1.1-z)
        if r.random() < .16 and e > .8: continue
        d = V((r.uniform(-1, 1), r.uniform(-.22, .25), r.uniform(-1, 1))); L = r.uniform(.85, 1.25); p = V((x, 2.56+r.uniform(-.03, .16), z)); card(m, p-d.normalized()*L*.5, d, L, L, 'leaf_vine', centre=V((x, 1.0, z)), tint=r.uniform(.65, 1.05), roll=r.uniform(-.3, .3), bend=.07)
    for i in range(48):
        t = r.random(); sd = r.randrange(4); p = V([(4.85, 2.6, -4.9+6*t), (10.35, 2.6, -4.9+6*t), (4.9+5.4*t, 2.6, -4.95), (4.9+5.4*t, 2.6, 1.15)][sd]); L = r.uniform(.45, .85)
        card(m, p, (r.uniform(-.2, .2), -1, r.uniform(-.2, .2)), L, L*.9, 'leaf_vine', up=V((1, 0, .1)) if sd > 1 else V((.1, 0, 1)), centre=V((7.6, 2.0, -1.9)), tint=r.uniform(.6, 1), roll=1.57+r.uniform(-.3, .3))
    for i in range(34):
        x, z = r.uniform(5.2, 10), r.uniform(-4.5, .8); y = 2.42
        for k in range(16):
            t = k/16; R = .055*(1-t)**.6; a = k*2.4; c = V((x+math.cos(a)*R, y-t*.2, z+math.sin(a)*R)); m.lathe(c, [(0, -.017), (.016, 0), (0, .017)], 'grape', 5, tint=r.uniform(.7, 1.2))
    m.build(ao=False); export(P+'vine_canopy.glb')
    cross('grass_tuft', .85, .5, 'leaf_grass', 2, .25); cross('grass_flower_tuft', .9, .62, 'leaf_grass_flowers', 2, .2); cross('marigolds', .62, .52, 'leaf_marigold', 3)
    cross('tomato_plant', .95, 1.25, 'leaf_tomato', 3); cross('corn_plant', 1.3, 2.1, 'leaf_corn', 3); cross('greens', .55, .42, 'leaf_greens', 3)
    cross('pine_far_a', 6.2, 12.4, 'far_pine_a', 2); cross('pine_far_b', 6.2, 12.4, 'far_pine_b', 2); cross('tree_far', 8, 8, 'far_tree', 2)
