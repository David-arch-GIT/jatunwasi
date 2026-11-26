# 545_synth_pisadas.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: pedido de la usuaria: pisadas que suenen segun lo que se pisa. SINTETIZA (creacion propia, sin
#   descargas ni licencias) 4 variantes de un paso para 5 superficies: piedra (empedrado), baldosa (mosaico
#   del templo), madera (pisos de la hacienda), tierra (senderos de grava) y hierba (bosque/campo).
#   Cada paso = golpe de talon + apoyo de la punta (~70 ms despues). WAV 16-bit mono 44.1 kHz en
#   Saved/SynthAudio/Pisadas.  Ejecutar con el Python del motor (solo libreria estandar):
#   "C:/Users/Mi PC/Documents/UE_5.7/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I 545_synth_pisadas.py
import math, random, struct, wave, os
SR = 44100
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/SynthAudio/Pisadas"
os.makedirs(OUT, exist_ok=True)
TWO_PI = 2 * math.pi

def write_wav(name, buf, peak=0.8):
    # fundido de entrada/salida corto para evitar clics
    n = len(buf); f = int(0.003 * SR)
    for i in range(f):
        buf[i] *= i / f; buf[n - 1 - i] *= i / f
    m = max(1e-9, max(abs(x) for x in buf)); g = peak / m
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, x * g)) * 32767)) for x in buf))

def lp(buf, fc):
    a = 1 - math.exp(-TWO_PI * fc / SR); y = 0.0; o = []
    for x in buf:
        y += a * (x - y); o.append(y)
    return o
def hp(buf, fc):
    l = lp(buf, fc); return [x - y for x, y in zip(buf, l)]
def bp(buf, f1, f2):
    return lp(hp(buf, f1), f2)
def noise(n, rnd):
    return [rnd.uniform(-1, 1) for _ in range(n)]
def env_exp(n, tau, delay=0):
    return [0.0 if i < delay else math.exp(-(i - delay) / (tau * SR)) for i in range(n)]
def add(dst, src, at, gain=1.0):
    for i, v in enumerate(src):
        j = at + i
        if 0 <= j < len(dst): dst[j] += v * gain
def tono(n, f, tau, rnd, fase=None):
    ph = rnd.uniform(0, TWO_PI) if fase is None else fase
    return [math.sin(TWO_PI * f * i / SR + ph) * math.exp(-i / (tau * SR)) for i in range(n)]

def golpe_duro(rnd, brillo, cuerpo_f, grit, anillo=None):
    # golpe sobre superficie dura: chasquido + cuerpo filtrado + golpe grave + granitos
    n = int(0.16 * SR)
    nz = noise(n, rnd)
    click = [v * e for v, e in zip(bp(nz, 2500, brillo), env_exp(n, 0.004))]
    cuerpo = [v * e for v, e in zip(bp(nz, 400, 2600), env_exp(n, 0.022))]
    thump = tono(n, cuerpo_f * rnd.uniform(0.9, 1.1), 0.03, rnd)
    out = [0.0] * n
    add(out, click, 0, 0.9); add(out, cuerpo, 0, 0.7); add(out, thump, 0, 0.45)
    for _ in range(grit):
        at = int(rnd.uniform(0.002, 0.05) * SR); m = int(0.0015 * SR)
        g = [v * math.exp(-i / (0.0006 * SR)) for i, v in enumerate(bp(noise(m, rnd), 3000, 9000))]
        add(out, g, at, rnd.uniform(0.05, 0.18))
    if anillo:
        add(out, tono(n, anillo * rnd.uniform(0.97, 1.03), 0.035, rnd), 0, 0.12)
    return out

def golpe_madera(rnd):
    n = int(0.22 * SR)
    nz = noise(n, rnd)
    out = [0.0] * n
    add(out, [v * e for v, e in zip(bp(nz, 800, 5000), env_exp(n, 0.006))], 0, 0.6)
    for f, tau, g in ((105, 0.07, 0.9), (215, 0.05, 0.55), (480, 0.03, 0.35), (1150, 0.015, 0.15)):
        add(out, tono(n, f * rnd.uniform(0.94, 1.06), tau, rnd), 0, g)
    return lp(out, 3500)

def golpe_grava(rnd):
    n = int(0.24 * SR)
    out = [0.0] * n
    add(out, [v * e for v, e in zip(lp(noise(n, rnd), 300), env_exp(n, 0.03))], 0, 0.9)
    k = rnd.randint(140, 220)
    for _ in range(k):
        t = abs(rnd.gauss(0.045, 0.04)); at = int(t * SR); m = int(0.002 * SR)
        g = [v * math.exp(-i / (0.0007 * SR)) for i, v in enumerate(bp(noise(m, rnd), 1500, 7000))]
        add(out, g, at, rnd.uniform(0.04, 0.22) * math.exp(-t / 0.09))
    return out

def golpe_hierba(rnd):
    n = int(0.30 * SR)
    out = [0.0] * n
    sw = hp(noise(n, rnd), 1800)
    envs = [min(1.0, i / (0.025 * SR)) * math.exp(-max(0, i - 0.025 * SR) / (0.08 * SR)) for i in range(n)]
    add(out, [v * e for v, e in zip(sw, envs)], 0, 0.35)
    add(out, [v * e for v, e in zip(lp(noise(n, rnd), 200), env_exp(n, 0.035))], 0, 0.8)
    for _ in range(rnd.randint(40, 70)):
        t = abs(rnd.gauss(0.06, 0.05)); at = int(t * SR); m = int(0.004 * SR)
        g = [v * math.exp(-i / (0.0015 * SR)) for i, v in enumerate(bp(noise(m, rnd), 2500, 8000))]
        add(out, g, at, rnd.uniform(0.02, 0.08))
    return out

def paso(fn, rnd, separacion=0.07, punta=0.45):
    talon = fn(rnd); pt = fn(rnd)
    n = len(talon) + int(separacion * SR)
    out = [0.0] * n
    add(out, talon, 0, 1.0); add(out, pt, int(rnd.uniform(0.8, 1.2) * separacion * SR), punta)
    return out

SUP = {
    "Piedra":  lambda r: paso(lambda q: golpe_duro(q, 8000, 90, 6), r),
    "Baldosa": lambda r: paso(lambda q: golpe_duro(q, 10000, 120, 1, anillo=2900), r, 0.06, 0.5),
    "Madera":  lambda r: paso(golpe_madera, r, 0.075, 0.4),
    "Tierra":  lambda r: paso(golpe_grava, r, 0.08, 0.55),
    "Hierba":  lambda r: paso(golpe_hierba, r, 0.09, 0.5),
}
for nombre, fn in SUP.items():
    for v in range(1, 5):
        rnd = random.Random(hash(nombre) % 1000 + v * 17)
        write_wav("SW_Pisada_%s_%d" % (nombre, v), fn(rnd), 0.8)
        print("ok", nombre, v)
