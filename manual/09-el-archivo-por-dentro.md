# 9. El archivo por dentro

No hace falta para crear una cara: [`codigo/hwt/`](../codigo/hwt) se ocupa. Es para quien quiera entenderlo o escribir su propia herramienta.

## El contenedor

Un `.hwt` es un **ZIP** con cuatro archivos:

| Archivo | Contenido |
|---|---|
| `com.huawei.watchface` | La cara: elementos e imágenes, en binario |
| `description.xml` | Título, autor, diseñador, pantalla `HWHD02` y versión |
| `preview/cover.jpg` | Vista previa de 454 × 454 |
| `preview/icon_small.jpg` | Vista previa de 160 × 160 |

## El binario

Los números van en *little endian*.

| Parte | Tamaño | Qué lleva |
|---|---|---|
| Cabecera | 16 bytes | Formato (2 bytes: 1 o 2), largo de los elementos (2), largo de la tabla (4), largo de las imágenes con su marca (4), cero (4) |
| Elementos | variable | Un mensaje Protobuf |
| Tabla | 8 bytes por imagen | Posición (4) y tamaño (4) |
| Marca | 8 bytes | Formato 1: `55 55 55 55 55 55 55 55`. Formato 2: `55 55 55 55 01 00 00 00` |
| Imágenes | variable | Una detrás de otra |

Las posiciones de la tabla se cuentan **desde la marca**: la primera imagen está en la 8.

Las imágenes se llaman por su orden: `001`, `002`, `003`… La **`001` es siempre la miniatura** de 250 × 250.

## Las imágenes

```text
45 23 88 88 | ancho (2) | alto (2) | píxeles
```

Cada píxel son 4 bytes en orden **azul, verde, rojo, transparencia**. Los repetidos se comprimen:

```text
89 67 45 23 | píxel (4) | cuántos (4)
```

## Los elementos, formato 1 (`2.1.1`)

Una lista plana. Cada elemento lleva su contenido, el título y el autor.

| Tipo | Qué es | Campos |
|---|---|---|
| 0 | Imagen fija | imagen, x, y |
| 1 | Pieza que gira | imagen, x, y, lado, lado, eje x, eje y, ángulo inicial, grados, dato |
| 3 | Texto que escribe el reloj | x, y, ancho, alto, rojo, verde, azul, dato (17 = día del mes), 0, 1, tamaño, opacidad |
| 6 | Lista de imágenes | x, y, dato, cantidad, nombres |

El ángulo inicial y los grados son **decimales** (`float`).

## Los elementos, formato 2 (`2.5.1`)

Las capas se agrupan en elementos: **0** fondo, **1** hora, **3** widgets y zonas. Se dibujan en ese orden.

| Tipo de capa | Qué es | Campos |
|---|---|---|
| 1 | Fija | nombre, posición |
| 2 | Lista | nombres, posición, dato |
| 3 | Número | 10 nombres, posición, alineación, dato |
| 5 | Gira | nombre, recuadro, eje, ángulo inicial, ángulo final, dato |
| 7 | Arco | nombre, recuadro, centro, radio, ancho, ángulos, dato |
| 11 | Animación | nombres, posición, intervalo, modo, al tocar, al cambiar el minuto, retardo |

Una **zona** es un widget con un recuadro y un número de aplicación, sin capas dentro.

Los números exactos de cada campo están en [`constructor.py`](../codigo/hwt/constructor.py), en funciones de tres o cuatro líneas.

Siguiente: [Lo que falta](10-lo-que-falta.md)
