"""Trims CC0 recordings and synthesises the radio tune (original, plucked-string melody)."""
import sys, os, subprocess, tempfile; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
import aud, numpy as np
A = ROOT+'/pipeline/source/audio/'; O = ROOT+'/assets/audio/'; SR = 44100
def load(k): 
    s = aud.Sound.file(A+k+'.mp3').resample(SR, aud.RESAMPLE_QUALITY_MEDIUM if hasattr(aud, 'RESAMPLE_QUALITY_MEDIUM') else 1); d = s.data(); return d if d.ndim == 2 else d[:, None]
def save(n, d, peak=.8, ogg=True):
    d = np.asarray(d, np.float32); d = d if d.ndim == 2 else d[:, None]; d = d-d.mean(0); d = d/np.abs(d).max()*peak; d = np.ascontiguousarray(d.astype(np.float32))
    p = O+n+('.ogg' if ogg else '.wav'); s = aud.Sound.buffer(d, SR)
    s.write(p, SR, d.shape[1], aud.FORMAT_S16, aud.CONTAINER_OGG if ogg else aud.CONTAINER_WAV, aud.CODEC_VORBIS if ogg else aud.CODEC_PCM, 112000, 4096); print('AUDIO', n, '%.1fs' % (len(d)/SR), d.shape[1], os.path.getsize(p)//1024, 'KB')
def loop(d, a, L, x=2.0):
    a, L, x = int(a*SR), int(L*SR), int(x*SR); s = d[a:a+L+x].copy(); f = np.linspace(0, 1, x)[:, None]; s[:x] = s[:x]*np.sqrt(f)+s[L:L+x]*np.sqrt(1-f); return s[:L]
def fade(s, a=.004, b=.05): a, b = int(a*SR), int(b*SR); s = s.copy(); s[:a] *= np.linspace(0, 1, a)[:, None]; s[-b:] *= np.linspace(1, 0, b)[:, None]; return s
def mono(d): return d.mean(1, keepdims=True)
def report(k):
    d = mono(load(k))[:, 0]; w = SR//4; e = [float(np.sqrt((d[i:i+w]**2).mean())) for i in range(0, len(d)-w, w)]; print('ENV', k, '%.0fs' % (len(d)/SR), ' '.join('%d' % (x*1000) for x in e[:140]))
def steps(k, pre, n=5, L=.34):
    d = mono(load(k)); w = SR//100; e = np.array([np.abs(d[i:i+w]).max() for i in range(0, len(d)-w, w)]); got = []
    for i in np.argsort(-e):
        if all(abs(i-g) > 45 for g in got) and 10 < i < len(e)-40: got.append(i)
        if len(got) == n+3: break
    for q, i in enumerate(got[3:]): s = max(0, (i-6))*w; save(f'step_{pre}_{q}', fade(d[s:s+int(L*SR)], .01, .12), .5, False)
if __name__ == '__main__':
    if sys.argv[-1] == 'report':
        for k in ('346267', '216878', '402465', '483163', '483166', '642780', '627335', '479594'): report(k)
        sys.exit()
    os.makedirs(O, exist_ok=True)
    save('ambience_birds', loop(load('160280'), 20, 70), .7); save('ambience_wind', loop(load('181801'), 5, 45), .6)
    save('hens', mono(loop(load('479594'), 8, 24, 1)), .7)
    cut = lambda k, a, b, out=.25: fade(mono(load(k))[int(a*SR):int(b*SR)], .01, out)
    save('door_open', cut('346267', 1.5, 2.7), .5, False); save('door_close', cut('402465', 2.95, 3.6), .6, False)
    save('gate_open', cut('483163', 4.15, 5.5), .6, False); save('gate_close', cut('483166', 1.7, 3.1), .6, False); save('rooster', cut('627335', 1.9, 4.3, .4), .7, False)
    steps('635056', 'grass'); steps('398777', 'gravel'); steps('546091', 'wood')
    # radio: Karplus-Strong plucked tune in a Phrygian-ish mode, 6/8, band-limited like a small speaker
    rng = np.random.default_rng(3); b = .21; N_ = {k: 220*2**(v/12) for k, v in dict(A=0, B=2, C=3, D=5, E=7, F=8, G=10, a=12, b=14, c=15, d=17, e=19).items()}
    def pluck(f, L, v):
        n = int(SR/f); y = rng.uniform(-1, 1, n); out = np.empty(int(L*SR)); 
        for i in range(0, len(out), n): out[i:i+n] = y[:len(out[i:i+n])]; y = .4985*(y+np.roll(y, 1))
        return out*v
    A1 = 'E-a-G-|F-E-D-|E-F-G-|E-----|E-a-b-|c-b-a-|G-F-G-|a-----|'; B1 = 'c-c-b-|a-G-a-|b-a-G-|F-E---|D-E-F-|G-F-E-|D-C-B-|A-----|'
    t = (A1+A1+B1+B1).replace('|', ''); out = np.zeros(int((len(t)*b+.0)*SR)+SR*3); bass = 'AADAAAEAAADAAAEACAEDDADA'+'CAEDDAEA'
    for i, ch in enumerate(t):
        s = int(i*b*SR)
        if ch != '-': p = pluck(N_[ch], 1.1, .8); out[s:s+len(p)] += p
        if i % 6 in (0, 3, 4): p = pluck(N_[bass[(i//6) % len(bass)]]/(2 if i % 6 == 0 else 1), .9, .5 if i % 6 == 0 else .22); out[s:s+len(p)] += p
        if i % 6 in (3, 5): p = pluck(N_[bass[(i//6) % len(bass)]]*1.4983, .5, .16); out[s:s+len(p)] += p
    L = int(len(t)*b*SR); out[:len(out)-L] += out[L:]; out = out[:L]; F = np.fft.rfft(out); fr = np.fft.rfftfreq(L, 1/SR); F *= (fr/280)**2/(1+(fr/280)**2)/(1+(fr/3400)**4); out = np.tanh(np.fft.irfft(F, L)*1.6)+rng.normal(0, .006, L); save('radio_tune', out, .7)
