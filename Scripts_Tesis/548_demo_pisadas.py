# 548_demo_pisadas.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: muestra para que la usuaria escuche las pisadas (545; desde 549 la v2 natural): 8 pasos por superficie (piedra,
#   baldosa, madera, tierra, hierba) con 1 s de silencio entre superficies. Saved/SynthAudio/Pisadas/DEMO_pisadas.wav
#   Ejecutar con el Python del motor: python.exe -I 548_demo_pisadas.py
import wave, struct, os
D = globals().get("CARPETA", r"C:/UnrealProjects/JatunWasiNawpakay/Saved/SynthAudio/Pisadas")  # 553: Saved/AudioCC0/Pisadas
import sys
if len(sys.argv) > 1: D = sys.argv[1]
NV = int(sys.argv[2]) if len(sys.argv) > 2 else 8
SR = 44100
out = []
def leer(n):
    with wave.open(os.path.join(D, n), "rb") as w:
        b = w.readframes(w.getnframes())
    return list(struct.unpack("<%dh" % (len(b) // 2), b))
for sup in ("Piedra", "Baldosa", "Madera", "Tierra", "Hierba"):
    for k in range(NV):
        s = leer("SW_Pisada_%s_%d.wav" % (sup, k % NV + 1))
        out += [int(v * 0.8) for v in s] + [0] * int(0.48 * SR - len(s) if len(s) < 0.48 * SR else 0)
    out += [0] * SR
with wave.open(os.path.join(D, "DEMO_pisadas.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(struct.pack("<%dh" % len(out), *out))
print("ok", round(len(out) / SR, 1), "s")
