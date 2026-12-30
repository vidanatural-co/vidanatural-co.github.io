"""Reel vertical con clips de gente real y letras palabra por palabra (estilo aprobado por Jairo, 30-dic-2026).
Uso: python3 reel_clips.py config.json salida.mp4
config: {"texto": "guion", "voz": "voz.mp3", "palabras": "palabras.json", "fuente": "Poppins-ExtraBold.ttf",
 "escenas": [{"desde": 0, "clip": "a.mp4", "inicio": 2, "centro": 0.42, "luz": 1.0}, ...],
 "grupos": [[0,2],[2,4],...]}
palabras.json: [[palabra, inicio, fin], ...] de faster-whisper (word_timestamps=True). Debe traer el mismo numero de palabras que el texto.
"desde" y "grupos" usan el numero de palabra, contando desde 0. "centro" (0 a 1) dice que parte del clip horizontal se conserva.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
import shutil
FF = shutil.which("ffmpeg")
if not FF:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
ESP = 26

def correr(args):
    r = subprocess.run([FF, "-y", "-v", "error", *args], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-800:])

def letras(T, a, b, activa, F, ruta):
    im = Image.new("RGBA", (1080, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ancho = lambda l: sum(d.textlength(T[i], font=F) for i in l) + ESP * (len(l) - 1)
    lineas = [list(range(a, b))]
    if ancho(lineas[0]) > 940 and b - a > 1:
        l = lineas[0]; k = min(range(1, len(l)), key=lambda k: max(ancho(l[:k]), ancho(l[k:]))); lineas = [l[:k], l[k:]]
    y = 150 - 65 * len(lineas)
    for l in lineas:
        x = (1080 - ancho(l)) / 2
        for i in l:
            d.text((x, y), T[i], font=F, fill="#FFD43B" if i == activa else "white", stroke_width=9, stroke_fill="black")
            x += d.textlength(T[i], font=F) + ESP
        y += 130
    im.save(ruta)

def main(cfg, salida):
    c = json.load(open(cfg)); T = c["texto"].split(); w = json.load(open(c["palabras"])); n = len(T)
    if len(w) != n: sys.exit(f"El guion tiene {n} palabras y la voz {len(w)}: corregir antes de armar")
    if [i for a, b in c["grupos"] for i in range(a, b)] != list(range(n)): sys.exit("Los grupos no cubren todas las palabras en orden")
    F = ImageFont.truetype(c["fuente"], 100); D = w[-1][2] + 0.7; st = [0] + [x[1] for x in w[1:]]
    o = tempfile.mkdtemp(); segs = []; E = c["escenas"]
    for k, e in enumerate(E):
        f0 = round(st[e["desde"]] * 30); f1 = round((st[E[k + 1]["desde"]] if k + 1 < len(E) else D) * 30); nf = f1 - f0
        m = f"if(gt(n,0),min(n,{nf}),0)"; z = f"1.001+0.06*{m}/{nf}" if k % 2 == 0 else f"1.061-0.06*{m}/{nf}"; p = f"{o}/s{k}.mp4"
        vf = (f"fps=30,eq=gamma={e.get('luz', 1.0)},crop='min(iw,ih*9/16)':ih:'min(max(iw*{e['centro']}-ow/2,0),iw-ow)':0,"
              f"scale=w='2*trunc(1080*({z})/2)':h='2*trunc(1920*({z})/2)':eval=frame,crop=1080:1920,setsar=1")
        correr(["-ss", str(e["inicio"]), "-i", e["clip"], "-an", "-vf", vf, "-frames:v", str(nf), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", p])
        segs.append(f"file '{p}'")
    open(o + "/v.txt", "w").write("\n".join(segs)); L = []
    for a, b in c["grupos"]:
        for i in range(a, b):
            p = f"{o}/c{i}.png"; letras(T, a, b, i, F, p); L += [f"file '{p}'", f"duration {(st[i + 1] if i + 1 < n else D) - st[i]:.3f}"]
    L.append(L[-2]); open(o + "/c.txt", "w").write("\n".join(L))
    correr(["-f", "concat", "-safe", "0", "-i", o + "/v.txt", "-f", "concat", "-safe", "0", "-i", o + "/c.txt", "-i", c["voz"],
            "-filter_complex", "[1:v]fps=30,format=rgba[c];[0:v][c]overlay=0:1130:eof_action=repeat[v];[2:a]loudnorm=I=-15:TP=-1.5,apad[a]",
            "-map", "[v]", "-map", "[a]", "-t", f"{D:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "25", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-movflags", "+faststart", salida])
    shutil.rmtree(o)

if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
