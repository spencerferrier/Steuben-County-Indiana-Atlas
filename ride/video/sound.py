"""Makes ride/video/audio.wav, a quiet soundtrack of rail joints, rumble, two steam whistles, and a street car bell. It is all calculated, so nothing is borrowed. Needs numpy."""
import wave
from pathlib import Path
import numpy as np
R = 44100; N = R * 60; rng = np.random.default_rng(1909); t = np.arange(N) / R; out = np.zeros(N)
def band(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(np.fft.rfft(x) * np.exp(-(np.maximum(lo - f, 0) / (lo * .4 + 1)) ** 2 - (np.maximum(f - hi, 0) / (hi * .4)) ** 2), len(x))
def env(points): return np.interp(t, *zip(*points))
noise = rng.standard_normal(N); low = band(noise, 40, 170); low /= np.abs(low).max(); air = band(rng.standard_normal(N), 200, 900); air /= np.abs(air).max()
# loud beside the track, quiet over the map and the photographs
level = env([(0, 0), (.6, .7), (4.8, .8), (5.4, .22), (10.8, .22), (11.4, .5), (15, .8), (19.3, .8), (19.7, .6), (23.4, .6), (24, .2), (29.5, .3), (31.6, 1), (32.4, .2), (35.8, .2), (36.4, .55), (43.4, .5), (44, .7), (51, .7), (51.5, 1), (54.8, 1), (55.6, .45), (57.5, .35), (60, 0)])
out += level * (low * .30 + air * .05)
at, k = .4, 0
while at < 59:  # four wheels over a joint, then a gap
    i = int(at * R); n = int(.12 * R); e = np.arange(n) / R; hit = band(rng.standard_normal(n), 260, 620); hit /= np.abs(hit).max(); out[i:i + n] += hit * np.minimum(e / .005, 1) * np.exp(-e * 42) * .30 * [1, .7, .85, .6][k % 4] * level[i]; at += [.13, .52, .13, .92][k % 4]; k += 1
def whistle(s, d, g):
    i = int(s * R); n = int(d * R); e = np.arange(n) / R; p = np.minimum(e / .16, 1) * np.minimum((d - e) / .35, 1); w = sum(np.sin(2 * np.pi * np.cumsum(f * (.955 + .045 * np.minimum(e / .2, 1) - .02 * np.maximum(e - d + .4, 0))) / R + j) for j, f in enumerate([370, 440, 554, 659])); breath = band(rng.standard_normal(n), 500, 2200); w = (w / 4 + breath / np.abs(breath).max() * .25) * p * g
    for delay, k in [(0, 1), (.21, .3), (.47, .16), (.83, .08)]: a = i + int(delay * R); m = min(n, N - a); out[a:a + m] += w[:m] * k
whistle(.7, 1.0, .16); whistle(2.0, 1.7, .18); whistle(55.3, 1.0, .13); whistle(56.6, 2.0, .14)
for s in (36.3, 36.75):
    i = int(s * R); n = int(1.2 * R); e = np.arange(n) / R; out[i:i + n] += sum(np.sin(2 * np.pi * f * e) * np.exp(-e * d) * g for f, d, g in [(1180, 4, .05), (2360, 6, .025), (3190, 9, .015)])
out = np.tanh(out / np.abs(out).max() * 1.1) * .62
with wave.open(str(Path(__file__).with_name('audio.wav')), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((out * 32767).astype('<i2').tobytes())
