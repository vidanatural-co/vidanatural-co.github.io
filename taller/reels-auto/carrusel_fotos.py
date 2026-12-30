"""Carrusel 1080x1350 con fotos reales de fondo (estilo usado desde el 30-dic-2026).
Uso: python3 carrusel_fotos.py config.json carpeta_salida
config: {"fuentes": "carpeta con Poppins-ExtraBold.ttf, Poppins-SemiBold.ttf y Poppins-Medium.ttf",
 "portada": {"foto": "a.jpg", "centro": [0.5, 0.45], "titulo": "Tres lineas\\ncomo maximo", "pie": "Desliza y busca la tuya"},
 "laminas": [{"foto": "b.jpg", "centro": [0.5, 0.5], "acerca": 1.0, "titulo": "Dos lineas\\nmaximo", "texto": "Dos lineas\\nmaximo"}, ...],
 "cierre": {"foto": "z.jpg", "centro": [0.5, 0.45], "titulo": "...", "texto": "...", "medico": "...", "fuente": "..."}}
Partir los renglones a mano con \\n. Si una linea no cabe, el programa se detiene y dice cual.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
NAVY, CORAL, AMAR, CLARO = (20, 24, 46), (255, 90, 60), (255, 204, 64), (235, 238, 248)
W, H = 1080, 1350

def main(cfg, sal):
    c = json.load(open(cfg)); os.makedirs(sal, exist_ok=True)
    f = lambda w, s: ImageFont.truetype(os.path.join(c["fuentes"], f"Poppins-{w}.ttf"), s)
    def foto(e, h=H):
        i = Image.open(e["foto"]).convert("RGB"); s = max(W / i.width, h / i.height) * e.get("acerca", 1.0)
        j = i.resize((round(i.width * s), round(i.height * s)), Image.LANCZOS); cx, cy = e.get("centro", [0.5, 0.5])
        x = min(max(round(j.width * cx - W / 2), 0), j.width - W); y = min(max(round(j.height * cy - h / 2), 0), j.height - h)
        return j.crop((x, y, x + W, y + h))
    def sombra(b, y0, y1):
        m = Image.new("L", (1, H)); m.putdata([int(247 * min(1, max(0, (y - y0) / (y1 - y0))) ** 0.9) for y in range(H)])
        return Image.composite(Image.new("RGB", b.size, NAVY), b, m.resize(b.size))
    def txt(d, x, y, s, fu, col, alto):
        for l in s.split("\n"):
            if x + d.textlength(l, font=fu) > W - 40: sys.exit(f"No cabe: {l!r}")
            d.text((x, y), l, font=fu, fill=col); y += alto
        return y
    p = c["portada"]; b = sombra(foto(p), 560, 1020); d = ImageDraw.Draw(b)
    txt(d, 72, 1208 - 116 * (p["titulo"].count("\n") + 1), p["titulo"], f("ExtraBold", 108), "white", 116)
    fu = f("SemiBold", 40); d.text((74, 1250), p["pie"], font=fu, fill=AMAR); x = 98 + d.textlength(p["pie"], font=fu)
    d.line((x, 1280, x + 60, 1280), fill=AMAR, width=6); d.line((x + 40, 1262, x + 60, 1280, x + 40, 1298), fill=AMAR, width=6)
    b.save(f"{sal}/1.jpg", quality=90)
    for k, e in enumerate(c["laminas"], 1):
        b = sombra(foto(e), 640, 1000); d = ImageDraw.Draw(b)
        d.ellipse((64, 64, 204, 204), fill=CORAL); d.text((134, 137), str(k), font=f("ExtraBold", 92), fill="white", anchor="mm")
        txt(d, 72, 1130 - 98 * (e["titulo"].count("\n") + 1), e["titulo"], f("ExtraBold", 92), "white", 98)
        txt(d, 74, 1160, e["texto"], f("Medium", 41), CLARO, 56); b.save(f"{sal}/{k + 1}.jpg", quality=90)
    e = c["cierre"]; b = Image.new("RGB", (W, H), NAVY); b.paste(foto(e, 640), (0, 0)); d = ImageDraw.Draw(b)
    y = txt(d, 72, 672, e["titulo"], f("ExtraBold", 76), "white", 84); y = txt(d, 74, y + 12, e["texto"], f("Medium", 38), CLARO, 50)
    d.text((74, y + 26), "Consulta a tu médico si…", font=f("SemiBold", 38), fill=AMAR)
    y = txt(d, 74, y + 82, e["medico"], f("Medium", 33), "white", 44); y = txt(d, 74, y + 22, e["fuente"], f("Medium", 26), (190, 196, 215), 36)
    if y > H - 20: sys.exit("El cierre no cabe: acortar textos")
    b.save(f"{sal}/{len(c['laminas']) + 2}.jpg", quality=90)

if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
