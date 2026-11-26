# 550_medir_pisadas.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: medir objetivamente las pisadas v1 (545) y v2 (549): nivel RMS (dBFS), pico, factor de cresta
#   (que tan "chasqueante" es el golpe) y brillo (% de energia por encima de ~3 kHz, aprox. por diferencias).
import wave, struct, math, os, glob
D = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/SynthAudio/Pisadas"
def medir(f):
    with wave.open(f, "rb") as w:
        sr = w.getframerate(); b = w.readframes(w.getnframes())
    x = [v / 32768 for v in struct.unpack("<%dh" % (len(b) // 2), b)]
    rms = math.sqrt(sum(v * v for v in x) / len(x)); pk = max(abs(v) for v in x)
    # brillo: energia de la segunda diferencia (enfatiza agudos) relativa
    d2 = [x[i + 1] - 2 * x[i] + x[i - 1] for i in range(1, len(x) - 1)]
    br = math.sqrt(sum(v * v for v in d2) / len(d2)) / (rms or 1e-9)
    return 20 * math.log10(rms + 1e-12), 20 * math.log10(pk + 1e-12), pk / (rms or 1e-9), br, len(x) / sr
for ver, carpeta in (("v1", D + "/v1_545"), ("v2", D)):
    for sup in ("Piedra", "Baldosa", "Madera", "Tierra", "Hierba"):
        fs = sorted(glob.glob(carpeta + "/SW_Pisada_%s_*.wav" % sup))
        m = [medir(f) for f in fs]
        if not m: continue
        avg = [sum(c) / len(c) for c in zip(*m)]
        print("%s %-8s n=%d  rms=%5.1f dB  pico=%5.1f dB  cresta=%4.1f  brillo=%5.3f  dur=%.2fs" % (ver, sup, len(m), avg[0], avg[1], avg[2], avg[3], avg[4]))
