"""Small things people hand to each other during the story."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
def out(m, n): m.build(ground=False, rays=14); export(f'assets/models/story/{n}.glb')
def plate(m, r=.13): m.lathe((0, 0, 0), [(0, .004), (r*.6, .003), (r, .02), (r*.97, .025), (r*.6, .009), (0, .009)], 'enamel_white', 20)
reset(); m = Mesh('plate'); plate(m); out(m, 'plate')
reset(); m = Mesh('khachapuri_slice'); n = 5; R = .112     # a quarter of a round khachapuri, tip at the origin
for i in range(n):
    a, b = (math.pi/2*(i+k)/n-math.pi/4 for k in (0, 1)); p = lambda t, r, y: V((r*math.cos(t), y, r*math.sin(t))); uv = lambda t, r: (.5+r/R*.47*math.cos(t), .5+r/R*.47*math.sin(t))
    m.poly([V((.006, .03, 0)), p(b, R*.86, .034), p(a, R*.86, .034)], 'khachapuri', [(.5, .5), uv(b, R*.86), uv(a, R*.86)]); m.poly([p(a, R*.86, .034), p(b, R*.86, .034), p(b, R, .026), p(a, R, .026)], 'khachapuri', [uv(a, R*.86), uv(b, R*.86), uv(b, R), uv(a, R)]); m.poly([p(a, R, .026), p(b, R, .026), p(b, R*.97, .012), p(a, R*.97, .012)], 'khachapuri', [uv(a, R), uv(b, R), uv(b, R), uv(a, R)])
for t, f in ((-math.pi/4, 1), (math.pi/4, -1)): q = [V((.006, .03, 0)), V((R*math.cos(t), .026, R*math.sin(t))), V((R*math.cos(t), .012, R*math.sin(t))), V((.006, .012, 0))][::f]; m.poly(q, 'khachapuri', [(.45, .5), (.5, .5), (.5, .45), (.45, .45)])
out(m, 'khachapuri_slice')
reset(); m = Mesh('khinkali'); N = 26; prof = [(.0, .008), (.036, .009), (.046, .022), (.040, .038), (.022, .052), (.010, .060), (.009, .070), (.013, .076), (.0, .078)]
def pt(i, j): r_, y = prof[j]; t = 2*math.pi*i/N; k = 1+(.13*math.cos(t*13) if 2 < j < 7 else 0); return V((r_*k*math.cos(t+(j-3)*.12*(j > 3)), y, r_*k*math.sin(t+(j-3)*.12*(j > 3))))
for j in range(len(prof)-1):
    for i in range(N): q = [pt(i, j), pt(i, j+1), pt(i+1, j+1), pt(i+1, j)]; q = [v for k, v in enumerate(q) if (v-q[k-1]).length > 1e-5]; len(q) > 2 and m.poly(q, 'dough', [(.5, .5)]*len(q))
out(m, 'khinkali')
for n, c in (('jar_green', 'jar_pickle'), ('jar_red', 'jar_tkemali')):
    reset(); m = Mesh(n); m.lathe((0, 0, 0), [(0, 0), (.05, 0), (.055, .012), (.055, .14), (.044, .165), (.042, .175)], c, 16); m.lathe((0, .173, 0), [(.047, 0), (.047, .018), (.043, .022), (0, .022)], 'jar_lid', 16); m.box((0, .08, .0545), (.06, .045, .002), 'paper'); out(m, n)
reset(); m = Mesh('phone'); m.box((0, .075, 0), (.072, .15, .008), 'piano_black'); m.box((0, .075, .0045), (.064, .135, .001), 'phone_screen'); m.box((.02, .135, -.0045), (.02, .02, .002), 'soot'); out(m, 'phone')
reset(); m = Mesh('sweater_folded')
for y, w, d in ((.02, .34, .27), (.055, .33, .26)): m.box((0, y, 0), (w, .036, d), 'sweater', step=.06)
m.tube([(-.07, .076, .11), (0, .082, .07), (.07, .076, .11)], [.014]*3, 'sweater', 7); m.box((0, .078, -.02), (.3, .012, .2), 'sweater', step=.06); out(m, 'sweater_folded')
reset(); m = Mesh('churchkhela'); m.tube([(0, .02+i*.022, 0) for i in range(12)], [.006]+[.015+.004*(i % 2) for i in range(10)]+[.006], 'churchkhela', 9); m.tube([(0, .26, 0), (.004, .36, 0)], [.002]*2, 'rope', 4); out(m, 'churchkhela')
reset(); m = Mesh('broom'); m.tube([(0, .32, 0), (0, 1.3, 0)], [.012, .011], 'fence_wood', 7)
for i in range(46): a = i*2.4; r_ = .035*math.sqrt(i/46); m.beam((r_*math.cos(a)*.6, .36, r_*math.sin(a)*.5), (r_*math.cos(a)*3.6, .0, r_*math.sin(a)*1.7), .007, .005, 'hay')
m.tube([(0, .33, 0), (0, .39, 0)], [.03, .022], 'rope', 8); out(m, 'broom')
reset(); m = Mesh('supper'); plate(m, .15)      # evening tea: bread, cheese, tomatoes
for i in range(5): m.box((-.05+i*.022, .045, -.02), (.014, .06, .1), 'dough', rot=(0, 0, 14))
for x, z in ((.05, .06), (.0, .075), (-.05, .065)): m.lathe((x, .012, z), [(0, 0), (.02, .004), (.027, .02), (.018, .036), (0, .038)], 'pepper', 10)
m.box((.075, .03, -.01), (.05, .035, .06), 'cheese'); out(m, 'supper')
