# Bingo de Nochebuena

Bombo de bingo de 90 bolas en 3D para poner en la tele y jugar en familia con cartones de papel.

**Jugar:** https://dvque.github.io/bingo-nochebuena/

- Las bolas salen a mano o solas, con el tiempo que elijas para mirar el cartón.
- Una cámara sigue a cada bola en un plano secuencia por un recorrido que siempre cambia.
- Se apunta el bote al empezar y se reparte entre línea y bingo.
- Locutor en castellano, música de fondo y celebraciones.

Teclas: `Espacio` saca bola, `A` automático, `L` línea, `B` bingo, `M` música.

Si va lento, pon **Ajustes > Gráficos** en «Ligera» y el plano secuencia en «Corto».

## Probarlo en local

Hace falta un servidor web, porque el juego carga archivos aparte:

    python3 -m http.server 8000

y abrir http://localhost:8000

## Archivos

- `index.html`: el juego completo.
- `salon.json`, `luz-*.webp`, `t-*.webp`, `m-*.webp`: el salón, modelado y con la luz calculada en Blender.
- `voz-*.json`: locutores. `musica.mp3`: música de fondo.
- `fuentes/`: guiones de Python con los que se generaron el salón y las voces. Sirven de referencia: usan rutas del equipo donde se crearon.

## Créditos

- Modelos 3D de [Khronos glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets), adaptados (simplificados, recoloreados y con la luz integrada):
  - Sofá: Fran Calvente (CC0), mejoras de Eric Chadwick (CC BY 4.0)
  - Silla: Eric Chadwick (CC0). Puf y brasas: Eric Chadwick (CC BY 4.0)
  - Planta: Rico Cilliers (CC0), materiales de Eric Chadwick (CC BY 4.0)
  - Cámara antigua: Maximillan Kamps (CC0). Coche: Guido Odendahl y Eric Chadwick (CC0). Taza: Poly Haven y Eric Chadwick (CC0)
- Texturas de suelo y ladrillo: ejemplos de [three.js](https://github.com/mrdoob/three.js) (MIT)
- Motor 3D: [three.js](https://threejs.org) (MIT)
- Voces: [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) (Apache 2.0) y [Piper](https://github.com/rhasspy/piper), voz es_ES con el corpus [Sharvard](https://datashare.ed.ac.uk/handle/10283/574) (CC BY 3.0), modificadas
- Música: «Noche de Bingo», hecha con Suno

Licencias: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) · [CC0](https://creativecommons.org/publicdomain/zero/1.0/)
