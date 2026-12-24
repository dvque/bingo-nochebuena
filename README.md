# Bingo de Nochebuena

Bombo de bingo de 90 bolas en 3D para poner en la tele y jugar en familia con cartones de papel.

**Jugar:** https://dvque.github.io/bingo-nochebuena/

- Las bolas salen a mano o solas, con el tiempo que elijas para mirar el cartón.
- Una cámara sigue a cada bola en un plano secuencia por un recorrido que siempre cambia.
- Se apunta el bote al empezar y se reparte entre línea y bingo.
- Locutor en castellano, música de fondo y celebraciones.
- Cuatro acompañantes que se turnan en cada bola: un hada, un dragoncito, un perro volador y un pingüino piloto. En Ajustes se puede elegir siempre el mismo.
- **Modo sorpresa**: 50 sucesos que cambian el orden de la partida (el repartidor trae dos bolas, el perro se come una, se va la luz, los Reyes Magos traen tres…). Sale uno cada cuatro o cinco bolas, sin repetirse, y se anuncia en pantalla para que todos estén atentos. Una bola cantada nunca se anula. Se elige al empezar la partida o en Ajustes.
- **Modo tele**: si se abre en el navegador de un televisor o en un aparato lento, el juego quita el 3D y funciona en una versión ligera.

Teclas: `Espacio` saca bola, `A` automático, `L` línea, `B` bingo, `M` música.

## En la tele

Lo que mejor se ve es abrirlo en un portátil o en el móvil y mandar la pantalla a la tele (cable HDMI, AirPlay o Chromecast): así sale el salón en 3D completo.

También se puede abrir en el navegador de la propia tele. Ahí arranca en **modo tele**, sin 3D. Se puede forzar con `?tele` al final de la dirección y evitar con `?tele=0`, o cambiar en **Ajustes > Gráficos**. El botón OK del mando saca bola.

Si en un ordenador va lento, pon **Ajustes > Gráficos** en «Ligera» y el plano secuencia en «Corto».

## Probarlo en local

Para probar un suceso concreto, añade `?suceso=13` (del 1 al 50) y saca una bola.

Hace falta un servidor web, porque el juego carga archivos aparte:

    python3 -m http.server 8000

y abrir http://localhost:8000

## Archivos

- `index.html`: el juego completo.
- `salon.json`, `luz-*.webp`, `t-*.webp`, `m-*.webp`: el salón, modelado y con la luz calculada en Blender.
- `voz-*.json`: locutores. `sorpresa-*.json`: las frases del modo sorpresa. `musica.mp3`: música de fondo.
- `actores.json`: el perro, el gato y el repartidor del modo sorpresa, modelados en Blender.
- `hada.json` y `amigos.json`: quienes acompañan a la bola (hada, dragoncito, perro volador y pingüino piloto), esculpidos en Blender (diseños propios).
- `fuentes/`: guiones de Python con los que se generaron el salón, las voces y los personajes (`fuentes/sorpresa/evs.py` tiene la lista de los 50 sucesos y `fuentes/sorpresa/hada3d.py` y `amigos3d.py`, los acompañantes). Sirven de referencia: usan rutas del equipo donde se crearon.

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
