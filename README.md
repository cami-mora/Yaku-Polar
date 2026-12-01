# Yaku Polar — v1.1.0
**Autora:** Camila Mora Pineda. Proyecto académico de Diseño de Videojuego Interactivo.

Aventura 2D de exploración y acertijos en Python/Pygame. Mila busca a Cereza en un complejo de tres pisos. Nueve acertijos, dos finales y variantes narrativas según los descubrimientos. No hay combate ni salto.

## Ejecución
Desde la raíz, con Python 3 y un entorno gráfico:
```sh
python -m pip install -r requirements.txt
python main.py
```
En Linux puede utilizarse `python3`. El audio es local; sin dispositivo de sonido el juego continúa sin audio.

## Controles
A/D o flechas: caminar; Shift: correr; E: interactuar; Tab: inventario; T: pistas; Espacio: diálogo y sincronización; clic izquierdo: interfaces; Esc: volver o pausa. En pausa > Opciones se ajustan pantalla, música y efectos durante la sesión.

## Reglas y persistencia
El temporizador de 15 minutos comienza al ordenar las fotografías. Los errores aumentan su velocidad hasta un 50%; las configuraciones peligrosas pueden duplicar temporalmente el ritmo. Los puntos de control se mantienen en memoria durante la sesión, no entre ejecuciones. Los resultados se guardan en `data/registros.json`: 900 puntos por completar los nueve acertijos, 50 por el descubrimiento opcional de la ruta y un punto por segundo restante. Archivos y Herramientas son excluyentes.

## Arquitectura
- `main.py`: entrada y bucle de ejecución.
- `src/game.py`: servicios base, eventos y actualización del primer piso.
- `src/campaign.py`: estados, acertijos, progresión, finales y persistencia.
- `src/player.py`: posición, desplazamiento y animación de Mila.
- `src/puzzles.py`: reglas del primer piso.
- `src/graphics.py`: algoritmos gráficos propios.
- `src/presentation.py`, `src/cinema.py`, `src/art.py`: interfaces, cinemáticas y recursos visuales.
- `src/audio.py`: música y efectos.
- `niveles/`: coordenadas de interacción de los tres pisos y compartimentos.
- `assets/`: imágenes, sprites y audio.
- `data/`: resultados persistentes, inicialmente vacíos.
- `tests/`: pruebas unitarias sin dependencia de Pygame.

## Fundamentos gráficos
Bresenham traza conexiones del circuito; punto medio genera círculos del terminal, monitores y nodos; Scanline rellena las celdas del circuito; Bézier dibuja la marca curva de las notas personales. Los algoritmos calculan sus propias coordenadas y usan Surface.fill para escribir píxeles o franjas. Pygame sigue gestionando imágenes, texto, ventanas y otras primitivas. El movimiento usa Vector2 y delta de tiempo; la cámara transforma coordenadas de mundo a pantalla; los sprites se reflejan y escalan. La conectividad del circuito se comprueba mediante BFS y puertos recíprocos. La proximidad interactiva se calcula por distancia horizontal (110 px). No se afirma que existan obstáculos físicos activos: el método del jugador admite rectángulos, pero la campaña le pasa una lista vacía.

## Pruebas
```sh
python -m unittest discover -s tests -v
python -m compileall -q src niveles main.py
```
Las seis pruebas unitarias verifican geometría, coordenadas y reglas del primer piso. La campaña y el apartado sonoro fueron validados mediante las pruebas de aceptación de la v1.0.10. La v1.1.0 conserva su lógica y recursos; se recomienda comprobar el arranque después de descomprimir.

## Audio
Música ambiental por piso, pasos suaves, clics, recolección, puerta corrediza, motivo del elixir, tensión de transmisión, corte de señal, finales y créditos. Sin doblaje. Audio sintetizado salvo el ladrido real.

**Crédito externo:** Tiny Dog Bark — qubodup, CC0, https://freesound.org/people/qubodup/sounds/813120/. Convertido a WAV PCM.
