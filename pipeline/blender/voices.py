"""Synthesised sounds for the story: wordless mumbling voices, eating, phone, little tune. All made here."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from audio import *
from kit import ROOT
rng = np.random.default_rng(8)
def reson(x, f, bw):
    r = np.exp(-np.pi*bw/SR); a1, a2 = 2*r*np.cos(2*np.pi*f/SR), -r*r; y = np.zeros(len(x)); p = q = 0.0
    for i in range(len(x)): v = x[i]*(1-r)+a1*p+a2*q; y[i] = v; q = p; p = v
    return y
VOW = {'a': (780, 1250, 2600), 'e': (520, 1850, 2550), 'i': (330, 2250, 2950), 'o': (500, 900, 2500), 'u': (350, 800, 2350)}
def syllable(v, f0, L, shift, breath):
    n = int(L*SR); t = np.arange(n)/SR; f = f0*(1+.05*np.sin(2*np.pi*5.5*t+rng.uniform(0, 6)))*np.linspace(rng.uniform(.96, 1.1), rng.uniform(.86, 1.02), n); ph = np.cumsum(f)/SR; src = np.tanh(3*(1-2*(ph % 1)))*.8+rng.normal(0, breath, n)
    y = sum(reson(src, F*shift, B)*g for F, B, g in zip(VOW[v], (90, 120, 180), (1, .6, .3))); k = int(.018*SR); con = np.zeros(n); con[:k] = rng.normal(0, 1, k)*np.linspace(1, 0, k)*.05; env = np.minimum(1, t/.022)*np.minimum(1, (L-t)/.06); return (y/np.abs(y).max()*env+con)[:, None]
for w, f0, sh, br in (('bebia', 205, 1.05, .16), ('tsiala', 262, 1.16, .07), ('eteri', 222, 1.1, .09), ('nodari', 112, .92, .14)):
    for i, v in enumerate('aeioua'): save(f'voice_{w}_{i}', syllable(v, f0*rng.uniform(.93, 1.09), rng.uniform(.11, .16), sh, br), .55, False)
def crunch(): n = int(.32*SR); t = np.arange(n)/SR; x = rng.normal(0, 1, n)*sum(np.exp(-((t-c)/.018)**2) for c in (.05, .12, .2, .26)); x = np.convolve(x, np.ones(14)/14, 'same'); return x[:, None]
for i in range(3): save(f'bite_{i}', crunch(), .5, False)
t = np.arange(int(.5*SR))/SR; save('phone_buzz', (np.sign(np.sin(2*np.pi*165*t))*.5*((t % .25) < .16)*np.minimum(1, t/.01))[:, None], .3, False)
def note(f, L, a=6.0): t = np.arange(int(L*SR))/SR; return sum(np.sin(2*np.pi*f*k*t)*np.exp(-a*k**.6*t)/k for k in range(1, 6))
def tune(ns, L): o = np.zeros(int(L*SR)); [o.__setitem__(slice(int(s*SR), min(len(o), int(s*SR)+len(x))), o[int(s*SR):int(s*SR)+len(x)]+x[:len(o)-int(s*SR)]) for s, f, d in ns for x in [note(f, d)]]; return o[:, None]
save('objective', tune([(0, 587, .5), (.09, 880, .7)], .8), .3, False); save('day_end', tune([(0, 294, 2), (.0, 440, 2), (.45, 494, 2), (.9, 440, 2), (1.35, 392, 2), (1.8, 370, 3), (1.8, 294, 3), (2.7, 294, 3), (2.7, 440, 3)], 6), .5)
def cricket(f, rate, g, seed): # chirps: short bursts of a high tone
    q = np.random.default_rng(seed); n = 8*SR; o = np.zeros(n); t = np.arange(int(.045*SR))/SR; p = np.sin(2*np.pi*f*t)*np.sin(np.pi*t/.045)**2; s = q.uniform(0, 1/rate)
    while s < 7.7: [o.__setitem__(slice(int((s+k*.055)*SR), int((s+k*.055)*SR)+len(p)), p*g*q.uniform(.8, 1)) for k in range(3)]; s += 1/rate*q.uniform(.95, 1.05)
    return o
c = [sum(cricket(*a, seed=i+10*k) for i, a in enumerate([(4300, 1.7, .5), (4720, 2.1, .3), (3900, 1.3, .25), (5100, 2.6, .12)])) for k in (0, 1)]; save('ambience_crickets', np.stack([c[0]+.4*c[1], c[1]+.4*c[0]], 1), .35)
