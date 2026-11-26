# 552_synth_pisadas_v3_suave.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: v3 (la usuaria: "muy estruendosos algunos y muy sinteticos"): sobre la v2 se quita el retumbe grave
#   (pasa-altos 140 Hz, modos de madera mas cortos y suaves), se limita el pico (cresta <= 6) y se agrega una
#   pequena sala (reflexiones tempranas 7-23 ms) para que no suene seco/artificial. Base v2:
#   pisadas mas NATURALES, que no molesten en un recorrido largo y que no se
#   noten repetidas. Version 2 de 545 (creacion propia, sintesis, sin descargas):
#   - paso = talon (golpe sordo grave-medio) + rodado + punta suave; SIN chasquidos agudos (todo filtrado
#     por debajo de ~4-5 kHz), ataque de 2-4 ms (no instantaneo) y cola corta.
#   - textura de cada superficie sutil (madera hueca, granos de grava, roce de hierba, piedra seca).
#   - 8 variantes por superficie con parametros aleatorios (peso del paso, tiempos, tonos, textura).
#   - volumen igualado por RMS entre superficies (ninguna resalta), con limite de pico.
#   Salida: Saved/SynthAudio/Pisadas/SW_Pisada_<Sup>_1..8.wav (reemplaza los de 545).
#   Ejecutar: "C:/Users/Mi PC/Documents/UE_5.7/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I 549_synth_pisadas_v2_natural.py
import math, random, struct, wave, os
SR = 44100
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/SynthAudio/Pisadas"
os.makedirs(OUT, exist_ok=True)
TWO_PI = 2 * math.pi

def lp(buf, fc):
    a = 1 - math.exp(-TWO_PI * fc / SR); y = 0.0; o = []
    for x in buf:
        y += a * (x - y); o.append(y)
    return o
def lp2(buf, fc): return lp(lp(buf, fc), fc)
def hp(buf, fc):
    l = lp(buf, fc); return [x - y for x, y in zip(buf, l)]
def bp(buf, f1, f2): return lp2(hp(buf, f1), f2)
def noise(n, r): return [r.uniform(-1, 1) for _ in range(n)]
def env(n, ataque, tau, delay=0):
    o = []
    for i in range(n):
        t = (i - delay) / SR
        if t < 0: o.append(0.0)
        elif t < ataque: o.append(0.5 - 0.5 * math.cos(math.pi * t / ataque))
        else: o.append(math.exp(-(t - ataque) / tau))
    return o
def mul(a, b): return [x * y for x, y in zip(a, b)]
def add(dst, src, at, g=1.0):
    for i, v in enumerate(src):
        j = at + i
        if 0 <= j < len(dst): dst[j] += v * g
def modo(n, f, tau, r, ataque=0.002):
    ph = r.uniform(0, TWO_PI)
    e = env(n, ataque, tau)
    return [math.sin(TWO_PI * f * i / SR + ph) * e[i] for i in range(n)]

def impacto(r, sup, peso):
    """Un contacto (talon o punta). peso 0..1."""
    n = int(0.20 * SR)
    o = [0.0] * n
    # golpe sordo comun: ruido grave con ataque suave (la masa del cuerpo sobre el suelo)
    o_th = mul(lp2(noise(n, r), r.uniform(180, 260)), env(n, r.uniform(0.003, 0.005), r.uniform(0.018, 0.03)))
    add(o, o_th, 0, 1.0 * peso)
    if sup == "Piedra":
        add(o, mul(bp(noise(n, r), 500, r.uniform(2800, 3600)), env(n, 0.002, r.uniform(0.010, 0.016))), 0, 0.55 * peso)
        for _ in range(r.randint(2, 6)):  # algun granito de arena sobre la piedra
            m = int(0.004 * SR); at = int(r.uniform(0.004, 0.04) * SR)
            add(o, mul(bp(noise(m, r), 1500, 4500), env(m, 0.0005, 0.0012)), at, r.uniform(0.03, 0.08) * peso)
    elif sup == "Baldosa":
        add(o, mul(bp(noise(n, r), 700, r.uniform(3500, 4500)), env(n, 0.0015, r.uniform(0.008, 0.012))), 0, 0.6 * peso)
        add(o, modo(n, r.uniform(1700, 2100), 0.025, r), 0, 0.05 * peso)   # leve resonancia de la losa
    elif sup == "Madera":
        for f, tau, g in ((r.uniform(150, 190), 0.03, 0.30), (r.uniform(300, 380), 0.025, 0.30), (r.uniform(650, 820), 0.016, 0.16)):
            add(o, modo(n, f, tau, r, 0.003), 0, g * peso)
        add(o, mul(bp(noise(n, r), 400, 2200), env(n, 0.002, 0.012)), 0, 0.35 * peso)
    elif sup == "Tierra":
        add(o, mul(bp(noise(n, r), 300, 1800), env(n, 0.004, 0.03)), 0, 0.45 * peso)
        for _ in range(r.randint(60, 110)):  # crujido de grava
            t = abs(r.gauss(0.03, 0.03)); m = int(0.003 * SR)
            add(o, mul(bp(noise(m, r), 1200, 4200), env(m, 0.0006, 0.0011)), int(t * SR), r.uniform(0.02, 0.07) * math.exp(-t / 0.07) * peso)
    elif sup == "Hierba":
        sw = mul(bp(noise(n, r), 1200, 4500), env(n, r.uniform(0.018, 0.03), r.uniform(0.05, 0.08)))
        add(o, sw, 0, 0.22 * peso)
        add(o, mul(lp2(noise(n, r), 400), env(n, 0.006, 0.04)), 0, 0.35 * peso)
    return o

def paso(sup, r):
    n = int(0.42 * SR)
    o = [0.0] * n
    peso = r.uniform(0.85, 1.0)
    add(o, impacto(r, sup, peso), int(r.uniform(0.0, 0.004) * SR), 1.0)                    # talon
    dt = r.uniform(0.075, 0.115)
    add(o, impacto(r, sup, peso * r.uniform(0.45, 0.6)), int(dt * SR), 1.0)               # punta
    if sup in ("Tierra", "Hierba", "Piedra"):                                               # roce al despegar
        m = int(0.12 * SR)
        add(o, mul(bp(noise(m, r), 600, 3000), env(m, 0.03, 0.04)), int((dt + r.uniform(0.09, 0.14)) * SR), 0.05 * peso)
    o = hp(lp(o, 4800), 140)
    # sala pequena: reflexiones tempranas (patio / habitacion), aire natural
    for ms, g in ((7.3, 0.22), (11.9, 0.16), (17.4, 0.11), (23.1, 0.07)):
        d = int(ms * SR / 1000)
        refl = lp(o, 2500)
        add(o, refl[:len(o) - d], d, g * r.uniform(0.8, 1.2))
    return o

def escribir(nombre, buf, rms_obj=0.063, pico_max=0.9, cresta_max=6.0):
    # compresion suave de picos: limita el factor de cresta (golpes menos "estruendosos")
    rms0 = math.sqrt(sum(x * x for x in buf) / len(buf)) or 1e-9
    umbral = rms0 * cresta_max
    buf = [math.copysign(umbral * math.tanh(abs(x) / umbral), x) if abs(x) > 0.5 * umbral else x for x in buf]
    rms = math.sqrt(sum(x * x for x in buf) / len(buf)) or 1e-9
    g = rms_obj / rms
    pk = max(abs(x) for x in buf) * g
    if pk > pico_max: g *= pico_max / pk
    f = int(0.004 * SR); n = len(buf)
    for i in range(f):
        buf[n - 1 - i] *= i / f
    # recorta el silencio final
    fin = n
    while fin > SR // 10 and abs(buf[fin - 1] * g) < 0.0008: fin -= 1
    with wave.open(os.path.join(OUT, nombre + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, x * g)) * 32767)) for x in buf[:fin]))

# RMS objetivo por superficie: piedra/baldosa algo mas presentes, hierba mas suave (como en la realidad)
RMS = {"Piedra": 0.06, "Baldosa": 0.056, "Madera": 0.055, "Tierra": 0.06, "Hierba": 0.05}
for sup in ("Piedra", "Baldosa", "Madera", "Tierra", "Hierba"):
    for v in range(1, 9):
        r = random.Random(1000 * (["Piedra", "Baldosa", "Madera", "Tierra", "Hierba"].index(sup) + 1) + v * 31)
        escribir("SW_Pisada_%s_%d" % (sup, v), paso(sup, r), RMS[sup])
    print("ok", sup)
