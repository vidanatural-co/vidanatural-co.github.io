# Reels automáticos (Claude)
- `hacer_reel.py config.json [muestras]`: arma el reel 1080x1920 (~16 s, música propia). Config: foto (jpg con fondo verde → se recorta con rembg isnet-general-use, o png ya recortado), paleta (0-3), gancho, problema, puente, clave, nombre, dosis, beneficios [[título, detalle] x3], invima ("" si no tiene), salida.
- Requisitos: `pip install --break-system-packages "rembg[cpu]" pillow numpy` y ffmpeg; fuentes Poppins en /usr/share/fonts/truetype/google-fonts/.
- `fotos.json`: producto del catálogo → foto verde en `fotos-verdes/`.
- `registro.json`: reels publicados (fecha, producto, gancho, enlaces). No repetir producto ni gancho reciente.
- Los mp4 publicados van en `/reels/`.
