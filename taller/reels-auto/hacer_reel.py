import subprocess, os, sys, math, wave, json
CFG = json.load(open(sys.argv[1]))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/truetype/google-fonts/"
AQUI = os.path.dirname(os.path.abspath(__file__))
BOLD, MED = os.path.join(AQUI, "titulo.ttf"), os.path.join(AQUI, "texto.ttf")
PALETAS = [((12, 52, 40), (22, 84, 62)), ((40, 22, 70), (70, 40, 110)), ((15, 40, 75), (30, 70, 120)), ((70, 25, 30), (110, 45, 50))]
VERDE, VERDE2 = PALETAS[CFG.get("paleta", 0) % len(PALETAS)]
CREMA, AMARILLO, BLANCO = (255, 246, 229), (245, 197, 66), (255, 255, 255)

def font(p, s): return ImageFont.truetype(p, s)
def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def fondo():
    g = np.linspace(0, 1, H)[:, None, None]
    a, b = np.array(VERDE2), np.array(VERDE)
    arr = (a * (1 - g) + b * g).repeat(W, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB")
FONDO = fondo()

def recortar(ruta):
    if ruta.lower().endswith(".png"): return Image.open(ruta).convert("RGBA")
    from rembg import remove, new_session
    return remove(Image.open(ruta).convert("RGB"), session=new_session("isnet-general-use")).convert("RGBA")
CAT = None
if CFG.get("foto_catalogo"):  # foto del catalogo ya sin textos, 1080x1920
    import cv2
    CAT = cv2.cvtColor(cv2.imread(CFG["foto_catalogo"]), cv2.COLOR_BGR2RGB)
    VELO = np.interp(np.arange(H), [0, 520, 800, 1300, 1600, H], [.72, .55, 0, 0, .7, .85])[:, None, None]
_o = recortar(CFG["foto"]) if CAT is None and CFG.get("foto") else Image.new("RGBA", (10, 20), (0, 0, 0, 255))
def catalogo(im, dy, z):
    M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, dy + 850 * (1 - z)]])
    a = cv2.warpAffine(CAT, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = (a * (1 - VELO)).astype(np.uint8)
    im.paste(Image.fromarray(a).convert("RGBA"), (0, 0))
_a = _o.getchannel("A").point(lambda v: 0 if v < 40 else v)
_o.putalpha(_a)
FRASCO = _o.crop(_a.getbbox())
FRASCO = FRASCO.resize((int(FRASCO.width * 1150 / FRASCO.height), 1150), Image.LANCZOS)

def frasco_en(im, cx, top, escala=1.0, angulo=0.0, alpha=1.0, brillo=None):
    fr = FRASCO.resize((int(FRASCO.width * escala), int(FRASCO.height * escala)), Image.LANCZOS)
    if brillo is not None:
        w, h = fr.size
        banda = Image.new("L", (w, h), 0); d = ImageDraw.Draw(banda)
        x = int(-w * 0.6 + brillo * w * 2.2)
        d.polygon([(x, 0), (x + w * 0.25, 0), (x + w * 0.25 - h * 0.35, h), (x - h * 0.35, h)], fill=110)
        banda = banda.filter(ImageFilter.GaussianBlur(25))
        blanco = Image.new("RGBA", (w, h), (255, 255, 255, 0))
        m = Image.fromarray((np.array(banda, dtype=np.uint16) * np.array(fr.getchannel("A"), dtype=np.uint16) // 255).astype(np.uint8))
        blanco.putalpha(m); fr = Image.alpha_composite(fr, blanco)
    if angulo: fr = fr.rotate(angulo, resample=Image.BICUBIC, expand=True)
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sombra)
    sw = fr.width * 0.75; by = top + fr.height - 20
    ds.ellipse((cx - sw / 2, by - 30, cx + sw / 2, by + 30), fill=(0, 0, 0, int(140 * alpha)))
    sombra = sombra.filter(ImageFilter.GaussianBlur(22))
    im.alpha_composite(sombra)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); capa.paste(fr, (int(cx - fr.width / 2), int(top)), fr)
    if alpha < 1: capa.putalpha(capa.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(capa)

def texto_centrado(d, y, txt, f, color, sombra=True):
    for linea in txt.split("\n"):
        w = d.textlength(linea, font=f)
        x = (W - w) / 2
        if sombra: d.text((x + 4, y + 5), linea, font=f, fill=(0, 0, 0))
        d.text((x, y), linea, font=f, fill=color)
        y += f.size * 1.18
    return y

def ajustar(txt, f):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    while f.size > 30 and max(d.textlength(l, font=f) for l in txt.split("\n")) > W - 110:
        f = ImageFont.truetype(f.path, f.size - 4)
    return f

def pegar_texto(base, y, txt, f, color, alpha=1.0, dy=0, escala=1.0):
    f = ajustar(txt, f)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    texto_centrado(d, y + dy, txt, f, color)
    if escala != 1.0:
        capa = capa.resize((int(W * escala), int(H * escala)), Image.LANCZOS)
        cx, cy = (capa.width - W) // 2, int((y + 120) * escala - (y + 120))
        capa = capa.crop((cx, cy, cx + W, cy + H))
    if alpha < 1: capa.putalpha(capa.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(capa)

def escena(nombre, dur, dibujar):
    n = int(round(dur * FPS))
    tmp = f"{nombre}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "18", "-pix_fmt", "yuv420p", "-f", "mp4", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        im = FONDO.copy().convert("RGBA")
        dibujar(im, t, dur)
        if t < 0.2: im = Image.blend(Image.new("RGBA", (W, H), (*VERDE, 255)), im, t / 0.2)
        p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"{nombre}.mp4")
    else: sys.exit("fallo " + nombre)

def cuadro(x0, x1, y, h, alpha=1):
    pass

# Escena 1: gancho
def e1(im, t, dur):
    s = 1.0 + 0.25 * (1 - ease(t / 0.35))
    if CAT is not None:
        catalogo(im, 190, 1.0 + 0.05 * t / dur)
        return pegar_texto(im, 130, CFG["gancho"], font(BOLD, 118), CREMA, escala=s)
    pegar_texto(im, 230, CFG["gancho"], font(BOLD, 132), CREMA, escala=s)
    frasco_en(im, W / 2, 770 + 10 * math.sin(t * 2.2), escala=0.75 + 0.05 * t / dur)

# Escena 2: problema
def e2(im, t, dur):
    pegar_texto(im, 560, CFG["problema"], font(BOLD, 92), CREMA, alpha=ease(t / 0.4), dy=40 * (1 - ease(t / 0.4)))
    if t > 1.1:
        a = ease((t - 1.1) / 0.4)
        pegar_texto(im, 900, CFG["puente"], font(MED, 66), BLANCO, alpha=a)
        pegar_texto(im, 1080, CFG["clave"], font(BOLD, 96), AMARILLO, alpha=a, dy=30 * (1 - a))

# Escena 3: producto
def e3(im, t, dur):
    a = ease(t / 0.6)
    flota = 12 * math.sin(t * 2.2)
    if CAT is not None: catalogo(im, 90, 1.06 + 0.08 * t / dur)
    else: frasco_en(im, W / 2, 470 + 260 * (1 - a) + flota, escala=0.9 + 0.06 * t / dur, angulo=6 * (1 - a), alpha=a, brillo=max(0, (t - 0.8) / 1.6))
    pegar_texto(im, 170, CFG["nombre"], font(BOLD, 100), CREMA, alpha=a)
    if t > 1.2:
        pegar_texto(im, 1560 if CAT is not None else 1650, CFG["dosis"], font(MED, 60), AMARILLO, alpha=ease((t - 1.2) / 0.4))

# Escena 4: beneficios
LINEAS = [tuple(x) for x in CFG.get("beneficios", [])]
def e4(im, t, dur):
    pegar_texto(im, 300, CFG.get("titulo4", "Lo que hace\npor ti"), font(BOLD, 104), CREMA, alpha=ease(t / 0.4))
    for k, (a1, a2) in enumerate(LINEAS):
        t0 = 0.6 + k * 0.7
        if t < t0: continue
        a = ease((t - t0) / 0.4)
        y = 700 + k * 300
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
        x = 150 + int(-60 * (1 - a))
        d.ellipse((x, y + 10, x + 90, y + 100), fill=AMARILLO)
        d.line((x + 22, y + 56, x + 40, y + 76, x + 70, y + 36), fill=VERDE, width=12, joint="curve")
        fa = font(BOLD, 70)
        while d.textlength(a1, font=fa) > W - x - 170: fa = font(BOLD, fa.size - 4)
        d.text((x + 130, y - 4), a1, font=fa, fill=CREMA)
        fb = font(MED, 54)
        while d.textlength(a2, font=fb) > W - x - 170: fb = font(MED, fb.size - 3)
        d.text((x + 130, y + 90), a2, font=fb, fill=BLANCO)
        capa.putalpha(capa.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(capa)

# Escena 5: cierre
def e5(im, t, dur):
    a = ease(t / 0.4)
    if CAT is not None:
        ry0, ry1, rx0, rx1 = CFG.get("recorte_cierre", [395, 1320, 200, 880])
        c = Image.fromarray(CAT[ry0:ry1, rx0:rx1]).resize((397, 540), Image.LANCZOS)
        m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 396, 539), 44, fill=int(255 * a)); im.paste(c, (int(W / 2 - 198), 150), m)
    else: frasco_en(im, W / 2, 160 + 8 * math.sin(t * 2.2), escala=0.42, alpha=a)
    pegar_texto(im, 720, "Pídelo por\nWhatsApp", font(BOLD, 120), CREMA, alpha=a, dy=40 * (1 - a))
    if t > 0.8:
        b = ease((t - 0.8) / 0.4)
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
        d.rounded_rectangle((140, 1060, W - 140, 1240), 90, fill=AMARILLO)
        f = font(BOLD, 66); txt = "Pagas al recibir"
        d.text(((W - d.textlength(txt, font=f)) / 2, 1105), txt, font=f, fill=VERDE)
        capa.putalpha(capa.getchannel("A").point(lambda v: int(v * b)))
        im.alpha_composite(capa)
    if t > 1.5:
        c = ease((t - 1.5) / 0.4)
        pegar_texto(im, 1330, ("WhatsApp " + CFG["whatsapp"]) if CFG.get("whatsapp") else "Escríbeme por mensaje", font(BOLD, 66), BLANCO, alpha=c)
        if CFG.get("invima"): pegar_texto(im, 1700, CFG["invima"], font(MED, 40), CREMA, alpha=c * 0.8)

ESCENAS = [("s1", 2.4, e1), ("s2", 3.6, e2), ("s3", 3.6, e3), ("s4", 3.4, e4), ("s5", 3.5, e5)]

# Reel solo de salud: CFG["escenas"] = [{dibujo: png transparente, titulo, texto}], sin producto ni precio
def escena_salud(e, primera):
    dib = Image.open(e["dibujo"]).convert("RGBA")
    def f(im, t, dur):
        a = ease(t / 0.45); z = 1.15 * (0.9 + 0.1 * a) * (1 + 0.04 * t / dur)
        d = dib.resize((int(dib.width * z), int(dib.height * z)), Image.LANCZOS)
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        capa.paste(d, (int(W / 2 - d.width / 2), int(610 - d.height / 2 + 12 * math.sin(t * 2))), d)
        if a < 1: capa.putalpha(capa.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(capa)
        pegar_texto(im, 1000, e["titulo"], font(BOLD, 124 if primera else 112), CREMA, alpha=a, dy=40 * (1 - a))
        if t > 0.7:
            b = ease((t - 0.7) / 0.4)
            pegar_texto(im, 1000 + 146 * (e["titulo"].count("\n") + 1) + 30, e["texto"], font(MED, 66), AMARILLO, alpha=b)
    return f
if CFG.get("escenas"):
    ESCENAS = [(f"s{i+1}", 3.5, escena_salud(e, i == 0)) for i, e in enumerate(CFG["escenas"])]

def hacer_voz():
    """Una frase por escena; cada escena dura lo que dura su frase."""
    global ESCENAS
    from kokoro_onnx import Kokoro
    base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
    for f in ("kokoro-v1.0.int8.onnx", "voices-v1.0.bin"):
        if not os.path.exists(f): subprocess.run(["curl", "-fsSL", "-o", f, base + f], check=True)
    k = Kokoro("kokoro-v1.0.int8.onnx", "voices-v1.0.bin")
    pista, nuevas = [], []
    assert len(CFG["voz"]) == len(ESCENAS), "voz: una frase por escena"
    for (n, d, fn), frase in zip(ESCENAS, CFG["voz"]):
        a, sr = k.create(frase, voice=CFG.get("locutor", "ef_dora"), speed=CFG.get("velocidad", 1.0), lang="es-419")
        dur = math.ceil((max(len(a) / sr + 0.4, 2.0)) * 30) / 30
        b = np.zeros(int(round(dur * sr)), np.float32); b[int(.1*sr):int(.1*sr)+len(a)] = a[:len(b)-int(.1*sr)]
        pista.append(b); nuevas.append((n, dur, fn))
    y = np.concatenate(pista); y = (y / np.abs(y).max() * 0.9 * 32767).astype(np.int16)
    with wave.open("voz.wav", "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())
    ESCENAS = nuevas

def musica(dur, archivo="musica.wav", sr=44100):
    t = np.arange(int(dur * sr)) / sr
    acordes = [[220.0, 277.18, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [196.0, 246.94, 329.63]]
    y = np.zeros_like(t)
    seg = 2.0
    for i, ac in enumerate(acordes * 12):
        s, e = i * seg, (i + 1) * seg
        m = (t >= s) & (t < e + 0.5)
        tt = t[m] - s
        env = np.minimum(1, tt / 0.3) * np.exp(-np.maximum(0, tt - seg) * 6)
        for f0 in ac: y[m] += 0.08 * env * np.sin(2 * np.pi * f0 * tt) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.5 * tt))
    for k in np.arange(0, dur, 0.5):  # pulso suave
        m = (t >= k) & (t < k + 0.15); tt = t[m] - k
        y[m] += 0.12 * np.exp(-tt * 30) * np.sin(2 * np.pi * 60 * tt)
    y *= np.minimum(1, t / 0.5) * np.minimum(1, (dur - t) / 1.0)
    y = (y / np.max(np.abs(y)) * 0.6 * 32767).astype(np.int16)
    with wave.open(archivo, "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())

# Efectos de sonido: (escena, segundo, sonido, volumen, instante del golpe dentro del sonido).
# Los momentos copian los de e1..e5: si cambia una animación, cambiar aquí también.
def efectos(dur, archivo="efectos.wav", sr=44100):
    ev = [("s1", .18, "golpe", .50, .18), ("s2", 0, "paso1", .45, .11), ("s2", 1.15, "burbuja", .50, .02),
          ("s3", 0, "paso2", .50, .26), ("s3", 1.2, "brillo", .28, .36), ("s4", 0, "paso1", .45, .11)]
    ev += [("s4", .65 + .7 * k, "burbuja2", .45, 0) for k in range(len(LINEAS))]
    ev += [("s5", 0, "paso2", .45, .26), ("s5", .85, "burbuja", .50, .02), ("s5", 1.55, "aviso", .22, 0)]
    if CFG.get("escenas"):
        ev = []
        for n, _, _ in ESCENAS: ev += [(n, 0, "paso1", .45, .11), (n, .75, "burbuja", .45, .02)]
    ini, x = {}, 0
    for n, d, _ in ESCENAS: ini[n] = x; x += d
    y = np.zeros(int(dur * sr) + sr * 3, np.float32)
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sonidos")
    for esc, seg, nombre, vol, pico in ev:
        with wave.open(os.path.join(carpeta, nombre + ".wav")) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32767
        i = max(0, int((ini[esc] + seg - pico) * sr)); y[i:i + len(a)] += a * vol
    y = (np.clip(y[:int(dur * sr)], -1, 1) * 32767).astype(np.int16)
    with wave.open(archivo, "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "muestras":
        for nombre, dur, fn in ESCENAS:
            im = FONDO.copy().convert("RGBA"); fn(im, dur - 0.1, dur)
            im.convert("RGB").resize((360, 640)).save(f"muestra_{nombre}.jpg", quality=85)
        sys.exit()
    if CFG.get("voz"): hacer_voz()
    for nombre, dur, fn in ESCENAS: escena(nombre, dur, fn)
    with open("lista.txt", "w") as f:
        for nombre, _, _ in ESCENAS: f.write(f"file '{nombre}.mp4'\n")
    total = sum(d for _, d, _ in ESCENAS)
    musica(total)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "lista.txt", "-c", "copy", "video.mp4"], check=True)
    voz, fx = bool(CFG.get("voz")), CFG.get("efectos", True)
    if fx: efectos(total)
    pistas = [("musica.wav", 0.13 if voz else 0.6)] + ([("voz.wav", 1)] if voz else []) + ([("efectos.wav", 0.45 if voz else 0.8)] if fx else [])
    filtro = "".join(f"[{i}:a]aresample=44100,volume={v}[p{i}];" for i, (_, v) in enumerate(pistas, 1))
    filtro += "".join(f"[p{i}]" for i in range(1, len(pistas) + 1)) + f"amix=inputs={len(pistas)}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "video.mp4"] + [x for f, _ in pistas for x in ("-i", f)] + [
        "-filter_complex", filtro, "-map", "0:v", "-map", "[a]", "-ar", "44100",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", CFG["salida"]], check=True)
    print("ok", total)
