# 1. El reloj y sus límites

Pantalla redonda de **454 × 454 píxeles** (1,39 pulgadas, AMOLED). En los archivos se identifica como `HWHD02`.

## Qué sabe hacer

El reloj no calcula ni dibuja nada. Solo sabe:

1. **Mostrar** una imagen quieta.
2. **Girar** una imagen alrededor de un punto fijo, según un dato.
3. **Elegir** una imagen de una lista, según un dato.
4. **Escribir un número** con diez imágenes de dígitos.
5. **Llenar un arco**, según un dato.
6. **Repetir** una animación de fotogramas.
7. **Responder** a un toque en una zona.

Todo lo demás es combinar esas siete cosas.

| Quiero… | ¿Se puede? |
|---|---|
| Agujas, ruedas y jaulas que giran en su sitio | Sí |
| Que el punto de giro esté en cualquier lugar de la pantalla | Sí |
| Un globo que gira sobre su eje | Sí, con una lista de imágenes (una por pose) |
| Que la cara cambie al tocarla | Sí, hasta 5 pantallas |
| Una pieza que viaje en círculo sin inclinarse | Solo a saltos: hay que dibujar cada posición |
| Una pieza que orbite y además gire sobre sí misma | No: no se puede girar algo montado sobre otra cosa que gira |
| Movimiento fluido con la hora | No: el reloj avanza **una vez por segundo** |

La pantalla se apaga en pocos segundos, así que lo que se mueve por minutos u horas casi no se ve. Si quieres que la cara parezca viva, mueve algo con los segundos.

## Cuánto cabe

| Cosa | Límite |
|---|---|
| Archivo `.hwt` | 2048 KB |
| Binario por dentro (sin comprimir) | 4096 KB |
| Imágenes en memoria | 2 621 440 bytes |
| Capas, contando las zonas de toque | 25 |
| Cada imagen ya codificada | 750 KB; mejor menos de 690 |
| Lista de elementos | 65 535 bytes |
| Título | 13 letras |
| Fotogramas de una animación | 48 |

**La memoria** se calcula así: ancho × alto × 4 de cada imagen, más la miniatura (250 × 250 × 4 = 250 000).

- Una **lista** cuenta como **una sola** imagen, aunque tenga diez.
- Una **animación** cuenta **todos** sus fotogramas.
- Una imagen usada dos veces cuenta una.

Por eso cinco pantallas completas que cambian al tocar cuestan lo mismo en memoria que un fondo fijo. Lo que sí crece es el binario.

> Las caras Astro V2 y V8 (formato 1) pasan un poco del límite de memoria y funcionan. En el formato 2 conviene respetarlo.

`python -m hwt.visor revisar cara.hwt` calcula todo esto por ti.

Siguiente: [Tu primera cara](02-tu-primera-cara.md)
