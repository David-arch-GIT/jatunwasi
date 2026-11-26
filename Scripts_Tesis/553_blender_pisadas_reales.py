# 553_blender_pisadas_reales.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-25
# Proposito: la usuaria pidio pisadas NATURALES (las sintetizadas sonaban "estruendosas y sinteticas") y
#   autorizo descargar grabaciones reales CC0: Kenney "Impact Sounds" 1.0 (kenney.nl, CC0 dominio publico,
#   Saved/Descargas_CC0/kenney_impact). Convierte con el modulo de audio de Blender (aud) los footstep_*.ogg
#   a WAV 16-bit mono 44.1 kHz, recorta silencios, suaviza picos (cresta <= 7), iguala el nivel por RMS
#   (~ -24 dBFS; hierba 2 dB mas suave) y asigna superficies:
#     Piedra = concrete | Baldosa = concrete con tono +7 % (losa mas dura) | Madera = wood
#     Hierba = grass | Tierra (arena / grava del claustro) = snow (crujido granulado)
#   Salida: Saved/AudioCC0/Pisadas/SW_Pisada_<Sup>_1..5.wav
#   Ejecutar: blender.exe -b --factory-startup --python 553_blender_pisadas_reales.py
import aud, numpy as np, wave, os, glob
SRC = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/Descargas_CC0/kenney_impact/extraido/Audio"
OUT = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/AudioCC0/Pisadas"
os.makedirs(OUT, exist_ok=True)
SR = 44100
MAPA = {"Piedra": ("concrete", 1.0, 0.063), "Baldosa": ("concrete", 1.07, 0.060), "Madera": ("wood", 1.0, 0.063),
        "Hierba": ("grass", 1.0, 0.050), "Tierra": ("snow", 1.0, 0.060)}
def procesar(path, pitch, rms_obj):
    s = aud.Sound(path)
    if abs(pitch - 1.0) > 1e-3:
        s = s.pitch(pitch)
    s = s.resample(SR, False)
    d = np.asarray(s.data(), dtype=np.float64)
    if d.ndim == 2:
        d = d.mean(axis=1)
    # recorte de silencios (umbral relativo)
    a = np.abs(d); th = max(1e-4, a.max() * 0.02)
    idx = np.where(a > th)[0]
    if len(idx):
        ini = max(0, idx[0] - int(0.004 * SR)); fin = min(len(d), idx[-1] + int(0.06 * SR))
        d = d[ini:fin]
    # suavizado de picos (cresta <= 7) y nivel por RMS
    rms = np.sqrt(np.mean(d * d)) or 1e-9
    u = rms * 7.0
    d = np.where(np.abs(d) > 0.5 * u, np.sign(d) * u * np.tanh(np.abs(d) / u), d)
    rms = np.sqrt(np.mean(d * d)) or 1e-9
    d = d * (rms_obj / rms)
    pk = np.abs(d).max()
    if pk > 0.9: d *= 0.9 / pk
    f = int(0.003 * SR); d[:f] *= np.linspace(0, 1, f); d[-f:] *= np.linspace(1, 0, f)
    return d
info = []
for sup, (src, pitch, rms_obj) in MAPA.items():
    fs = sorted(glob.glob(os.path.join(SRC, "footstep_%s_*.ogg" % src)))
    for i, f in enumerate(fs, 1):
        d = procesar(f, pitch, rms_obj)
        out = os.path.join(OUT, "SW_Pisada_%s_%d.wav" % (sup, i))
        with wave.open(out, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(d, -1, 1) * 32767).astype("<i2").tobytes())
        info.append("%s_%d <- %s  %.2fs  pico=%.1f dB" % (sup, i, os.path.basename(f), len(d) / SR, 20 * np.log10(np.abs(d).max() + 1e-9)))
open(os.path.join(OUT, "_informe.txt"), "w").write("\n".join(info))
print("\n".join(info))
