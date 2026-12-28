"""Terrain mesh with blend weights in vertex colour (R=dirt G=road B=garden soil), plus scatter positions."""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
import numpy as np
from mathutils import noise
def sm(a, b, x): t = max(0, min(1, (x-a)/(b-a))); return t*t*(3-2*t)
N = lambda x, z, s, o=0: noise.noise(V((x*s+o, z*s-o, o*.37)))
def road_z(x): return 17.2+1.6*math.sin(x*.035)*sm(8, 60, abs(x))
def inside(x, z, e=0): return -14-e < x < 14+e and -16-e < z < 12+e
def height(x, z):
    out = max(abs(x)-15, z-12.6, -16.6-z, 0); k = sm(0, 5, out); h = .05*N(x, z, .45)*(1-.6*k)
    dr = abs(z-road_z(x)); rough = N(x, z, .09, 3)*.7+N(x, z, .25, 5)*.22; road = sm(5.5, 2.0, dr)
    flat = sm(9, 0, max(abs(z-29)-8, 0)+max(abs(x)-34, 0)*.3)  # bench for the neighbours
    h += k*rough*(1-road)*(1-.8*flat)-.2*sm(3.2, 1.8, dr)+.05*road*math.sin(dr*2.4)
    d = math.hypot(x*.8, z+2); hill = sm(38, 330, d); dirn = .55+.45*(-z/max(d, 1)); h += hill*(34+62*dirn+26*N(x, z, .008, 2)+9*N(x, z, .025, 7))
    return h+max(0, -z-17)*.045*sm(0, 20, -z-17)
def weights(x, z):
    n = N(x, z, .5, 1)*.5+N(x, z, 1.7, 4)*.3; dr = abs(z-road_z(x)); road = sm(2.7, 1.7, dr+n*.7); dirt = 0; soil = 0
    if inside(x, z, .5):
        t = (11.6-z)/14.5; px = 3.9-3.6*max(0, t-.35)/.65 if t < 1.1 else .3
        dirt = max(sm(1.5, .5, abs(x-px)+n)*(z > -4.5), sm(2.6, .8, max(abs(x-7.6)-2.2, abs(z+1.9)-2.4)+n), sm(2, .4, max(abs(x+1.5)-6.2, abs(z+2.0)-2.6)+n), sm(2.2, .5, max(abs(x-8.2)-5.2, abs(z+9.5)-3.2)+n), sm(1.8, .4, max(abs(x+11.6)-1.2, abs(z+7)-1.6)+n), sm(1.2, .3, max(abs(x-6.4)-1.6, abs(z-9)-2.8)+n)*.75)
        soil = sm(.5, .1, max(abs(x+8.7)-4.3, abs(z-5.3)-4.5)+n*.3)
    dirt = max(dirt, sm(1.6, .4, max(abs(x-6)-2.6, abs(z-13.6)-1.4)+n)*.8, .6*sm(4.6, 2.4, dr+n))
    return dirt, road, soil
if __name__ == '__main__':
    ax = [i for i in range(-46, 47)]; g_ = 46.; st = 1.
    while g_ < 520: st *= 1.17; g_ += st; ax = [-g_]+ax+[g_]
    reset(); n = len(ax); vs = [(x, -z, height(x, z)) for z in ax for x in ax]; fs = [(j*n+i, (j+1)*n+i, (j+1)*n+i+1, j*n+i+1) for j in range(n-1) for i in range(n-1)]
    me = bpy.data.meshes.new('terrain'); me.from_pydata(vs, [], fs); me.materials.append(material('terrain')); me.polygons.foreach_set('use_smooth', [True]*len(fs))
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', [c for z in ax for x in ax for c in (*weights(x, z), 1)]); uv = me.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv', [c for l in me.loops for c in (vs[l.vertex_index][0], vs[l.vertex_index][1])]); o = bpy.data.objects.new('terrain', me); bpy.context.collection.objects.link(o)
    c = [k for k, a in enumerate(ax) if abs(a) <= 46]; cm = bpy.data.meshes.new('c'); q = len(c); cm.from_pydata([(ax[i], -ax[j], height(ax[i], ax[j])) for j in c for i in c], [], [(j*q+i, (j+1)*q+i, (j+1)*q+i+1, j*q+i+1) for j in range(q-1) for i in range(q-1)])
    bpy.context.collection.objects.link(bpy.data.objects.new('ground-colonly', cm)); print('terrain tris', len(fs)*2); export('assets/models/terrain/terrain.glb')
    # ---- scatter ----
    r = random.Random(21); out = {k: [] for k in ('grass_tuft', 'grass_flower_tuft', 'pine_a', 'pine_b', 'pine_far_a', 'pine_far_b', 'tree_far', 'bush', 'walnut', 'tomato_plant', 'greens', 'corn_plant', 'marigolds')}
    def put(k, x, z, s, dy=0, tall=1): out[k].append([round(v, 3) for v in (x, height(x, z)+dy, z, r.uniform(0, 6.283), s, s*tall)])
    built = [(-7.4, 4.4, -11.9, -2.3), (8.2, 13.4, -12.4, -7.9), (-13.2, -10.2, -10.4, -7.2), (-13.2, -11.6, -15.1, -13.4), (-13.2, -4.2, .7, 10.1), (3.2, 3.9, -11.6, -8.9), (13.0, 23.0, 24, 34), (-24, -13, 23.5, 34)]
    free = lambda x, z, e=0: not any(a-e < x < b+e and c-e < z < d+e for a, b, c, d in built)
    for i in range(60000):
        x, z = r.uniform(-34, 34), r.uniform(-32, 34); w = max(weights(x, z)); yard = inside(x, z)
        if len(out['grass_tuft']) > 9500: break
        if w > .22+r.random()*.3 or not free(x, z): continue
        edge = yard and min(abs(x-14), abs(x+14), abs(z-12), abs(z+16)) < .8
        if not yard and r.random() < .35: continue
        s = r.uniform(.45, .8) if yard and not edge else r.uniform(.8, 1.5); put('grass_flower_tuft' if r.random() < (.05 if yard else .13) else 'grass_tuft', x, z, s, -.03)
    def spaced(k, x, z, d, L=[]):
        if any((x-a)**2+(z-b)**2 < d*d for a, b in L): return False
        L.append((x, z)); return True
    for i in range(3000):
        x, z = r.uniform(-62, 62), r.uniform(-70, 66); dr = abs(z-road_z(x))
        if (inside(x, z, 6) or dr < 7 or (abs(x) < 34 and 12 < z < 40)): continue
        if len(out['pine_a'])+len(out['pine_b']) > 105: break
        if z > -16 and r.random() < .45: continue
        if spaced(0, x, z, 4.2): put(r.choice(('pine_a', 'pine_b')), x, z, r.uniform(.75, 1.2), -.15)
    for i in range(60000):
        a = r.uniform(0, 6.283); d = 62+(r.random()**.62)*300; x, z = math.cos(a)*d, math.sin(a)*d
        if abs(z-road_z(x)) < 8 and abs(x) < 130: continue
        if N(x, z, .013, 9) < -.18+.1*r.random(): continue   # meadows between the trees
        if len(out['pine_far_a']) > 2600: break
        put('tree_far' if r.random() < .12 else r.choice(('pine_far_a', 'pine_far_a', 'pine_far_b')), x, z, r.uniform(.8, 1.45), -.5)
    for x, z, s in ((11.2, 6.2, 1), (-20, 12.8, .9), (27, 23, 1.05), (-27, 27, 1.1), (6, 27, .85)): put('walnut', x, z, s, -.05)
    for i in range(46):
        x, z = r.uniform(-34, 34), r.choice((r.uniform(12.9, 13.6), r.uniform(20.6, 23), r.uniform(-19, -16.8)))
        if (2 < x < 9.5 and z < 14) or (0 < x < 2.6 and z < 14.5) or not free(x, z, 1): continue
        put('bush', x, z, r.uniform(.6, 1.25), -.05)
    for j in range(11):
        for x in (-12.2, -10.45): put('tomato_plant', x, 1.6+j*.8, r.uniform(.85, 1.05), .1)
    for j in range(16): put('greens', -8.7+r.uniform(-.06, .06), 1.5+j*.54, r.uniform(.7, 1.1), .14)
    for j in range(20): put('greens', -6.95+r.uniform(-.06, .06), 1.4+j*.43, r.uniform(.5, .75), .13)
    for j in range(18): put('corn_plant', -5.2+r.uniform(-.1, .1), 1.4+j*.48, r.uniform(.8, 1.1), .1)
    for i in range(46):
        k = i % 3; x, z = ((r.uniform(-6.6, -5.7) if i % 2 else r.uniform(-3.7, -1.2)), -2.15+r.uniform(-.2, .15)) if k == 0 else ((r.uniform(-1.5, 2.7), 11.35+r.uniform(-.2, .2)) if k == 1 else (r.uniform(-13, -5), 11.3+r.uniform(-.2, .2))); put('marigolds', x, z, r.uniform(.75, 1.15), -.02)
    json.dump(out, open(os.path.join(ROOT, 'pipeline/scatter.json'), 'w')); print({k: len(v) for k, v in out.items()})
