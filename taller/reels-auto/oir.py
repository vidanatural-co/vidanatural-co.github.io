"""Pasa a texto la voz de un reel, para comparar lo que se entiende con el guion.
Uso: python3 oir.py reel1.mp4 [reel2.mp4 ...]     Requisitos: pip install sherpa-onnx numpy, ffmpeg.
Gratis, corre local (Whisper small). La primera vez baja unos 600 MB a ~/.oir; no subirlos al repo."""
import os, subprocess, sys
import numpy as np, sherpa_onnx
B = os.path.expanduser("~/.oir"); D = B + "/sherpa-onnx-whisper-small/small-"
if not os.path.exists(D + "tokens.txt"):
    os.makedirs(B, exist_ok=True)
    u = "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2"
    subprocess.run(["curl", "-fsSL", "-o", B + "/m.tar.bz2", u], check=True)
    subprocess.run(["tar", "xf", B + "/m.tar.bz2", "-C", B], check=True); os.remove(B + "/m.tar.bz2")
r = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D + "encoder.int8.onnx", decoder=D + "decoder.int8.onnx", tokens=D + "tokens.txt", language="es", task="transcribe", num_threads=2)
for f in sys.argv[1:]:
    a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    o = []
    for i in range(0, len(a), 16000 * 28):
        s = r.create_stream(); s.accept_waveform(16000, a[i:i + 16000 * 28]); r.decode_stream(s); o.append(s.result.text.strip())
    print(os.path.basename(f), "=>", " | ".join(o), "\n")
