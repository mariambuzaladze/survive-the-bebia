"""Shared modelling helpers. All coordinates are GODOT coordinates
(x = east, y = up, z = south, metres); conversion to Blender happens in build()."""
import bpy, math, random, os
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
V = Vector

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def material(name):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
    return m

class Mesh:
    """Collects polygons, then bakes ambient occlusion into vertex colours."""
    def __init__(self, name):
        self.name = name
        self.f = []      # (verts, uvs, mat, normals|None, tint)
        self.cols = []   # collision boxes
    def poly(self, vs, mat, uvs=None, normals=None, tint=1.0):
        vs = [V(v) for v in vs]
        if uvs is None:
            n = (vs[1]-vs[0]).cross(vs[2]-vs[0])
            a = [abs(c) for c in n]
            if a[1] >= a[0] and a[1] >= a[2]: uvs = [(v.x, v.z) for v in vs]
            elif a[0] >= a[2]: uvs = [(v.z, -v.y) for v in vs]
            else: uvs = [(v.x, -v.y) for v in vs]
        self.f.append((vs, uvs, mat, normals, tint))
    def grid(self, o, u, v, mat, step=0.7, uv=None, tint=1.0):
        """Rectangle o + s*u + t*v split into cells so AO has vertices to live on."""
        o, u, v = V(o), V(u), V(v)
        nu, nv = max(1, math.ceil(u.length/step)), max(1, math.ceil(v.length/step))
        for i in range(nu):
            for j in range(nv):
                q = [(i/nu, j/nv), ((i+1)/nu, j/nv), ((i+1)/nu, (j+1)/nv), (i/nu, (j+1)/nv)]
                self.poly([o+u*a+v*b for a, b in q], mat, [uv(a, b) for a, b in q] if uv else None, tint=tint)
    def box(self, c, s, mat, rot=None, step=0.7, col=False, faces='xXyYzZ', tint=1.0, along=False):
        """Box centred at c. rot = euler degrees. along=True runs texture along the longest side."""
        c, s = V(c), V(s)
        R = Euler([math.radians(a) for a in rot]).to_matrix() if rot else Matrix.Identity(3)
        x, y, z = R@V((s.x, 0, 0)), R@V((0, s.y, 0)), R@V((0, 0, s.z))
        o = c-(x+y+z)/2
        sides = {'x': (o, z, y), 'X': (o+x+z, -z, y), 'z': (o+x, -x, y), 'Z': (o+z, x, y),
                 'y': (o, x, z), 'Y': (o+y+z, x, -z)}
        k = random.random()*3
        for f in faces:
            a, u, v = sides[f]
            uv = None
            if along or rot:
                lu, lv = u.length, v.length
                uv = (lambda p, q, lu=lu, lv=lv: (p*lu+k, q*lv+k)) if lu >= lv or not along else (lambda p, q, lu=lu, lv=lv: (q*lv+k, p*lu+k))
            self.grid(a, u, v, mat, step, uv, tint)
        if col: self.cols.append((c, s, rot))
        return self
    def beam(self, a, b, w, h, mat, **k):
        """Box running from a to b."""
        a, b = V(a), V(b); d = b-a; L = d.length
        yaw = math.degrees(math.atan2(-d.z, d.x)); pitch = math.degrees(math.asin(max(-1, min(1, d.y/L))))
        self._oriented((a+b)/2, L, h, w, yaw, pitch, mat, **k)
    def _oriented(self, c, L, h, w, yaw, pitch, mat, col=False, tint=1.0, step=1.0):
        R = Matrix.Rotation(math.radians(yaw), 3, 'Y') @ Matrix.Rotation(math.radians(pitch), 3, 'Z')
        e = R.to_euler()
        self.box(c, (L, h, w), mat, rot=[math.degrees(t) for t in e], step=step, col=col, tint=tint, along=True)
    def tube(self, pts, radii, mat, n=8, cap=True, smooth=True, vs=1.0, tint=1.0):
        rings = []; pts = [V(p) for p in pts]; L = 0; ls = []
        for i, p in enumerate(pts):
            d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized()
            up = V((0, 1, 0)) if abs(d.y) < .9 else V((1, 0, 0))
            s = d.cross(up).normalized(); t = s.cross(d)
            if i: L += (p-pts[i-1]).length
            ls.append(L)
            rings.append([(s*math.cos(a)+t*math.sin(a)) for a in [2*math.pi*k/n for k in range(n+1)]])
        circ = max(.2, 2*math.pi*max(radii))
        for i in range(len(pts)-1):
            for k in range(n):
                idx = [(i, k), (i, k+1), (i+1, k+1), (i+1, k)]
                self.poly([pts[a]+rings[a][b]*radii[a] for a, b in idx][::-1], mat,
                          [((-ls[a]*vs, b/n*circ) if mat in ('beam', 'fence_wood', 'paint_blue') else (b/n*circ, -ls[a]*vs)) for a, b in idx][::-1],
                          [rings[a][b] for a, b in idx][::-1] if smooth else None, tint)
        if cap:
            for i in (0, -1):
                if radii[i] > .004:
                    r = [pts[i]+q*radii[i] for q in rings[i][:-1]]
                    self.poly(r if i == 0 else r[::-1], mat, tint=tint)
    def lathe(self, base, prof, mat, n=16, tint=1.0):
        """prof: [(radius, y)] bottom to top."""
        b = V(base); L = 0
        for i in range(len(prof)-1):
            (r0, y0), (r1, y1) = prof[i], prof[i+1]
            l = math.hypot(r1-r0, y1-y0); nr, ny = (y1-y0)/max(l, 1e-6), -(r1-r0)/max(l, 1e-6)
            for k in range(n):
                a, c = 2*math.pi*k/n, 2*math.pi*(k+1)/n
                pt = lambda r, y, t: b+V((r*math.cos(t), y, r*math.sin(t)))
                nn = lambda t: V((nr*math.cos(t), ny, nr*math.sin(t)))
                R = max(r0, r1)
                quad = [(pt(r0, y0, a), (R*a, -L), nn(a)), (pt(r1, y1, a), (R*a, -L-l), nn(a)), (pt(r1, y1, c), (R*c, -L-l), nn(c)), (pt(r0, y0, c), (R*c, -L), nn(c))]
                if r0 < 1e-5: quad.pop(3)
                elif r1 < 1e-5: quad.pop(2)
                self.poly([q[0] for q in quad], mat, [q[1] for q in quad], [q[2] for q in quad], tint)
            L += l
    def wall(self, a, b, y0, y1, t, out, inn, holes=(), step=0.7, col=True):
        """Wall between plan points a,b=(x,z). holes=(start,width,ybottom,ytop) along the wall.
        'out' faces left of the direction a->b seen from above is avoided: out = right-hand side."""
        a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); d = (b-a); L = d.length; d.normalize()
        n = V((-d.z, 0, d.x))  # right-hand side
        cuts = sorted({0, L, *[h[0] for h in holes], *[h[0]+h[1] for h in holes]})
        def slab(s0, s1, p0, p1):
            if s1-s0 < 1e-4 or p1-p0 < 1e-4: return
            o = a+d*s0+V((0, p0, 0)); u = d*(s1-s0); v = V((0, p1-p0, 0))
            self.grid(o+n*t/2, u, v, out, step); self.grid(o+u-n*t/2, -u, v, inn, step)
            for p, uu, m in ((o-n*t/2, n*t, out), (o+u+n*t/2, -n*t, out)): self.grid(p, uu, v, m, step)
            self.grid(o+v+n*t/2, u, -n*t, out, step); self.grid(o-n*t/2, u, n*t, out, step)
            if col:
                c = o+u/2+v/2; yaw = math.degrees(math.atan2(-d.z, d.x))
                self.cols.append((c, V((s1-s0, p1-p0, t)), (0, yaw, 0) if abs(yaw) > .01 else None))
        for s0, s1 in zip(cuts, cuts[1:]):
            y = y0
            for h in sorted([h for h in holes if h[0] <= s0+1e-4 and h[0]+h[1] >= s1-1e-4], key=lambda h: h[2]):
                slab(s0, s1, y, h[2]); y = h[3]
            slab(s0, s1, y, y1)
    def build(self, ao=True, ground=True, dist=1.6, floor=.4, rays=28, extra=None):
        g2b = lambda v: (v[0], -v[2], v[1])
        verts, faces, uvs, mats, nors, cols = [], [], [], [], [], []
        for vs, uv, m, nn, t in self.f:
            i = len(verts); verts += vs; faces.append(list(range(i, i+len(vs))))
            uvs += uv; mats.append(m)
            fn = (vs[1]-vs[0]).cross(vs[2]-vs[0]).normalized()
            nors += nn if nn else [fn]*len(vs); cols += [t]*len(vs)
        if ao:
            bv, bf = list(verts), list(faces)
            if ground:
                k = len(bv); bv += [V((-80, 0, -80)), V((-80, 0, 80)), V((80, 0, 80)), V((80, 0, -80))]; bf.append([k, k+1, k+2, k+3])
            tree = BVHTree.FromPolygons(bv, bf); rnd = random.Random(4); cache = {}
            dirs = []
            for i in range(rays):
                z = 1-(i+.5)/rays; a = i*2.399963; r = math.sqrt(1-z*z); dirs.append(V((r*math.cos(a), r*math.sin(a), z)))
            i = 0
            for f in faces:
                cen = sum((verts[j] for j in f), V())/len(f)
                for j in f:
                    n = nors[j]; p = verts[j]+(cen-verts[j])*.04+n*.012
                    key = tuple(round(c, 2) for c in (*p, *n))
                    if key not in cache:
                        q = n.to_track_quat('Z', 'Y'); occ = 0
                        for d in dirs:
                            h = tree.ray_cast(p, q@d, dist)
                            if h[0] is not None: occ += (1-h[3]/dist)**.8
                        cache[key] = max(floor, 1-1.05*occ/rays)
                    cols[j] *= cache[key]
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([g2b(v) for v in verts], [], faces)
        names = sorted(set(mats))
        for n in names: me.materials.append(material(n))
        me.polygons.foreach_set('material_index', [names.index(m) for m in mats])
        me.polygons.foreach_set('use_smooth', [True]*len(faces))
        l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [c for u in uvs for c in (u[0], 1-u[1])])
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        ca.data.foreach_set('color', [c for t in cols for c in ((t, t, t, 1) if not isinstance(t, tuple) else t)])
        me.color_attributes.active_color_index = 0
        me.normals_split_custom_set([V(g2b(n)) for n in nors])
        o = bpy.data.objects.new(self.name, me); bpy.context.collection.objects.link(o)
        for i, (c, s, rot) in enumerate(self.cols):
            cm = bpy.data.meshes.new('c'); R = Euler([math.radians(a) for a in rot]).to_matrix() if rot else Matrix.Identity(3)
            p = [g2b(V(c)+R@V((x*s[0]/2, y*s[1]/2, z*s[2]/2))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
            cm.from_pydata(p, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
            co = bpy.data.objects.new(f'{self.name}_{i}-convcolonly', cm); bpy.context.collection.objects.link(co)
        print(self.name, 'tris', sum(len(f)-2 for f in faces), 'cols', len(self.cols))
        return o

def export(path):
    p = os.path.join(ROOT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                              export_active_vertex_color_when_no_material=True, export_apply=True, export_animations=False)
    print('wrote', path, os.path.getsize(p)//1024, 'KB')
