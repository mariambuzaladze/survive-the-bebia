"""People of the village. Bodies: MakeHuman/MPFB (CC0). Clothes, scarf, animations: made here.
Run: pipeline/characters.sh   -> assets/models/characters/<name>.glb + skin textures
Blender axes here: person faces -Y, Z is up, the person's LEFT is +X."""
import bpy, bmesh, math, os, sys, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector as V, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from bl_ext.user_default.mpfb.services import HumanService, TargetService
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); SRC = ROOT+'/pipeline/source/characters/'
E = 'expression/units/caucasian/'
SHAPES = {'blink': [('eye-left-closure', 1), ('eye-right-closure', 1)], 'smile': [('mouth-corner-puller', .9), ('eye-left-slit', .25), ('eye-right-slit', .25)], 'open': [('mouth-open', .8)],
          'brow_up': [('eyebrows-left-up', 1), ('eyebrows-right-up', 1)], 'frown': [('eyebrows-left-down', .9), ('eyebrows-right-down', .9), ('mouth-depression', .5)]}
ARM = .2     # beyond this distance from the middle it is a sleeve (set per person)
CROP = (.2, 0, 1.0, 1.0)      # part of the skin texture that is used: head, neck and hands only (u0, v0, u1, v1)
WHO = {
 'bebia': dict(macro=dict(gender=0, age=.9, weight=.74, muscle=.4, height=.26, proportions=.3, cupsize=.62, firmness=.25), skin='onlytheghosts_old_eurasian_female', brow='eyebrow006',
   detail={'head/head-round': .5, 'head/head-fat-incr': .45, 'head/head-scale-horiz-incr': .22, 'head/head-scale-vert-incr': .1, 'head/head-scale-depth-incr': .2, 'eyes/l-eye-scale-incr': .4, 'eyes/r-eye-scale-incr': .4, 'nose/nose-scale-horiz-incr': .3, 'nose/nose-hump-incr': .35},
   parts=['scarf', 'cardigan', 'skirt', 'apron', 'legs', 'slippers'], mats=dict(top='cardigan', skirt='skirt_dark', apron='apron_cloth', legs='stocking', scarf='scarf_cloth', hair='hair_grey', shoes='slipper')),
 'tsiala': dict(macro=dict(gender=0, age=.78, weight=.62, muscle=.4, height=.42, proportions=.4, cupsize=.55, firmness=.35), skin='onlytheghosts_middle_aged_eurasian_female', brow='eyebrow001',
   detail={'nose/nose-scale-vert-incr': .3, 'nose/nose-point-down': .4, 'head/head-oval': .4, 'head/head-scale-horiz-incr': .1, 'eyes/l-eye-scale-incr': .5, 'eyes/r-eye-scale-incr': .5},
   assets=[('short03', 'hair_red'), ('spamrakuen_tbm_glasses_frames_01', 'glasses_frame')], parts=['robe', 'skirt', 'legs', 'slippers'], mats=dict(top='robe_cloth', skirt='robe_cloth', legs='stocking', shoes='slipper')),
 'eteri': dict(macro=dict(gender=0, age=.68, weight=.7, muscle=.45, height=.38, proportions=.45, cupsize=.6, firmness=.4), skin='onlytheghosts_middle_aged_eurasian_female', brow='eyebrow010',
   detail={'head/head-round': .6, 'head/head-fat-incr': .3, 'head/head-scale-horiz-incr': .1, 'eyes/l-eye-scale-incr': .35, 'eyes/r-eye-scale-incr': .35, 'mouth/mouth-scale-horiz-incr': .3},
   parts=['bun_hair', 'cardigan', 'skirt', 'legs', 'slippers'], mats=dict(top='jumper_teal', skirt='skirt_check', legs='stocking', shoes='slipper')),
 'nodari': dict(macro=dict(gender=1, age=.85, weight=.68, muscle=.5, height=.45, proportions=.4, cupsize=.5, firmness=.5), skin='onlytheghosts_old_eurasian_male', brow='eyebrow001',
   detail={'nose/nose-hump-incr': .6, 'nose/nose-scale-depth-incr': .35, 'nose/nose-scale-vert-incr': .3, 'head/head-rectangular': .3, 'head/head-scale-horiz-incr': .08, 'eyes/l-eye-scale-incr': .3, 'eyes/r-eye-scale-incr': .3},
   assets=[('short04', 'hair_grey_card'), ('male_casualsuit03', 'suit_nodari'), ('shoes04', 'shoes_black')], parts=['flat_cap', 'vest', 'moustache'], mats=dict(top='vest_wool', hair='hair_grey')),
}
def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_backface_culling = False; return m
def groups_of(o): return {g.name: g.index for g in o.vertex_groups}
def sub(o, name, keep, material, uvscale=None):
    """copy of the faces of body object `o` whose vertices all satisfy keep(vertex, weights)"""
    me = o.data.copy(); n = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(n)
    for g in o.vertex_groups: n.vertex_groups.new(name=g.name)
    if me.shape_keys: n.shape_key_clear()
    bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v, v[dl])], context='VERTS')
    if uvscale: project_uv(bm, uvscale)
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(mat(material))
    for p in me.polygons: p.material_index = 0; p.use_smooth = True
    return n
def project_uv(bm, s):
    uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        c = f.calc_center_median(); cx = .3 if c.x > ARM else (-.3 if c.x < -ARM else 0)
        a0 = math.atan2(c.x-cx if abs(cx) < .1 else c.y+.05, -(c.y+.08) if abs(cx) < .1 else c.z-.95)
        for l in f.loops:
            p = l.vert.co; a = math.atan2(p.x-cx if abs(cx) < .1 else p.y+.05, -(p.y+.08) if abs(cx) < .1 else p.z-.95)
            while a-a0 > math.pi: a -= 2*math.pi
            while a-a0 < -math.pi: a += 2*math.pi
            l[uv].uv = (a*.17*s, (p.z if abs(cx) < .1 else p.x)*s)
def edit(o, fn):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); fn(bm); bm.normal_update(); bm.to_mesh(o.data); bm.free(); o.data.update()
def inflate(bm, f, smooth=2):
    for _ in range(smooth): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update(); d = {v: v.normal*f(v.co) for v in bm.verts}
    for v, q in d.items(): v.co += q
def hem(bm, depth=.014, pick=lambda c: True):
    """turn open edges inwards so cloth looks thick"""
    e = [e for e in bm.edges if e.is_boundary and pick((e.verts[0].co+e.verts[1].co)/2)]
    if not e: return
    nor = {v: v.normal.copy() for x in e for v in x.verts}; r = bmesh.ops.extrude_edge_only(bm, edges=e); new = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]; t = KDTree(len(nor)); k = list(nor)
    for i, v in enumerate(k): t.insert(v.co, i)
    t.balance()
    for v in new: v.co -= nor[k[t.find(v.co)[1]]]*depth
    uv = bm.loops.layers.uv.active; ns = set(new)
    if uv:
        for v in new:
            for l in v.link_loops: l[uv].uv = l[uv].uv+V((.004, .012))
def cut(bm, co, no, pick=lambda f: True):
    """trim cloth along a straight line; everything on the side `no` points to is removed"""
    fs = [f for f in bm.faces if pick(f.calc_center_median())]; geom = fs+list({e for f in fs for e in f.edges})+list({v for f in fs for v in f.verts})
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no); co, no = V(co), V(no); bmesh.ops.delete(bm, geom=[f for f in bm.faces if pick(f.calc_center_median()) and (f.calc_center_median()-co).dot(no) > 0], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
def weights_from(o, src):
    """nearest-vertex weights (for things that are not cut from the body)"""
    t = KDTree(len(src.data.vertices)); [t.insert(v.co, i) for i, v in enumerate(src.data.vertices)]; t.balance(); names = [g.name for g in src.vertex_groups]
    for n in names:
        if n not in o.vertex_groups: o.vertex_groups.new(name=n)
    for v in o.data.vertices:
        for g in src.data.vertices[t.find(v.co)[1]].groups: o.vertex_groups[names[g.group]].add([v.index], g.weight, 'REPLACE')
def rigid(o, src, bone):
    for n in [g.name for g in src.vertex_groups]:
        if n not in o.vertex_groups: o.vertex_groups.new(name=n)
    o.vertex_groups[bone].add(list(range(len(o.data.vertices))), 1, 'REPLACE')
def mesh(name, vs, fs, material, uvs=None):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(mat(material)); l = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = True
        for li in p.loop_indices: l.data[li].uv = uvs[me.loops[li].vertex_index] if uvs else (0, 0)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def tube(pts, rad, n=7):
    vs, fs = [], []
    for i, p in enumerate(pts):
        d = (V(pts[min(i+1, len(pts)-1)])-V(pts[max(i-1, 0)])).normalized(); a = d.orthogonal().normalized(); b = d.cross(a)
        for k in range(n): t = 2*math.pi*k/n; vs.append(V(p)+(a*math.cos(t)+b*math.sin(t))*rad[i])
    for i in range(len(pts)-1):
        for k in range(n): q = (k+1) % n; fs.append((i*n+k, i*n+q, (i+1)*n+q, (i+1)*n+k))
    fs += [tuple(range(n))[::-1], tuple(range((len(pts)-1)*n, len(pts)*n))]; return vs, fs

def skull(body, J):
    """centre of the head, its highest point, and a function: distance from the centre to the skin in direction d"""
    g_ = groups_of(body)['body']; skin_ = [any(g.group == g_ for g in v.groups) for v in body.data.vertices]   # real skin only, not MakeHuman's invisible helper shapes
    bv = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons if all(skin_[q] for q in p.vertices)]); top = max(v.co.z for v in body.data.vertices if skin_[v.index]); c = V((0, J['joint-head-2'].y*.35+J['joint-head'].y*.65, top-.115))
    def reach(d, c=c): h = bv.ray_cast(c+d*.4, -d, .4); return (h[0]-c).length if h[0] else .1
    return c, top, reach
def bun_hair(body, J):
    """hair combed back into a bun: strands run from the bun over the skull to the hairline"""
    c, top, reach = skull(body, J); pole = V((0, math.cos(.38), math.sin(.38))); right = V((1, 0, 0)); up = pole.cross(right).normalized(); NA, NV = 72, 18
    LINE = [(0, .78), (.45, .75), (.85, .56), (1.1, .22), (1.25, .02), (1.42, .16), (1.75, .20), (2.0, -.05), (2.25, -.38), (math.pi, -.58)]   # hairline: (angle from the front, height angle)
    def hairline(a):
        for (a0, e0), (a1, e1) in zip(LINE, LINE[1:]):
            if a <= a1: t = (a-a0)/(a1-a0); t = t*t*(3-2*t); return e0+(e1-e0)*t
        return LINE[-1][1]
    def direction(phi, th): return pole*math.cos(th)+(right*math.cos(phi)+up*math.sin(phi))*math.sin(th)
    ends = []
    for i in range(NA):
        phi = 2*math.pi*i/NA; th = .3
        while th < 2.6:
            d = direction(phi, th); a = abs(math.atan2(d.x, -d.y))
            if math.asin(max(-1, min(1, d.z))) < hairline(a): break
            th += .01
        ends.append(th)
    for _ in range(2): ends = [(ends[i-1]+2*ends[i]+ends[(i+1) % NA])/4 for i in range(NA)]
    vs, uv, fs = [], [], []
    for j in range(NV+1):
        for i in range(NA+1):
            t = j/NV; phi = 2*math.pi*i/NA; th = .02+(ends[i % NA]-.02)*t; d = direction(phi, th); lift = .0085*(1-t**4)+.0012*math.sin(phi*23)*(1-t)+.0008
            vs.append(c+d*(reach(d)+lift)); uv.append((i/NA*3, th*.4))
    W = NA+1; fs = [(j*W+i, (j+1)*W+i, (j+1)*W+i+1, j*W+i+1) for j in range(NV) for i in range(NA)]
    hair = mesh('hair', vs, fs, 'hair_brown', uv); m = c+pole*(reach(pole)+.036); vs, uv, fs = [], [], []; NA, NV = 28, 14
    for j in range(NV+1):
        for i in range(NA+1):   # the bun itself: a slightly flattened ball, wound up like a rope
            th = math.pi*j/NV; phi = 2*math.pi*i/NA; r_ = .050*(1+.035*math.sin(phi*3+th*5)); vs.append(m+(right*math.cos(phi)+up*math.sin(phi))*math.sin(th)*r_+pole*math.cos(th)*.042); uv.append((i/NA+th*.55, th*.3))
    W = NA+1; fs = [(j*W+i, (j+1)*W+i, (j+1)*W+i+1, j*W+i+1) for j in range(NV) for i in range(NA)]; bun = mesh('bun', vs, fs, 'hair_brown', uv); out = [hair, bun]
    for o in out: edit(o, lambda bm: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005) and bmesh.ops.recalc_face_normals(bm, faces=bm.faces)); rigid(o, body, 'head')
    return out
def flat_cap(body, J):
    """flat wool cap: a band around the head, a soft crown of eight panels, a stiff peak and a button"""
    c, top, reach = skull(body, J); NA = 48; zb = top-.060; H = .070; o_ = V((0, c.y, zb)); R = []
    for i in range(NA): a = 2*math.pi*i/NA; R.append(reach(V((math.sin(a), -math.cos(a), 0)), o_)+.013)
    for _ in range(3): R = [(R[i-1]+2*R[i]+R[(i+1) % NA])/4 for i in range(NA)]
    ROWS = [(.93, .010), (.97, -.004), (1.0, 0), (1.01, .012), (1.07, .020), (1.10, .031), (1.08, .043), (1.0, .053), (.78, .060), (.5, .0645), (.2, .066)]; vs, fs = [], []
    for k, (f, h) in enumerate(ROWS):
        for i in range(NA):
            a = 2*math.pi*i/NA; seam = 1-.018*max(0, math.cos(a*8))**6*(k > 3); front = max(0, math.cos(a)); q = R[i]*f*seam; vs.append(o_+V((math.sin(a)*q, -math.cos(a)*q-(.007*front if k > 3 else 0), h*H/.066-.006*front*(k > 4)*(1-abs(k-6)/6))))
    fs = [(k*NA+i, k*NA+(i+1) % NA, (k+1)*NA+(i+1) % NA, (k+1)*NA+i) for k in range(len(ROWS)-1) for i in range(NA)]; n = len(vs); vs.append(o_+V((0, 0, H+.0005))); fs += [((len(ROWS)-1)*NA+i, (len(ROWS)-1)*NA+(i+1) % NA, n) for i in range(NA)]
    n = len(vs); NB, ND = 18, 5   # the peak: top side, then back along the underside
    for k in range(2*ND+2):
        d_ = min(k, 2*ND+1-k)/ND; low = .0045 if k > ND else 0
        for i in range(NB+1):
            a = (i/NB-.5)*2.15; w = max(0, math.cos(a/1.075*math.pi/2))**.6; j = (a/(2*math.pi)*NA) % NA; r0 = R[int(j)]*(1-j % 1)+R[(int(j)+1) % NA]*(j % 1); q = r0*.985+.040*w*d_; vs.append(o_+V((math.sin(a)*q, -math.cos(a)*q, .007-.017*d_*d_*w-low+.006*(1-math.cos(a))*d_)))
    W = NB+1; fs += [(n+k*W+i, n+k*W+i+1, n+(k+1)*W+i+1, n+(k+1)*W+i) for k in range(2*ND+1) for i in range(NB)]
    n = len(vs)
    for k, (r_, h) in enumerate(((.0095, 0), (.0085, .0035), (.004, .005))): vs += [o_+V((r_*math.sin(i*math.pi/5), -r_*math.cos(i*math.pi/5), H+h-.001)) for i in range(10)]
    fs += [(n+k*10+i, n+k*10+(i+1) % 10, n+(k+1)*10+(i+1) % 10, n+(k+1)*10+i) for k in range(2) for i in range(10)]+[tuple(n+20+i for i in range(10))]
    o = mesh('cap', vs, fs, 'cap_wool'); edit(o, lambda bm: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)); rigid(o, body, 'head'); return [o]
def scarf(body, J, mats):
    """headscarf tied under the chin, with a strip of grey hair showing at the forehead"""
    bv = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get()); top = max(v.co.z for v in body.data.vertices); c = V((0, J['joint-head-2'].y*.35+J['joint-head'].y*.65, top-.115)); out = []
    NA, NV = 40, 22
    def shell(off, face_top, name, material):
        R = []
        for j in range(NV+1):
            el = math.pi/2-j*(math.pi*.80)/NV; row = []
            for i in range(NA):
                a = 2*math.pi*i/NA; d = V((math.sin(a)*math.cos(el), -math.cos(a)*math.cos(el), math.sin(el))); h = bv.ray_cast(c+d*.4, -d, .4); r = (h[0]-c).length if h[0] else .1; row.append(min(r, .125 if el > -.9 else .115))
            R.append(row)
        for _ in range(3):   # cover the ears smoothly instead of following them
            R = [[max(R[j][i]*.92, (2*R[j][i]+R[j][i-1]+R[j][(i+1) % NA]+R[max(j-1, 0)][i]+R[min(j+1, NV)][i])/6) for i in range(NA)] for j in range(NV+1)]
        vs, uv, idx, fs = [], [], {}, []
        for j in range(NV+1):
            el = math.pi/2-j*(math.pi*.80)/NV
            for i in range(NA):
                a = 2*math.pi*i/NA; aa = a if a < math.pi else a-2*math.pi; fold = .0035*math.sin(aa*7+el*5) if off > .012 else .0008*math.sin(aa*9); d = V((math.sin(a)*math.cos(el), -math.cos(a)*math.cos(el), math.sin(el)))
                back = max(0, math.cos(aa-math.pi))*max(0, -el-.25)*.05; p = c+d*(R[j][i]+off+fold)+V((0, back, -back*1.2)); idx[j, i] = len(vs); vs.append(p); uv.append((aa*.35, el*.35))
        def hole(j, i):   # the opening for the face
            el = math.pi/2-(j+.5)*(math.pi*.80)/NV; a = 2*math.pi*(i+.5)/NA; aa = a if a < math.pi else a-2*math.pi; w = 1.02 if el > -.2 else 1.02-(-el-.2)*.62; w += .22 if off < .012 and el < .25 else 0; return abs(aa) < w and -1.12 < el < face_top-abs(aa)*.18
        for j in range(NV):
            for i in range(NA):
                if not hole(j, i): q = (i+1) % NA; fs.append((idx[j, i], idx[j+1, i], idx[j+1, q], idx[j, q]))
        o = mesh(name, vs, fs, material, uv)
        def fin(bm):
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005)
            for _ in range(2): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            if sum(f.normal.dot(f.calc_center_median()-c) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
            hem(bm, .012 if off > .012 else .003); layer = bm.loops.layers.uv.active   # new cloth at the edge: same pattern scale as the rest
            for v in bm.verts:
                d = v.co-c; r = d.length
                for l in v.link_loops:
                    m = l.face.calc_center_median()-c; am = math.atan2(m.x, -m.y); av = math.atan2(d.x, -d.y); av += 2*math.pi*round((am-av)/(2*math.pi)); l[layer].uv = (av*.35, math.asin(max(-1, min(1, d.z/r)))*.35+r*3)
        edit(o, fin); rigid(o, body, 'head'); return o
    out.append(shell(.013, .60, 'scarf', mats['scarf'])); out.append(shell(.0045, .50, 'fringe', mats['hair']))
    chin = min((v.co for v in body.data.vertices if abs(v.co.x) < .01 and v.co.z > J['joint-neck'].z+.02), key=lambda p: p.y+p.z*.6); k = V((0, chin.y+.004, chin.z-.012))
    vs, fs = [], []
    for part in ([k+V((-.02, -.004, .004)), k+V((0, -.014, 0)), k+V((.02, -.004, .004))], [k, k+V((.02, -.018, -.03)), k+V((.035, -.02, -.085)), k+V((.04, -.012, -.125))], [k, k+V((-.018, -.02, -.028)), k+V((-.028, -.026, -.075)), k+V((-.036, -.02, -.105))]):
        a, b = tube(part, [.013, .017, .013] if len(part) == 3 else [.01, .014, .02, .024]); n = len(vs); vs += [V((p.x, k.y-.008+(p.y-k.y+.008)*(1 if len(part) == 3 else .55), p.z)) for p in a]; fs += [tuple(i+n for i in f) for f in b]
    o = mesh('knot', vs, fs, mats['scarf'], [(p.x*4, p.z*4) for p in vs]); rigid(o, body, 'head'); out.append(o); return out

def build(who):
    S = WHO[who]; bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils; addon_utils.enable('bl_ext.user_default.mpfb')
    m = TargetService.get_default_macro_info_dict(); m.update(S['macro']); m['race'] = dict(asian=0, caucasian=1, african=0)
    b = HumanService.create_human(mask_helpers=False, macro_detail_dict=m); b.name = 'Body'
    for t, w in S['detail'].items():
        f = TargetService.target_full_path(t.split('/')[-1])
        if f: TargetService.load_target(b, f, weight=w)
        else: print('NO TARGET', t)
    TargetService.bake_targets(b); rig = HumanService.add_builtin_rig(b, 'game_engine'); rig.name = 'Rig'
    gi = groups_of(b); J = {}
    for n in ('joint-head', 'joint-head-2', 'joint-neck', 'joint-l-hand', 'joint-l-ankle', 'joint-l-knee', 'joint-pelvis', 'joint-l-elbow', 'joint-l-shoulder', 'joint-spine-1', 'joint-spine-2', 'joint-spine-3'):
        p = [v.co for v in b.data.vertices if any(g.group == gi[n] and g.weight > 0 for g in v.groups)]; J[n] = sum(p, V())/len(p)
    parts, soft = [], []; global ARM; ARM = J['joint-l-shoulder'].x+.045
    # --- assets fitted by MakeHuman
    def asset(folder, material, kind='Clothes'):
        d = SRC+folder; f = [x for x in os.listdir(d) if x.endswith('.mhclo')][0]; o = HumanService.add_mhclo_asset(d+'/'+f, b, asset_type=kind, subdiv_levels=0, material_type='NONE')
        for md in list(o.modifiers): o.modifiers.remove(md)
        o.parent = None; o.data.materials.clear(); o.data.materials.append(mat(material)); [setattr(p, 'material_index', 0) for p in o.data.polygons]; [setattr(p, 'use_smooth', True) for p in o.data.polygons]; print('  asset', folder, len(o.data.polygons)); return o
    fixed = [asset('low-poly', 'eyes', 'Eyes')]; soft += [asset(S['brow'], 'brow_grey' if who in ('bebia', 'nodari') else 'brow_dark', 'Eyebrows')]
    for f, mt in S.get('assets', []): parts.append(asset(f, mt))
    T, K = gi['helper-tights'], gi['helper-skirt']; M = S['mats']; wrist, neck = J['joint-l-hand'], J['joint-neck'].z; hip = J['joint-pelvis'].z; waist = hip+(neck-hip)*.30; print('  joints', {k: round(v.z, 2) for k, v in J.items()})
    for p in S['parts']:
        if p in ('cardigan', 'robe', 'vest'):
            low = {'cardigan': hip-.055, 'robe': hip-.02, 'vest': hip-.005}[p]; armx = {'cardigan': wrist.x-.014, 'robe': wrist.x-.02, 'vest': J['joint-l-shoulder'].x+.012}[p]; top = neck+(.03 if p != 'vest' else .02)
            o = sub(b, p, lambda v, d: T in d and v.co.z > low-.07 and abs(v.co.x) < armx+.06 and v.co.z < top, M['top'], 2.2); base = {'cardigan': .010, 'robe': .010, 'vest': .023}[p]
            def shape(bm):
                inflate(bm, lambda c: base+.030*max(0, min(1, (waist+.03-c.z)/.12))*(p != 'robe')+(.005*math.sin(c.z*46+c.x*9) if abs(c.x) > J['joint-l-shoulder'].x+.05 else .0025*math.sin(c.z*60+c.x*14)), 4)
                cut(bm, (0, 0, low), (0, 0, -1), lambda c: abs(c.x) < .3); ad = (wrist-J['joint-l-elbow']).normalized() if p != 'vest' else V((1, 0, .12)).normalized(); ap = J['joint-l-elbow']+ad*((wrist-J['joint-l-elbow']).length-.012) if p != 'vest' else V((armx, 0, neck-.08))
                for q in (-1, 1): cut(bm, (ap.x*q, ap.y, ap.z), (ad.x*q, ad.y, ad.z), lambda c, q=q: c.x*q > .1)
                if p == 'vest':
                    cut(bm, (0, 0, neck+.005), (0, 0, 1))
                    for q in (-1, 1): cut(bm, (0, 0, neck-.2), V((-q*1.9, 0, 1)), lambda c, q=q: c.x*q > -.001 and c.y < .0)
                if p != 'vest':   # cloth hangs straight over the back instead of following the body
                    bm.normal_update(); bt = BVHTree.FromBMesh(bm)
                    for v in bm.verts:
                        if abs(v.co.x) < .10 and v.co.z < waist and v.normal.y > .1:
                            ys = [h[0].y for h in (bt.ray_cast(V((q*.10, .6, v.co.z)), V((0, -1, 0)), .8) for q in (-1, 1)) if h[0]]
                            if ys: v.co.y = max(v.co.y, max(ys)+.004)
                hem(bm)
            edit(o, shape); parts.append(o)
            if p != 'vest' or True:   # button band and buttons down the front
                bt = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); vs, fs = [], []; z = low+.01; zt = neck-(.02 if p != 'vest' else .205); pts = []
                while z < zt: h = bt.ray_cast(V((0, -1, z)), V((0, 1, 0))); pts.append((z, h[0].y if h[0] else -.1)); z += .02
                for i, (z, y) in enumerate(pts): vs += [(-.016, y-.003, z), (.016, y-.003, z), (-.019, y+.006, z), (.019, y+.006, z)]
                for i in range(len(pts)-1): a = i*4; fs += [(a, a+1, a+5, a+4), (a+2, a, a+4, a+6), (a+1, a+3, a+7, a+5)]
                q = mesh('band', vs, fs, M['top'], [(x*9, z*2.2) for x, y, z in vs]); weights_from(q, b); parts.append(q); vs, fs = [], []
                for z, y in pts[1::5]:
                    n = len(vs); vs += [(.0085*math.cos(k*math.pi/4), y-.008, z+.0085*math.sin(k*math.pi/4)) for k in range(8)]+[(.0085*math.cos(k*math.pi/4), y-.002, z+.0085*math.sin(k*math.pi/4)) for k in range(8)]; fs += [tuple(n+k for k in range(8))]+[(n+k, n+8+k, n+8+(k+1) % 8, n+(k+1) % 8) for k in range(8)]
                q = mesh('buttons', vs, fs, 'button'); weights_from(q, b); parts.append(q)
        elif p == 'skirt':
            ARM = 9
            zmin = min(v.co.z for v in b.data.vertices if any(g.group == K for g in v.groups)); L = waist-zmin; length = {'bebia': .06, 'tsiala': .17, 'eteri': .16}[who]
            o = sub(b, p, lambda v, d: K in d and v.co.z < (waist if 'robe' in S['parts'] else hip+.045), M[p], 2.2)
            def shape(bm):
                for v in bm.verts:
                    c = v.co; t = max(0, min(1, (waist-c.z)/L)); a = math.atan2(c.x, -c.y); f = 1+.1*t+(.045*t*math.sin(a*11) if p == 'skirt' or True else 0); c.x *= f; c.y = -.02+(c.y+.02)*(f+.06*t); c.z = waist-(waist-c.z)*(1-(length if p == 'skirt' else length+.18))/(1) if c.z < waist else c.z
                bm.normal_update()
                for v in bm.verts: v.co += v.normal*(.012 if p == 'skirt' else .022)
                hem(bm, .012 if p == 'skirt' else .005)
            edit(o, shape); parts.append(o); cloth_src = o
        elif p == 'apron':
            dg = bpy.context.evaluated_depsgraph_get(); bts = [BVHTree.FromObject(q, dg) for q in parts if q.name.split('.')[0] in ('cardigan', 'skirt')]; NX, NZ = 13, 16; zt, zb = waist+.01, .27; rows = []
            def hit(o_, d_): h = [x.ray_cast(o_, d_)[0] for x in bts]; h = [x for x in h if x]; return min(h, key=lambda q: (q-o_).length) if h else None
            for j_ in range(NZ+1):
                z = zt+(zb-zt)*j_/NZ; row = []
                for i_ in range(NX+1): a = (i_/NX-.5)*1.9*(1 if j_ > 1 else .9); d_ = V((math.sin(a), -math.cos(a), 0)); o_ = V((0, -.02, z))+d_*.8; h = hit(o_, -d_); row.append((d_, (h-V((0, -.02, z))).length if h else .16, z))
                rows.append(row)
            for j_ in range(1, NZ+1):   # cloth hangs down from the belly, it does not follow it back in
                for i_ in range(NX+1): d_, q_, z = rows[j_][i_]; rows[j_][i_] = (d_, max(q_, rows[j_-1][i_][1]*.985), z)
            vs = [V((0, -.02, z))+d_*(q_+.014+.004*math.sin(i_*1.5)*j_/NZ) for j_, row in enumerate(rows) for i_, (d_, q_, z) in enumerate(row)]; W = NX+1
            o = mesh('apron', vs, [(j_*W+i_, (j_+1)*W+i_, (j_+1)*W+i_+1, j_*W+i_+1) for j_ in range(NZ) for i_ in range(NX)], M['apron'], [((i_/NX)*.95, z_*1.9) for j_, row in enumerate(rows) for i_, (_, _, z_) in enumerate(row)]); edit(o, lambda bm: hem(bm, .006)); weights_from(o, cloth_src); parts.append(o)
            vs = []; z = waist+.0     # waistband all the way round
            for k in range(33): a = 2*math.pi*k/32; d_ = V((math.sin(a), -math.cos(a), 0)); h = hit(V((0, -.02, z))+d_*.27, -d_); q_ = (h-V((0, -.02, z))).length if h else .16; vs += [V((0, -.02, z+e))+d_*(q_+.018) for e in (-.014, .014)]
            o = mesh('band2', vs, [(k*2, k*2+2, k*2+3, k*2+1) for k in range(32)], 'apron_pocket', [(i_*.03, i_ % 2*.03) for i_ in range(len(vs))]); weights_from(o, cloth_src); parts.append(o); g = [(x, zt-.12-.045*n) for n in range(3) for x in (-.07, -.035, 0, .035, .07)]; bt = BVHTree.FromObject(parts[-2], bpy.context.evaluated_depsgraph_get()); vs = []
            for x, z in g: h = bt.ray_cast(V((x, -1, z)), V((0, 1, 0))); vs.append((x, (h[0].y if h[0] else -.2)-.004, z))
            o = mesh('pocket', vs, [(i_, i_+5, i_+6, i_+1) for i_ in (0, 1, 2, 3, 5, 6, 7, 8)], 'apron_pocket', [(x*2, z*2) for x, y, z in vs]); weights_from(o, cloth_src); parts.append(o)
        elif p == 'legs':
            ARM = 9
            o = sub(b, p, lambda v, d: T in d and v.co.z < hip-.12 and v.co.z > .03, M['legs'], 3); edit(o, lambda bm: inflate(bm, lambda c: .003, 1)); parts.append(o)
        elif p == 'slippers':
            o = sub(b, p, lambda v, d: T in d and v.co.z < J['joint-l-ankle'].z-.012, M['shoes'], 3)
            def shape(bm):
                inflate(bm, lambda c: .009, 3)
                for v in bm.verts:
                    if v.co.z < .022: v.co.z = 0.0
                hem(bm, .01)
            edit(o, shape); parts.append(o)
        elif p == 'scarf': parts += scarf(b, J, M)
        elif p == 'bun_hair': parts += bun_hair(b, J)
        elif p == 'flat_cap': parts += flat_cap(b, J)
        elif p == 'moustache':
            lips = [v.co for v in b.data.vertices if any(g.group == gi['lips'] and g.weight > .5 for g in v.groups)]; zt = max(v.z for v in lips); y = min(v.y for v in lips); vs, fs = [], []
            for s in (-1, 1):
                a, f = tube([(s*.002, y-.004, zt+.007), (s*.014, y-.004, zt+.007), (s*.028, y+.004, zt+.002), (s*.041, y+.014, zt-.009)], [.0065, .0085, .0075, .002], 8); n = len(vs); vs += [V((p.x, p.y, zt+.006+(p.z-zt-.006)*1.15)) for p in a]; fs += [tuple(i+n for i in q) for q in f]
            o = mesh('moustache', vs, fs, M['hair'], [(p.x*14, p.z*14) for p in vs]); soft.append(o); weights_from(o, b)
    # --- expressions become shape keys of the head
    base = [v.co.copy() for v in b.data.vertices]; delta = {}
    for s, ts in SHAPES.items():
        d = [V() for _ in base]
        for t, w in ts:
            k = TargetService.load_target(b, TargetService.get_mpfb_data(t) if hasattr(TargetService, 'get_mpfb_data') else os.path.join(DATA, 'targets', E+t+'.target.gz'), weight=0.0, name=t); k = b.data.shape_keys.key_blocks[t]
            for i, p in enumerate(k.data): d[i] += (p.co-base[i])*w
        delta[s] = d
    b.shape_key_clear()
    # --- head + hands: only what is visible
    uv = b.data.uv_layers.active.data; ok = [True]*len(base); covered = 'scarf' in S['parts']
    inside = [False]*len(base)
    for p in b.data.polygons:
        c = sum((V(uv[l].uv) for l in p.loop_indices), V((0, 0)))/len(p.loop_indices); head = ((c.x > .635 and c.y > .14) or (.2 < c.x < .6 and c.y > .8)) and all(b.data.vertices[q].co.z > neck-.05 and abs(b.data.vertices[q].co.x) < .12 for q in p.vertices); hand = .37 < c.x < .78 and c.y < .2 and abs(b.data.vertices[p.vertices[0]].co.x) > wrist.x-.03
        if head or hand:
            for v in p.vertices: inside[v] = True
    H = {gi[n] for n in ('helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue', 'helper-l-eyelashes-1', 'helper-l-eyelashes-2', 'helper-r-eyelashes-1', 'helper-r-eyelashes-2')}; body = gi['body']
    keep = [any(g.group in H for g in v.groups) or (inside[v.index] and any(g.group == body for g in v.groups)) for v in b.data.vertices]
    head = sub(b, 'Head', lambda v, d: keep[v.index], 'skin_'+who); src = [i for i, k in enumerate(keep) if k]
    assert len(src) == len(head.data.vertices)
    for n in ('teeth', 'lash', 'tongue_red'): head.data.materials.append(mat(n))
    hg = [{g.group for g in v.groups} for v in head.data.vertices]; hu = head.data.uv_layers.active.data; L_ = {gi[n] for n in gi if 'eyelashes' in n}; Th = {gi['helper-upper-teeth'], gi['helper-lower-teeth']}
    for p in head.data.polygons:
        s = hg[p.vertices[0]]; p.material_index = 1 if s & Th else (2 if s & L_ else (3 if gi['helper-tongue'] in s else 0))
        if p.material_index == 0:
            for l in p.loop_indices: u = hu[l].uv; hu[l].uv = ((u.x-CROP[0])/(CROP[2]-CROP[0]), (u.y-CROP[1])/(CROP[3]-CROP[1]))
    D = {s: [d[i] for i in src] for s, d in delta.items()}
    t = KDTree(len(base)); [t.insert(p, i) for i, p in enumerate(base) if any(g.group == body for g in b.data.vertices[i].groups)]; t.balance()
    for o in soft:
        near = [t.find(v.co)[1] for v in o.data.vertices]
        for s in D: D[s] += [delta[s][i] for i in near]
    # every material on a moving mesh costs time each frame in the browser: share one coloured material for the small
    # plain parts, and hang everything that never bends (hair, scarf, glasses, eyes) on the head bone
    RIGID = {'scarf_cloth', 'hair_grey', 'hair_red', 'hair_brown', 'hair_grey_card', 'cap_wool', 'glasses_frame'}
    fixed += [o for o in parts if o.data.materials[0].name in RIGID]; parts = [o for o in parts if o not in fixed]
    PLAIN = {'button': (.75, .68, .55), 'slipper': (.16, .1, .09), 'stocking': (.27, .22, .19), 'teeth': (.86, .82, .74), 'tongue_red': (.6, .25, .24), 'lash': (.12, .08, .06)}
    def join(objs, name, bone=None):
        for o in objs:   # same vertex-group order everywhere, colour attribute for the shared materials
            for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
            u = o.data.uv_layers.active; u.name = 'UVMap'; [o.data.uv_layers.remove(x) for x in [x for x in o.data.uv_layers if x.name != 'UVMap']]
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = objs[0]; o.name = o.data.name = name
        names = [m.name for m in o.data.materials]; out = []; tint = {}
        for q in o.data.polygons:
            n = names[q.material_index]; tint[q.index] = PLAIN.get(n, (1, 1, 1)); n = 'plain' if n in PLAIN else ('apron_cloth' if n == 'apron_pocket' else n)
            if n not in out: out.append(n)
            q.material_index = out.index(n)
        idx = [q.material_index for q in o.data.polygons]; o.data.materials.clear(); [o.data.materials.append(mat(n)) for n in out]
        for q, i in zip(o.data.polygons, idx): q.material_index = i
        bones = {x.name for x in rig.data.bones}
        for g in list(o.vertex_groups):
            if g.name not in bones: o.vertex_groups.remove(g)
        if bone:
            o.vertex_groups.clear(); w = o.matrix_world.copy(); o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone; bpy.context.view_layer.update(); o.matrix_world = w
        else:
            o.parent = rig; md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig; bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
        ca = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
        for q in o.data.polygons:
            t = tint[q.index]
            for l in q.loop_indices: z = o.data.vertices[o.data.loops[l].vertex_index].co.z; c = min(1, .72+z*.45) if name == 'Clothes' else 1; ca.data[l].color = (c*t[0], c*t[1], c*t[2], 1)
        return o
    head = join([head]+soft, 'Head'); assert len(head.data.vertices) == len(D['blink']), (len(head.data.vertices), len(D['blink']))
    head.shape_key_add(name='Basis')
    for s in SHAPES:
        k = head.shape_key_add(name=s, from_mix=False)
        for i, d in enumerate(D[s]): k.data[i].co = head.data.vertices[i].co+d
    cl = join(parts, 'Clothes'); join(fixed, 'Headwear', 'head'); bpy.data.objects.remove(b); print(who, 'height %.2f' % max(v.co.z for v in cl.data.vertices), 'head tris', sum(len(p.vertices)-2 for p in head.data.polygons), 'clothes tris', sum(len(p.vertices)-2 for p in cl.data.polygons))
    skin(S['skin'], who); return rig, head, cl
def skin(folder, who):
    d = SRC+folder; f = [x for x in os.listdir(d) if x.endswith('.png')][0]; im = bpy.data.images.load(d+'/'+f); import numpy as np
    w, h = im.size; a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[int(CROP[1]*h):int(CROP[3]*h), int(CROP[0]*w):int(CROP[2]*w)]
    o = bpy.data.images.new('skin_'+who, a.shape[1], a.shape[0]); o.pixels[:] = a.ravel(); o.scale(1024, 1024); p = ROOT+'/assets/textures/characters/'; os.makedirs(p, exist_ok=True); o.filepath_raw = p+'skin_%s.jpg' % who; o.file_format = 'JPEG'; o.save()
from bl_ext.user_default.mpfb.services import LocationService
DATA = LocationService.get_mpfb_data('')
if __name__ == '__main__':
    import anims
    who = sys.argv[sys.argv.index('--')+1]; rig, head, cl = build(who); anims.make(rig, who)
    p = ROOT+'/assets/models/characters/%s.glb' % who; os.makedirs(os.path.dirname(p), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', export_animation_mode='ACTIONS', export_morph=True, export_morph_normal=False, export_try_sparse_sk=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_force_sampling=True, export_optimize_animation_size=True, export_image_format='NONE')
    print('wrote', who, os.path.getsize(p)//1024, 'KB')
