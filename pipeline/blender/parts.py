from kit import *
rnd = random.Random(7)
def T(lo=.8, hi=1.08): return rnd.uniform(lo, hi)

def abox(m, ax, c, s, mat, **k):
    """box whose size is (along wall, height, through wall); ax='x' or 'z' = wall direction"""
    m.box(c, s if ax == 'x' else (s[2], s[1], s[0]), mat, **k)

def window(m, ax, c, w, h, out, trim='paint_blue', glass='glass_dark', cas='paint_white', curtain=False, sill=True, depth=.12):
    """c = centre of opening on the OUTER wall face; out=+1/-1 outward along the other axis."""
    c = V(c); a = V((1, 0, 0)) if ax == 'x' else V((0, 0, 1)); n = V((0, 0, out)) if ax == 'x' else V((out, 0, 0))
    b = lambda u, y, d, s, mat, **k: abox(m, ax, c+a*u+V((0, y, 0))+n*d, s, mat, step=.8, along=True, **k)
    for sx in (-1, 1):
        b(sx*(w/2+.05), 0, .015, (.12, h+.22, .07), cas)
        b(sx*(w/2-.03), 0, -depth, (.06, h, .07), trim)
    b(0, h/2+.07, .02, (w+.34, .14, .09), cas); b(0, h/2+.16, .04, (w+.42, .05, .15), cas)
    if sill: b(0, -h/2-.05, .05, (w+.3, .07, .2), cas)
    b(0, h/2-.03, -depth, (w, .06, .07), trim); b(0, -h/2+.03, -depth, (w, .06, .07), trim)
    b(0, 0, -depth, (.07, h, .06), trim); b(0, h*.2, -depth, (w, .045, .05), trim)
    g = c-n*(depth); u = a*w*(out if ax == 'x' else -out)
    m.poly([g-u/2-V((0, h/2, 0)), g+u/2-V((0, h/2, 0)), g+u/2+V((0, h/2, 0)), g-u/2+V((0, h/2, 0))], glass, [(0, 0), (1, 0), (1, 1), (0, 1)])
    if curtain:
        for sx in (-1, 1): drape(m, g-n*.06+a*sx*w*.33-V((0, 0, 0)), a, w*.36, h, 'lace')
def drape(m, c, a, w, h, mat, amp=.025, folds=5):
    N = folds*4; n = V((0, 1, 0)).cross(a)
    P = lambda i, y: c+a*(i/N-.5)*w+n*amp*math.sin(i/N*folds*2*math.pi)+V((0, y, 0))
    for i in range(N):
        q = [P(i, -h/2), P(i+1, -h/2), P(i+1, h/2), P(i, h/2)]; uv = [(i/N*w, h), ((i+1)/N*w, h), ((i+1)/N*w, 0), (i/N*w, 0)]
        m.poly(q, mat, uv, tint=T(.85, 1)); m.poly(q[::-1], mat, uv[::-1])

BAL = [(0, .045), (.1, .045), (.16, .028), (.3, .06), (.44, .025), (.52, .05), (.62, .028), (.78, .045), (.86, .045)]
def baluster(m, p, a, mat):
    n = a.cross(V((0, 1, 0))); t = T(.85, 1.05)
    for (y0, w0), (y1, w1) in zip(BAL, BAL[1:]):
        for s in (1, -1):
            o = p+n*.012*s; aa = a*s
            q = [o-aa*w0+V((0, y0, 0)), o+aa*w0+V((0, y0, 0)), o+aa*w1+V((0, y1, 0)), o-aa*w1+V((0, y1, 0))]
            m.poly(q, mat, [(y0, 0), (y0, w0*2), (y1, w1*2), (y1, 0)], tint=t)
def railing(m, p0, p1, mat='paint_blue', col=True):
    p0, p1 = V(p0), V(p1); d = p1-p0; L = d.length; a = d/L
    m.beam(p0+V((0, .95, 0)), p1+V((0, .95, 0)), .11, .06, mat); m.beam(p0+V((0, .1, 0)), p1+V((0, .1, 0)), .07, .06, mat)
    N = int(L/.145)
    for i in range(N): baluster(m, p0+a*((i+.5)*L/N)+V((0, .1, 0)), a, mat)
    if col:
        c = (p0+p1)/2+V((0, .6, 0)); s = V((L if abs(a.x) > .5 else .1, 1.2, L if abs(a.z) > .5 else .1)); m.cols.append((c, s, None))
def fringe(m, p0, p1, y, mat='paint_blue', drop=.26):
    """Carved scalloped board hanging below the eave between posts, arching towards them."""
    p0, p1 = V(p0), V(p1); d = p1-p0; L = d.length; a = d/L; N = max(8, int(L/.09)); n = a.cross(V((0, 1, 0)))
    def yb(i):
        t = i/N; e = min(t, 1-t)*L; return y-drop-.42*max(0, 1-e/.62)**2-(.045 if i % 2 else 0)
    for i in range(N):
        for s in (1, -1):
            A, B = p0+a*L*i/N+n*.02*s, p0+a*L*(i+1)/N+n*.02*s
            q = [V((A.x, yb(i), A.z)), V((B.x, yb(i+1), B.z)), V((B.x, y, B.z)), V((A.x, y, A.z))]
            uv = [(L*i/N, 0), (L*(i+1)/N, 0), (L*(i+1)/N, drop), (L*i/N, drop)]
            m.poly(q if s > 0 else q[::-1], mat, uv if s > 0 else uv[::-1])
def slope(m, pts, mat, under=None, th=.05, sub=6):
    """Roof plane from eave edge (pts[0]->pts[1]) up to pts[2],pts[3] (may coincide)."""
    p = [V(q) for q in pts]; u = (p[1]-p[0]).normalized(); n = (p[1]-p[0]).cross(p[-1]-p[0]).normalized(); v = n.cross(u)
    for i in range(sub):
        for j in range(sub):
            f = lambda a, b: (p[0].lerp(p[1], a)).lerp((p[3] if len(p) > 3 else p[2]).lerp(p[2], a), b)
            q = [f(i/sub, j/sub), f((i+1)/sub, j/sub), f((i+1)/sub, (j+1)/sub), f(i/sub, (j+1)/sub)]
            if (q[2]-q[3]).length < 1e-4: q.pop()
            uv = [((w-p[0]).dot(u), -(w-p[0]).dot(v)) for w in q]
            m.poly(q, mat, uv)
            if under: m.poly([w-n*th for w in q][::-1], under, uv[::-1])
    m.poly([p[0]-n*th, p[1]-n*th, p[1], p[0]], mat, [(0, 0), ((p[1]-p[0]).length, 0), ((p[1]-p[0]).length, th), (0, th)], tint=.8)
def plank_door(m, w, h, mat, y=0, t=.05, hw='iron'):
    """leaf with hinge at x=0, spans +x, centred on z=0"""
    N = round(w/.17)
    for i in range(N): m.box(((i+.5)*w/N, y+h/2, 0), (w/N-.008, h, t), mat, step=1.1, tint=T(.85, 1.05), along=True)
    for yy in (.28, h/2, h-.28):
        for s in (-1, 1): m.box((w/2, y+yy, s*(t/2+.012)), (w-.04, .13, .024), mat, along=True, tint=.92)
    for s in (-1, 1):
        m.box((w-.1, y+h*.49, s*(t/2+.03)), (.05, .2, .012), hw); m.tube([(w-.1, y+h*.5, s*(t/2+.03)), (w-.1, y+h*.5, s*(t/2+.08)), (w-.2, y+h*.5, s*(t/2+.085))], [.011]*3, hw, 6)
def pickets(m, a, b, h=1.35, y=0, mat='fence_wood', gap=.165, col=True):
    a, b = V((a[0], y, a[1])), V((b[0], y, b[1])); d = b-a; L = d.length; d /= L; n = V((-d.z, 0, d.x))
    for yy in (.3, h-.3): m.beam(a+V((0, yy, 0))-n*.04, b+V((0, yy, 0))-n*.04, .04, .08, mat, tint=.8)
    N = int(L/gap); yaw = math.degrees(math.atan2(-d.z, d.x))
    for i in range(N):
        if rnd.random() < .015: continue
        hh = h+rnd.uniform(-.07, .06); p = a+d*(i+.5)*L/N
        m.box(p+V((0, hh/2+.03, 0)), (.1, hh, .022), mat, rot=(0, yaw, rnd.gauss(0, 1.3)), step=3, tint=T(.7, 1.12), faces='xXYzZ')
    k = max(1, round(L/2.4))
    for i in range(k+1): m.box(a+d*L*i/k-n*.1+V((0, h*.5, 0)), (.1, h+.12, .1), mat, step=2, tint=.72)
    if col: m.cols.append(((a+b)/2+V((0, 1, 0)), V((L, 2.4, .16)), (0, yaw, 0)))
