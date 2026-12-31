# Reels automáticos (Claude)
- `hacer_reel.py config.json [muestras]`: arma el reel 1080x1920 (~16 s, música propia). Config: foto (jpg con fondo verde → se recorta con rembg isnet-general-use, o png ya recortado), paleta (0-3), gancho, problema, puente, clave, nombre, dosis, beneficios [[título, detalle] x3], invima ("" si no tiene), salida.
- Requisitos: `pip install --break-system-packages "rembg[cpu]" pillow numpy` y ffmpeg; fuentes Poppins en /usr/share/fonts/truetype/google-fonts/.
- `fotos.json`: producto del catálogo → foto verde en `fotos-verdes/`.
- `registro.json`: reels publicados (fecha, producto, gancho, enlaces). No repetir producto ni gancho reciente.
- Los mp4 publicados van en `/reels/`.

## Voz (desde 23-dic-2026, aprobada por Jairo)
- Requisitos extra: `pip install --break-system-packages kokoro-onnx soundfile`. El modelo de voz (gratis, ~120 MB) se baja solo la primera vez; no subirlo al repo.
- En el config: `voz` = lista de 5 frases, una por escena (gancho, problema, producto, beneficios, cierre). Cada escena dura lo que dura su frase. `locutor` (por defecto `ef_dora`, la aprobada), `velocidad`, `whatsapp`.
- Los textos de pantalla no se parten solos: poner `\n` en gancho, problema y clave. Ver `ejemplo-voz.json`.
- Sin `voz`, el reel sale solo con música, como antes.

## Efectos de sonido (desde 24-dic-2026)
- `sonidos/`: 7 sonidos ya generados con Earshot (github.com/Leonxlnx/earshot, MIT; su autor permite uso comercial sin dar crédito). No hay que instalar Earshot para hacer reels.
- `hacer_reel.py` los pone solo, en el instante de cada animación. Apagar: `"efectos": false` en el config. Los momentos están en `efectos()`: si cambia una animación, cambiarlos ahí.
- Otro sonido: `pip install "earshot @ git+https://github.com/Leonxlnx/earshot"`, `earshot sfx list`, `earshot sfx render ID -o x.wav` (guardar mono 44100).
- Descartados: RealSFX (exige biblioteca propia de sonidos y busca momentos que aquí ya se conocen). Openverse: en reserva; la red de Claude no llega a api.openverse.org. Si se usa, solo CC0.

## Foto del catálogo de fondo (27-dic-2026, regla de Jairo)
- `carrusel/limpiar_foto.py foto.jpg salida.jpg "zonas de texto" "zona del frasco"` quita los textos sin tocar el frasco. En el config, `foto_catalogo` = esa salida (reemplaza a `foto`). Ver `ejemplo-catalogo.json`. Necesita opencv.
- `titulo4`: título de la escena de beneficios. Letra nueva: `titulo.ttf` y `texto.ttf` (la misma de los carruseles).
- Comprobar que la foto del catálogo diga la verdad: la de Gin Sen 6 promete "energía masculina" y ginseng coreano, y la etiqueta no menciona ginseng. No usarla en reels ni anuncios: usar la foto verde.

## Contenido solo de salud (27-dic-2026, aprobado por Jairo)
- Mezcla por semana, prueba de 4 semanas: lun reel salud+producto, mar carrusel solo salud, mié reel solo salud, jue carrusel salud+producto, vie reel solo producto.
- Solo salud: sin producto, precio ni WhatsApp. Datos únicamente de fuentes oficiales (MedlinePlus, NIDDK, Mayo Clinic, Manual MSD, OMS, Minsalud), citadas en el texto, y siempre cuándo consultar al médico.
- Reel: en el config, `escenas` = lista de {dibujo png transparente, titulo, texto} y `voz` con una frase por escena. Ver `ejemplo-salud.json`; los dibujos salen de `dibujos.html` con Playwright. Carrusel: `carrusel/ejemplo-salud.html`.

## Revisar la voz (29-dic-2026, OBLIGATORIO antes de programar un reel)
- `python3 oir.py reel.mp4` escribe lo que se entiende. Compararlo con `voz` del config. Si el nombre del producto, la dosis, el precio, la palabra clave o un aviso de salud no se entienden, cambiar cómo está escrita la frase y volver a armar.
- No es oído humano: dice si las palabras se entienden, no si la voz suena bonita, natural o con emoción. Puede equivocarse con marcas (Softnaf, Gin Sen 6) y puntuación: eso solo no obliga a cambiar.
- Aprendido: escribir "ashwagandha" normal en la voz; "asuagánda" sonaba mal. Evitar comas que corten la frase ("significa, olor a caballo").

## Fotos del catálogo: segunda forma de limpiarlas (29-dic-2026)
- `carrusel/limpiar_foto2.py`: para fotos con mucho texto o botones. En la llamada `go(...)` del final se escriben, sobre la foto de 540x960: zonas de texto, zonas que se borran completas y zonas del frasco que NO se tocan. Ejemplos: Ashwagandha y Blue Line (salidas en `semana2/fa.jpg` y `fb.jpg`).
- Mirar el resultado ampliado junto al frasco: allí quedan restos de letras.
- `recorte_cierre` en el config = [y0, y1, x0, x1] sobre 1080x1920, para que el frasco salga entero en la última escena.
- En reels con producto usar SIEMPRE la foto del catálogo (regla de Jairo); la verde recortada solo si la del catálogo no sirve.

## Estilo nuevo con gente real (30-dic-2026, gustó a Jairo)
1. Buscar clips con Orshot (`orshot_search_stock_media`, tipo video) y pedir su enlace con `orshot_use_stock_media`. No presentar a esas personas como clientes ni dar testimonios.
2. Voz: ElevenLabs por Composio (cerca de US$0,08 por 1.000 letras; tope de 3.000 letras por semana, ver MEJORAS.md). Turnar George y Sarah. Ajustes usados: estabilidad 0,4, parecido 0,8, estilo 0,35. Herramienta: `ELEVENLABS_TEXT_TO_SPEECH`.
3. Tiempos de cada palabra: faster-whisper `base` con `word_timestamps=True`. Leer el wav con `wave` y `numpy`, porque su lector de audio falló.
4. Armar con `reel_clips.py`. Mirar cuadros y escuchar con `oir.py` antes de programar.
5. La red de la terminal de Claude no llega a Composio ni se ha probado con Orshot: la muestra se armó en el taller remoto de Composio (`COMPOSIO_REMOTE_WORKBENCH`), en segundo plano porque cada paso tiene 180 s de límite.
6. Para bajar `reel_clips.py` al taller remoto: https://raw.githubusercontent.com/vidanatural-co/vidanatural-co.github.io/main/taller/reels-auto/reel_clips.py. Allá instalar `imageio-ffmpeg pillow faster-whisper`; letra Poppins-ExtraBold desde el GitHub google/fonts (ofl/poppins).
7. El reel terminado: `upload_local_file` en el taller remoto, y pasar ese enlace a `orshot_upload_brand_video` (parámetro `file`). La dirección https://storage.orshot.com/... que devuelve va en "archivos" de programacion.json; la tarea diaria la reconoce.

## Carrusel con fotos reales (30-dic-2026)
1. Buscar fotos con Orshot (`orshot_search_stock_media`, tipo photo, vertical) y pedir su enlace con `orshot_use_stock_media`.
2. Armar con `carrusel_fotos.py` en el taller remoto de Composio, que sí puede bajar las fotos. Mirar todas las láminas: marcas a la vista, caras tapadas, textos cortados.
3. Subir cada lámina con `upload_local_file` y luego `orshot_upload_brand_image` (parámetro `file`). Las direcciones de storage.orshot.com van en "archivos", en orden.
4. No usar embarazadas para hablar de hinchazón ni personas de forma vergonzosa. Son fotos reales: no llevan etiqueta de inteligencia artificial.

## Reel con muñequitos (experimento del 4 al 17-ene-2027, pedido por Jairo el 30-dic-2026)
- Va dentro del contenido orgánico normal, no como muestra aparte: 1 reel por semana, solo de salud, sin producto. Reemplaza a uno de clips de gente real; no se agrega una pieza de más.
- Aún no se ha hecho ninguno. Animar con código propio (Pillow + ffmpeg) en el taller remoto de Composio, en segundo plano. No instalar la habilidad "Stickman Video Director": Jairo la descartó.
- Dibujo: muñequito original de línea gruesa sobre fondo claro liso con los colores de la marca, 1 o 2 objetos por escena y sin parecerse a personajes conocidos. Que cada escena MUESTRE lo que dice la voz y que el muñequito se mueva (brazos, piernas, cara); no una imagen quieta.
- Igual que los demás reels: problema a la vista en los primeros 3 segundos, 25 a 40 s, voz George o Sarah dentro del mismo tope semanal, letras palabra por palabra sin tapar el dibujo, fuentes oficiales y cuándo consultar al médico.
- Nada que ridiculice el cuerpo o a personas enfermas.
- Pasa las mismas dos revisiones (mirar cuadros y `oir.py`). Si no queda bien, cambiarlo por un reel de clips y avisar a Jairo.
- En programacion.json lleva "experimento": "munequitos" para poder medirlo. Al terminar, anotar el resultado en RADAR.md.
