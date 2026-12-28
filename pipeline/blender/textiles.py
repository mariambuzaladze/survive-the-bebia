"""Original pattern textures (kilim, carpet, oilcloth...) drawn with numpy."""
import bpy, os, numpy as np
O = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../assets/textures')); os.makedirs(O, exist_ok=True); R = np.random.default_rng(5)
def save(n, a, alpha=None):
    H, W = a.shape[:2]; px = np.ones((H, W, 4), np.float32); px[..., :3] = np.clip(a, 0, 1); 
    if alpha is not None: px[..., 3] = alpha
    im = bpy.data.images.new(n, W, H, alpha=True); im.pixels[:] = px[::-1].ravel(); im.filepath_raw = f'{O}/{n}.png'; im.file_format = 'PNG'; im.save()
def C(h): return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
def weave(a, k=.1): H, W = a.shape[:2]; y, x = np.mgrid[:H, :W]; return a*(1-k+k*((x+y) % 2)[..., None])*(1+R.normal(0, .035, (H, W, 1)))
def rug(n, W, H, border, field, cols):
    y, x = np.mgrid[:H, :W]; a = np.empty((H, W, 3)); a[:] = C(field); q = 8; X, Y = x//q, y//q; w, h = W//q, H//q
    cx = w//2; pit = 22
    for i, cy in enumerate(range(pit//2+2, h, pit)):
        d = np.abs(X-cx)+np.abs(Y-cy)
        for r, c in zip((11, 9, 7, 5, 3, 1), cols*2): a[d <= r] = C(c)
        for s in (-1, 1): e = np.abs(X-cx-s*18)+np.abs(Y-cy-pit//2); a[e <= 5] = C(cols[1]); a[e <= 3] = C(cols[2]); a[e <= 1] = C(cols[0])
    b = np.minimum(np.minimum(X, w-1-X), np.minimum(Y, h-1-Y)); a[b < 6] = C(border); t = (X+Y) % 6; a[(b >= 1) & (b < 5) & (np.abs(t-3)+np.abs(b-2.5) < 2.2)] = C(cols[1]); a[b == 6] = C(cols[2]); a[b == 0] = C(cols[3])
    save(n, weave(a, .16))
rug('kilim', 512, 320, '3a1c1c', '7d1f22', ['1f2a44', 'c99a3c', 'e4d5b0', '2b1a18']); rug('carpet', 512, 512, '1c2238', '6e1a24', ['d8c08a', '23345a', 'b5532a', '2a1514'])
y, x = np.mgrid[:512, :512]
a = np.ones((512, 512, 3))*C('f0ead8'); s = 64; ck = ((x//s) % 2+(y//s) % 2); a[ck == 1] = C('d98a80'); a[ck == 2] = C('b83a36')
save('oilcloth', a*(1+R.normal(0, .012, (512, 512, 1))))
a = np.ones((512, 512, 3))*C('e8e4d6'); u, v = x % 128, y % 128; grout = (u < 3) | (v < 3); d = np.hypot(u-64, v-64); th = np.arctan2(v-64, u-64); fl = d < 22+14*np.cos(th*4); a[fl] = C('4d7393'); a[d < 9] = C('d6a63c'); cr = np.hypot(np.minimum(u, 128-u), np.minimum(v, 128-v)) < 18; a[cr] = C('6f93ad'); a[grout] = C('a9a396'); save('tiles', a*(1+R.normal(0, .015, (512, 512, 1))))
u, v = x % 64, y % 64; d = np.hypot(u-32, v-32); th = np.arctan2(v-32, u-32); hole = ((d < 21) & (d > 9) & (np.cos(th*6) > .1)) | (np.hypot(np.minimum(u, 64-u), np.minimum(v, 64-v)) < 9) | (((x//4+y//4) % 2 == 0) & (d > 24)); save('lace', weave(np.ones((512, 512, 3))*C('f3efe4'), .08), np.where(hole, .12, .95))
save('knit', np.clip(np.stack([np.ones((512, 512))]*3, -1)*C('9c2f35')*(.72+.28*np.abs(np.sin((x+np.abs((y % 32)-16)*.8)*np.pi/16)))[..., None], 0, 1)); im = None
a = np.ones((512, 512, 3))*C('ece8dd')
for i in range(26):
    px, py = R.integers(0, 512, 2); dx, dy = (x-px+256) % 512-256, (y-py+256) % 512-256; d = np.hypot(dx, dy); th = np.arctan2(dy, dx)+i; a[d < 20+9*np.cos(th*5)] = C(['c4566a', '6a83b5', 'd59a44'][i % 3]); a[d < 7] = C('f0dd90')
save('flower_cloth', weave(a, .06))
r = np.hypot(x-256, y-256)/256; n = R.normal(0, 1, (32, 32)); n = np.kron(n, np.ones((16, 16))); 
for _ in range(14): n = (n+np.roll(n, 5, 0)+np.roll(n, -5, 0)+np.roll(n, 5, 1)+np.roll(n, -5, 1))/5
n /= n.std(); a = C('d79a45')[None, None]*(1+.12*n[..., None]); a[n > .9] = C('8f4a1c'); a[(n > .55) & (n <= .9)] = C('b87430'); save('khachapuri', a)
a = np.ones((256, 256, 3))*C('b98a35'); y, x = np.mgrid[:256, :256]; X, Y = (x-128)/128, (y-128)/128; a[(np.abs(X) < .8) & (np.abs(Y) < .85)] = C('c9a24a'); a[(np.hypot(X, (Y+.2)) < .42)] = C('e3c46a'); a[(np.abs(X) < .42*(1.1+Y)) & (Y > .05) & (Y < .85)] = C('5a1f24'); a[np.hypot(X, (Y+.18)*.85) < .26] = C('4a2320'); a[np.hypot(X, (Y+.16)*.8) < .17] = C('b98660'); save('icon', a)
y, x = np.mgrid[:512, :256]; a = np.ones((512, 256, 3))*C('20292e'); g = ((x*.6+y*.4) % 400)/400; a += .10*np.clip(1-np.abs(g-.5)*4, 0, 1)[..., None]; cu = np.minimum(x, 255-x) < 84+10*np.sin(y*.012); fo = .62+.2*np.sin(np.minimum(x, 255-x)*.33); a[cu] = (np.ones(3)*C('cfcabb')*fo[..., None])[cu]*.62; save('window_curtain', a)
W_ = 512; y, x = np.mgrid[:512, :512]; a = np.ones((512, 512, 3))*C('b9a47e')   # 2x2 sepia portraits, drawn as soft silhouettes
def blob(cx, cy, rx, ry, c, s=.12): 
    global a; d = np.hypot((x-cx)/rx, (y-cy)/ry); k = np.clip((1-d)/s+.5, 0, 1)[..., None]; a = a*(1-k)+C(c)*k
for i, people in enumerate(([(96, 1), (164, .94)], [(128, 1.05)], [(70, .9), (128, 1), (186, .9)], [(128, .72)])):
    ox, oy = (i % 2)*256, (i//2)*256; q = (x >= ox) & (x < ox+256) & (y >= oy) & (y < oy+256); keep = a.copy(); a[q] = C('c9b68f')*(1-.25*np.hypot((x-ox-128)/180, (y-oy-120)/180))[..., None][q]
    for j, (px, s) in enumerate(people):
        X, B = ox+px, oy+256; blob(X, B-20, 46*s, 95*s, ['3d3226', '5a4a38', '2f2821'][(i+j) % 3]); blob(X, B-135*s, 25*s, 31*s, 'cdb38c'); blob(X, B-(154 if (i+j) % 2 else 158)*s, 27*s, 17*s, ['3a2d20', '8f8371'][(i*j+i) % 2])
    out = ~q; a[out] = keep[out]
save('photos', a*(1+R.normal(0, .02, (512, 512, 1))))
print('TEXTILES ok')
# --- cloth for the people
y, x = np.mgrid[:512, :512]
save('knit_plain', np.stack([np.ones((512, 512))]*3, -1)*(.62+.38*np.abs(np.sin((x+np.abs((y % 32)-16)*.8)*np.pi/16)))[..., None])
def flowers(n, base, cols, leaf, k, lo, hi, seed):
    Q = np.random.default_rng(seed); a = np.ones((512, 512, 3))*C(base)
    for i in range(k):
        px, py = Q.integers(0, 512, 2); s = Q.uniform(lo, hi); dx, dy = (x-px+256) % 512-256, (y-py+256) % 512-256; d = np.hypot(dx, dy); th = np.arctan2(dy, dx)+i
        for q in (0, 2.1, 4.2): lx, ly = dx-np.cos(q+i)*s*1.35, dy-np.sin(q+i)*s*1.35; u = lx*np.cos(q+i)+ly*np.sin(q+i); v = -lx*np.sin(q+i)+ly*np.cos(q+i); a[(u/(s*.7))**2+(v/(s*.28))**2 < 1] = C(leaf)
        c = C(cols[i % len(cols)]); a[d < s*(1+.22*np.cos(th*5))] = c; a[d < s*(.66+.14*np.cos(th*5+1))] = c*.72; a[d < s*.26] = C('e8c66a')
    save(n, weave(a, .07))
flowers('scarf', '4a1220', ['c93b4a', 'e0a23c', 'd96a7a', 'f0e2cf'], '3f6a45', 34, 17, 30, 11); flowers('robe', '2f5a6e', ['e9dcc6', 'd9788a', 'e6b14d'], '1d4350', 60, 9, 17, 12); flowers('apron', 'dfe3ee', ['5b78b0', '8fa5cf', 'c05a6b'], '7d9b7b', 46, 8, 14, 13)

# grey hair: fine strands running back from the forehead
q = np.random.default_rng(5); s1 = q.normal(0, 1, 512); s1 = (s1+np.roll(s1, 1)*.7)/1.2; wave = ((np.arange(512)[None, :]+6*np.sin(np.arange(512)[:, None]*2*np.pi/512)).astype(int)) % 512; save('hair_strands', np.clip(np.array([.66, .65, .63])*(1+.13*s1[wave])[..., None], 0, 1))
