# 6. El arte: tamaños, sprites y cómo pedir las piezas

Un **sprite** es una pieza suelta con fondo transparente. Una cara necesita cada pieza por separado, porque cada una se mueve por su cuenta.

![Del arte a la pieza](imagenes/08_arte.png)

## Tamaños en el reloj

| Pieza | Tamaño final | Notas |
|---|---|---|
| Fondo | 454 × 454 | Lo que quede fuera del círculo no se ve |
| Aguja | 13 a 48 de ancho; largo hasta 2 × el largo útil | Apuntando arriba |
| Rueda o jaula | 60 a 124 de lado, cuadrada | El centro es el eje |
| Pose de un globo o gema | 94 × 94, 10 imágenes | Todas del mismo tamaño |
| Dígito de la hora | 34 × 54 a 46 × 58 | Todos del mismo ancho, o la hora baila |
| Dígito pequeño | 12 × 16 a 28 × 58 | |
| Pantalla del toque | 214 × 152 a 454 × 454, 5 imágenes | |
| Icono para tocar | 40 × 40, con zona de 56 × 52 | |
| Miniatura | 250 × 250 | La genera el constructor |
| Vista previa | 454 × 454 y 160 × 160 | La genera el constructor |

A 454 píxeles, **un detalle de menos de 5 píxeles se pierde** o parece ruido. Una pieza de 100 píxeles pide formas simples.

## Tamaños del arte original

Dibuja o pide el arte **mucho más grande** y deja que el código lo reduzca:

| Pieza | Lienzo |
|---|---|
| Todas, menos las agujas | Cuadrado, 1024 × 1024 como mínimo |
| Agujas | 512 × 1024, con el eje en **(256, 768)**: centrado y al 75 % de la altura |

## Reglas del arte

1. **Una pieza por imagen**, centrada: su centro será el eje de giro.
2. **Fondo liso magenta `#FF00FF`.** Ningún color de reloj se le parece, así que se quita limpio. Los huecos de la pieza también van en magenta.
3. Las luces y brillos (cometas, reflejos, el Sol) van sobre **negro puro** y se convierten en transparencia por su brillo.
4. **Vista desde arriba**, sin perspectiva.
5. **Sin sombra proyectada.** La sombra se pinta en el fondo.
6. En lo que gira, **luz pareja**: un brillo marcado daría vueltas con la pieza.
7. Sin textos, logos ni marcas de agua.

## Pedir las piezas a un generador de imágenes

Las piezas de Astro y de Planetario se pidieron así. Primero, una frase común al final de todas:

> orthographic top-down view, perfectly centered, rotationally symmetric, isolated on a flat solid magenta #FF00FF background, no shadow, no text, no watermark, studio product render, ultra detailed, 1:1 square

Y luego, la descripción de cada pieza:

| Pieza | Descripción |
|---|---|
| Bisel | Polished white-gold round watch case bezel ring seen from above, hollow empty center filled with solid magenta, thin inner chamfer |
| Cielo estrellado | Round watch dial background, deep midnight-blue smooth gradient, only about 150 tiny sparse star-like glints, NOT fine grain, NOT noise, large smooth flat areas |
| Cruz | Four-arm cross of polished rose gold seen from above, arms exactly at 0, 90, 180 and 270 degrees, a round hub in the center, each arm ends in an empty circular mounting seat |
| Engranaje | Ornate skeletonized gear wheel seen from above, rose gold, five curved spokes, 40 fine teeth, polished chamfers |
| Jaula de tourbillon | Flying tourbillon cage seen from above: ring of polished steel with three spokes, a gold balance wheel with a red ruby jewel, a spiral gold hairspring, looks right at any rotation angle |
| Esfera de horas | Skeleton watch dial ring seen from above, white-gold chapter ring with black Roman numerals, fine minute track, hollow center filled with solid magenta, no hands |
| Aguja | Single watch hour hand pointing straight up from a round pivot ring located at 75 percent of the image height, blued steel, short tail below the pivot |
| Rayo | Single lightning bolt icon, bold simple silhouette readable at 30 pixels, centered |
| Sol *(sobre negro)* | The sun seen from the front, perfectly round disc centered, disc diameter 65 percent of the image, granulated surface, soft corona glow fully inside the frame, on a pure black #000000 background |
| Luna *(sobre negro)* | Full moon seen from the front, perfectly round, evenly lit with no shadow side, detailed craters, on a pure black #000000 background |
| Cometa *(sobre negro)* | Small bright comet with a short curved tail pointing to the left, centered, on a pure black #000000 background |

### Consejos

- Pide **pocas estrellas y zonas lisas**. El grano fino pesa muchísimo.
- Describe formas, materiales y colores propios. Evita marcas, personajes, juegos, películas, armas y personas reales: además del problema legal, muchos generadores rechazan el pedido.
- Las **fases, los giros y los números** no se piden: los dibuja el código a partir de una sola imagen. Así todas las poses encajan.
- Si usas fotos, que sean tuyas o de licencia libre, y apunta de dónde salieron.

## Del arte a la pieza

```python
from hwt.arte import ASTRO, quitar_magenta, pieza_centrada, brillo_a_transparencia

jaula   = pieza_centrada(quitar_magenta(ASTRO + "07_tourbillon_jaula.png"), 100)   # 100 x 100, eje en (50, 50)
reflejo = brillo_a_transparencia(ASTRO + "14_reflejo_cupula.png")                  # luces sobre negro
```

`quitar_magenta` también limpia el borde rosado que queda en los contornos. Dibuja siempre 3 o 4 veces más grande y reduce con `LANCZOS`: es lo que da bordes suaves.

## Que pese poco

El formato comprime los píxeles **iguales y seguidos**. Cuanto más liso, menos pesa.

- **Redondea los colores** de 4 en 4 u 8 en 8. Con saltos más grandes se ven escalones.
- **Escalona la transparencia** de los bordes.
- **Recorta** cada pieza a su tamaño justo.
- **Reutiliza** la misma imagen: se guarda una sola vez.
- El **negro puro** no pesa casi nada y, en esta pantalla, son píxeles apagados.

Siguiente: [Vista previa y paso al reloj](07-vista-previa-y-reloj.md)
