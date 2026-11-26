# 560_musica_creditos.py
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2)
# Fecha: 2026-11-26
# Proposito: musica del cierre (album de recuerdos + creditos): la pista de la usuaria "Hacienda Que
#   Recuerda.wav" (Content/JWN/Audio/Ambient, 80 MB, nunca usada) -> version liviana para Quest:
#   mono, 32 kHz, 16-bit, primeros ~150 s con fundido de entrada 2 s y de salida 6 s.
#   Salida: Saved/AudioCC0/Musica/SW_Musica_Creditos.wav. Solo libreria estandar.
#   Ejecutar: "C:/Users/Mi PC/Documents/UE_5.7/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I 560_musica_creditos.py
import wave, struct, os, sys, array, math
SRC = r"C:/UnrealProjects/JatunWasiNawpakay/Content/JWN/Audio/Ambient/Hacienda Que Recuerda.wav"
OUTD = r"C:/UnrealProjects/JatunWasiNawpakay/Saved/AudioCC0/Musica"; os.makedirs(OUTD, exist_ok=True)
OUT = OUTD + "/SW_Musica_Creditos.wav"
DUR = 150.0; SR_OUT = 32000
with open(SRC, "rb") as f:
    data = f.read()
# parser RIFF propio (soporta PCM 16/24 y float32)
assert data[:4] == b"RIFF" and data[8:12] == b"WAVE"
pos = 12; fmt = None; pcm = None
while pos < len(data):
    cid = data[pos:pos + 4]; sz = struct.unpack("<I", data[pos + 4:pos + 8])[0]; body = data[pos + 8:pos + 8 + sz]
    if cid == b"fmt ": fmt = struct.unpack("<HHIIHH", body[:16])
    elif cid == b"data": pcm = body
    pos += 8 + sz + (sz & 1)
tag, ch, sr, _, align, bits = fmt
print("origen:", tag, ch, sr, bits, "dur", round(len(pcm) / align / sr, 1))
n_in = min(len(pcm) // align, int(DUR * sr))
def muestra(i, c):
    o = i * align + c * (bits // 8)
    if tag == 3: return struct.unpack_from("<f", pcm, o)[0]
    if bits == 16: return struct.unpack_from("<h", pcm, o)[0] / 32768.0
    if bits == 24:
        b = pcm[o:o + 3]; v = b[0] | (b[1] << 8) | (b[2] << 16)
        if v & 0x800000: v -= 1 << 24
        return v / 8388608.0
    if bits == 32: return struct.unpack_from("<i", pcm, o)[0] / 2147483648.0
    raise SystemExit("formato no soportado")
paso = sr / SR_OUT; n_out = int(n_in / paso)
out = array.array("h"); pico = 0.0; vals = []
for k in range(n_out):
    i = int(k * paso)
    v = sum(muestra(i, c) for c in range(ch)) / ch
    vals.append(v); pico = max(pico, abs(v))
g = 0.85 / pico if pico > 0 else 1.0
fi = int(2 * SR_OUT); fo = int(6 * SR_OUT)
for k, v in enumerate(vals):
    e = 1.0
    if k < fi: e = k / fi
    if k > n_out - fo: e = max(0.0, (n_out - k) / fo)
    out.append(int(max(-1, min(1, v * g * e)) * 32767))
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_OUT); w.writeframes(out.tobytes())
print("ok", OUT, round(n_out / SR_OUT, 1), "s", round(os.path.getsize(OUT) / 1e6, 1), "MB")
