"""Hand-keyed animations for the MakeHuman 'game_engine' skeleton.
A pose is {bone: (x, y, z) degrees around the person's own axes} plus arm directions:
  'armL': (upper direction, forearm direction, palm twist)   directions: x = outwards, y = forwards, z = up"""
import bpy, math
from mathutils import Vector as V, Matrix, Quaternion, Euler
FPS = 24
DOWN = ((.22, .02, -1), (.12, .22, -1), 0)
def arms(l=DOWN, r=None): return {'armL': l, 'armR': r or l}
def mix(*ps):
    o = {}
    for p in ps: o.update(p)
    return o
def apply(rig, pose, frame, root=(0, 0, 0)):
    pb = rig.pose.bones
    for b in pb:
        b.rotation_mode = 'QUATERNION'; R = b.bone.matrix_local.to_3x3().to_quaternion(); q = Quaternion()
        if b.name in pose: q = Euler([math.radians(a) for a in pose[b.name]]).to_quaternion()
        b.rotation_quaternion = R.inverted()@q@R
    for s, k in ((1, 'armL'), (-1, 'armR')):
        if k in pose:
            u, f, tw = pose[k]; sx = 'l' if s > 0 else 'r'; D = lambda d: V((d[0]*s, -d[1], d[2])).normalized(); U, F = pb['upperarm_'+sx], pb['lowerarm_'+sx]; ru, rf = (U.bone.tail_local-U.bone.head_local).normalized(), (F.bone.tail_local-F.bone.head_local).normalized()
            qu = ru.rotation_difference(D(u)); qf = (qu@rf).rotation_difference(D(f))@qu; qf = Quaternion(D(f), math.radians(tw*s))@qf
            for b, q in ((U, qu), (F, qu.inverted()@qf)): R = b.bone.matrix_local.to_3x3().to_quaternion(); b.rotation_quaternion = R.inverted()@q@R
    curl = pose.get('_curl', (24, 24))
    for s, c in ((1, curl[0]), (-1, curl[1])):
        sx = '_l' if s > 0 else '_r'; at = lambda n: pb[n+sx].bone.head_local; h = at('hand'); n = (at('index_01')-h).cross(at('pinky_01')-h).normalized()*s
        if n.dot(pb['thumb_03'+sx].bone.tail_local-h) < 0: n = -n
        for f, k in (('index', .8), ('middle', .95), ('ring', 1.1), ('pinky', 1.25), ('thumb', .45)):
            for i in (1, 2, 3):
                b = pb['%s_0%d%s' % (f, i, sx)]; d = (b.bone.tail_local-b.bone.head_local).normalized(); R = b.bone.matrix_local.to_3x3().to_quaternion(); q = Quaternion(d.cross(n).normalized(), math.radians(c*k*(1 if i > 1 else .7))); b.rotation_quaternion = R.inverted()@q@R
    for b in pb: b.keyframe_insert('rotation_quaternion', frame=frame)
    h = pb['pelvis']; R = h.bone.matrix_local.to_3x3(); h.location = R.inverted()@V((root[0], -root[1], root[2])); h.keyframe_insert('location', frame=frame)
def fingers(c, sides='lr'):   # c = curl in degrees around the hand's own axis
    return {'_curl': (c, sides)}
def make(rig, who):
    bpy.context.view_layer.objects.active = rig; rig.animation_data_create(); names = [b.name for b in rig.pose.bones]
    old = who == 'bebia'; stoop = 9 if old else 4; hgt = rig.pose.bones['pelvis'].bone.head_local.z
    leg = lambda t, k, f=0: (('thigh', -t), ('calf', k), ('foot', f))
    def legs(l, r): q = lambda n, s: {'thigh': 5*s, 'foot': -4*s}.get(n, 0); return {n+'_l': (a, q(n, 1), 0) for n, a in leg(*l)} | {n+'_r': (a, q(n, -1), 0) for n, a in leg(*r)}
    def spine(b=0, tw=0, si=0, hx=0, hz=0, hy=0): b += stoop; return {'spine_01': (b*.4, si*.5, tw*.3), 'spine_02': (b*.3, si*.3, tw*.4), 'spine_03': (b*.3, si*.2, tw*.3), 'neck_01': (-b*.35+hx*.4, hy*.4, hz*.4), 'head': (-b*.45+hx*.6, hy*.6, hz*.6)}
    stand = legs((2, 4, 2), (2, 4, 2))
    # x of the arm vectors points away from the body, so the same numbers mirror
    HIP = ((.75, -.35, -.75), (-.75, .35, -.45), 0); BEHIND = ((.32, -.42, -1), (-.62, -.5, -.42), 0); FOLD = ((.26, .22, -1), (-.78, .72, -.12), 25); OFFER = ((.12, .42, -1), (-.16, 1, .02), 90); CARRY = ((.18, .25, -1), (-.35, 1, .1), 90)
    TALK = ((.25, .35, -1), (.12, .9, .25), 60); UP = ((.3, .45, -.8), (-.1, .55, .95), 0); WIDE = ((.85, .5, -.15), (.35, .9, .35), 70); LAP = ((.2, .3, -1), (-.3, .9, -.25), 30)
    rest = {'nodari': arms(BEHIND), 'eteri': arms(FOLD), 'bebia': arms(((.28, .12, -1), (-.55, .75, -.35), 20)), 'tsiala': arms(FOLD)}[who]
    A = {}
    def clip(n, sec, f, loop=True, step=3):
        N = int(sec*FPS); ks = []
        for i in list(range(0, N, step))+[N]: t = i/N; p, root = f(t if not (loop and i == N) else 0.0); ks.append((i, p, root))
        A[n+('-loop' if loop else '')] = ks
    S = lambda t, k=1, ph=0: math.sin(2*math.pi*(t*k+ph)); br = lambda t: (0, 0, .002*S(t, 2))
    ease = lambda t, a, b: (lambda u: u*u*(3-2*u))(max(0, min(1, (t-a)/(b-a))))
    def lerp_arm(a, b, k): return tuple(tuple(x+(y-x)*k for x, y in zip(a[i], b[i])) for i in (0, 1))+(a[2]+(b[2]-a[2])*k,)
    clip('idle', 5, lambda t: (mix(stand, spine(1.2*S(t, 2), 0, 1.5*S(t), 1.5*S(t, 1, .2), 7*S(t, 1, .1)), rest), (.008*S(t), 0, .002*S(t, 2))))
    A0 = {'bebia': (15, .92), 'tsiala': (18, 1.0), 'eteri': (17, 1.0), 'nodari': (25, 1.15)}[who]; sw = A0[0]
    def walk(t):
        def one(p): a = S(t, 1, p); return (sw*a+2, 6+(46 if who == 'nodari' else 30)*max(0, S(t, 1, p+.24))**1.4, 8*S(t, 1, p+.35))
        side = 4 if old else 2; aL, aR = S(t, 1, .5), S(t); g = 13
        am = {'armL': ((.24, .05+.3*aL, -1), (.1, .45+.3*aL, -1), 0), 'armR': ((.24, .05+.3*aR, -1), (.1, .45+.3*aR, -1), 0)} if who != 'nodari' else rest
        return mix(legs(one(0), one(.5)), spine(3, -5*S(t), side*S(t, 1, .25), 0), {'pelvis': (0, side*S(t, 1, .25), 5*S(t))}, am), (.014*S(t, 1, .25)*(1.6 if old else 1), 0, .012*S(t, 2, .1)-.012)
    clip('walk', A0[1], walk, step=2)
    def carry(t): p, r = walk(t); return mix(p, arms(CARRY), {'_curl': (14, 14)}), r
    clip('walk_carry', A0[1], carry, step=2)
    clip('offer', 3, lambda t: (mix(stand, spine(5+1.5*S(t), 0, 0, 3*S(t), 4*S(t, 1, .25)), arms(OFFER), {'_curl': (12, 12)}), br(t)))
    def talk(t): k = .5+.5*S(t, 2); j = .5+.5*S(t, 3, .3); return mix(stand, spine(2+2*S(t, 2), 4*S(t), 0, 3*S(t, 4), 5*S(t, 1, .2), 3*S(t, 2, .1)), {'armL': lerp_arm(rest['armL'], TALK, k*.8), 'armR': lerp_arm(TALK, UP, j*.6)}), br(t)
    clip('talk', 4, talk)
    clip('ask', 3.2, lambda t: (mix(stand, spine(8+2*S(t), 0, 3*S(t), -3, 0, 12), {'armL': HIP, 'armR': lerp_arm(TALK, WIDE, .5+.5*S(t, 2))}), br(t)))
    clip('scold', 2.4, lambda t: (mix(stand, {'_curl': (30, 45)}, spine(5+2*S(t, 2), 0, 0, 4*S(t, 2), 0), {'armL': HIP, 'armR': ((.3, .6, -.75), (-.05+.16*S(t, 3), .6, 1), 0)}), br(t)))
    def greet(t): k = ease(t, 0, .22)*(1-ease(t, .72, 1)); h = ease(t, .3, .45)*(1-ease(t, .65, .85)); return mix(stand, spine(3+7*h, 0, 4*S(t, 2)*h, -4*h, 10*h), arms(lerp_arm(rest['armL'], lerp_arm(WIDE, ((.45, .75, -.35), (-.55, .9, .1), 40), h), k), lerp_arm(rest['armR'], lerp_arm(WIDE, ((.45, .75, -.2), (-.55, .9, .25), 40), h), k))), br(t)
    clip('greet', 3.2, greet, False, 2)
    clip('wave', 2.2, lambda t: (mix(stand, spine(0, 0, 3*S(t), -4), {'armL': rest['armL'], 'armR': lerp_arm(rest['armR'], ((.75, .3, .35), (.12+.4*S(t, 3), .25, 1), 0), ease(t, 0, .18)*(1-ease(t, .82, 1)))}), br(t)), False, 2)
    clip('stir', 2, lambda t: (mix(stand, {'_curl': (30, 60)}, spine(12, 3*S(t), 0, 6), {'armL': HIP, 'armR': ((.2+.06*S(t), .5+.06*S(t, 1, .25), -1), (-.25+.15*S(t), 1, -.1), 0)}), br(t)))
    clip('sweep', 2.2, lambda t: (mix(stand, {'_curl': (62, 62)}, spine(15, 14*S(t), 0, 4, 0), {'armL': ((.05, .55, -1), (-.55+.2*S(t), .75, -.35), 0), 'armR': ((.15, .45, -.9), (-.35+.2*S(t), .8, .25), 0)}), (.02*S(t), 0, 0)))
    sit = legs((84, 80, -3), (80, 78, 0)); low = (0, -.02, -(hgt-.5))
    clip('sit', 5, lambda t: (mix(sit, spine(2+S(t, 2), 0, 1.5*S(t), 2*S(t, 1, .2), 9*S(t, 1, .1)), arms(LAP)), low))
    clip('sit_talk', 4, lambda t: (mix(sit, spine(6+2*S(t, 2), 4*S(t), 0, 3*S(t, 4), 5*S(t, 1, .2)), {'armL': LAP, 'armR': lerp_arm(TALK, UP, .4+.4*S(t, 2))}), low))
    def seeds(t): k = ease(t, .12, .3)*(1-ease(t, .42, .6)); return mix(sit, spine(4, 0, 0, 4*k, 14*S(t)*(1-k)), {'armL': LAP, 'armR': lerp_arm(LAP, ((.18, .55, -.85), (-.42, .35, 1), 0), k)}), low
    clip('sit_seeds', 4.5, seeds)
    clip('phone', 4, lambda t: (mix(stand, {'_curl': (45, 20)}, spine(10, 0, 0, 14+3*S(t), -6+4*S(t)), {'armL': ((.15, .5, -1), (-.35, .85, .35), 60), 'armR': ((.12, .4, -1), (-.3+.08*S(t, 3), .9, .3), 0)}), br(t)))
    clip('phone_far', 3, lambda t: (mix(stand, spine(-4, 0, 0, -8+2*S(t), 3*S(t)), {'armL': rest['armL'], 'armR': ((.15, .95, -.25), (-.12, 1, .3), 0)}), br(t)))
    for n, ks in A.items():
        act = bpy.data.actions.new(n); rig.animation_data.action = act
        for f, p, root in ks: apply(rig, p, f, root)
        act.frame_range  # evaluated on export
        act.use_fake_user = True
    rig.animation_data.action = None
    for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
    print('clips', ', '.join(A))
