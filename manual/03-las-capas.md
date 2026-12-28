# 3. Las capas

Una cara es una **pila de capas**. Cada capa responde tres preguntas: **qué dibujo** es, **dónde** va y **qué dato** la mueve.

![Las siete capas de Astro V15](imagenes/01_capas.png)

En el código, una capa es `(imágenes, posiciones, dato)`, y la lista va **de abajo arriba**.

## Cómo elegir el tipo

```text
¿Se mueve?
 ├─ NO ──> ¿tiene que tapar a algo que se mueve?
 │           ├─ no ──> FIJA      dato: None
 │           └─ sí ──> ENCIMA    dato: "encima"
 └─ SÍ ──> ¿basta con girarla en el plano?
             ├─ sí ──> GIRA      dato: ("mano", px, py, dato, grados)
             └─ no ──> LISTA     dato: un número (59, 60, 64…)
```

![Los cuatro tipos básicos](imagenes/05_elegir_tipo.png)

## Los tipos

| Tipo | Cómo se escribe | La posición es | |
|---|---|---|---|
| **Fija** | `([img], [(x, y)], None)` | esquina de arriba a la izquierda | ✅ |
| **Encima** | `([img], [(x, y)], "encima")` | esquina de arriba a la izquierda | ✅ |
| **Gira** | `([img], [(cx, cy)], ("mano", px, py, dato, grados))` | **centro** del giro | ✅ |
| **Lista** | `([img0, img1, …], [(x, y)], dato)` | esquina de arriba a la izquierda | ✅ |
| **Número** | `([d0, …, d9], [(cx, cy)], ("numero", dato))` | **centro** del número | ✅ |
| **Arco** | `([img], [(0, 0)], ("arcoz", app, {...}))` | va dentro de `rect` | ✅ |
| **Zona de toque** | `([None], [(x, y)], ("zona", app, ancho, alto))` | esquina de arriba a la izquierda | ✅ |
| **Animación** | `(cuadros, [(x, y)], ("anim", {...}))` | esquina de arriba a la izquierda | ✅ |

Ninguna posición puede ser negativa, ni el recuadro de una pieza que gira puede salirse de la pantalla.

### Gira

![Imagen, eje y recuadro](imagenes/02_pieza_que_gira.png)

- `px, py` es el eje **dentro de la imagen**. La pieza se dibuja apuntando hacia **arriba**.
- El reloj gira un cuadrado de lado `2 × py` centrado en el eje. Todo lo que quede fuera se corta, así que deja también espacio **por debajo** del eje: la imagen debe medir `2 × py` de alto o algo menos.
- El ángulo es `grados × dato`, con el dato entre 0 y 1. `360` es una vuelta; `1440` son cuatro (con los segundos, 24° por segundo).
- Las piezas que giran juntas van **en una sola imagen**.

### Lista

![Diez poses](imagenes/03_lista_de_imagenes.png)

- El reloj muestra la imagen cuyo número coincide con el dato: con dato 0, la primera.
- Todas las imágenes deben tener **el mismo tamaño**.
- Es la forma de hacer dígitos, poses, fases de la luna o niveles de batería.
- Un globo que gira son 10 imágenes con el dato 64 (unidades de segundo): una vuelta cada 10 segundos.

### Arco

Descubre una imagen a lo largo de un arco, según un dato. Dos cosas que costó averiguar:

- **Solo se dibuja dentro de un widget**, con el número de su aplicación (11 = pulso). Suelto, no aparece.
- Los ángulos se cuentan desde arriba y en el sentido del reloj.

```python
("arcoz", 11, dict(rect=(x, y, ancho, alto), centro=(cx, cy), radio=189, ancho=60, ini=-35, fin=324, valor=157))
```

`centro` se mide desde la esquina de `rect`. Se usa en la barra de pulso de [Agente MG](../codigo/caras/agente_mg.py).

### Animación

```python
("anim", dict(intervalo_ms=100, modo=0, click=1))     # modo: 0 una vez, 1 en bucle, 2 ida y vuelta
```

- El modo 0 al tocar está confirmado ✅; los modos 1 y 2, no 🟡.
- Va en el elemento del fondo; en el de los widgets no salió ❌.
- Con `click=1` arranca al tocar, pero **también arranca sola** al encender la pantalla. Si quieres que algo aparezca *solo* al tocar, usa el dato 86 ([capítulo 5](05-toques-y-pantallas.md)).
- El primer fotograma debe medir lo mismo que la zona que se toca, aunque sea transparente.

## El orden

Lo primero de la lista queda abajo, con una excepción: `constructor.construir` dibuja **todas las capas fijas antes** que las móviles. Para que algo quieto tape a algo que se mueve, márcalo `"encima"`.

![Tourbillon: fondo, jaula y puente](imagenes/04_tourbillon.png)

Con `en_fondo=True`, todas las capas van en el elemento del fondo, en el mismo orden. Hace falta si una animación debe quedar por encima de la hora.

## Los dos formatos

| | Formato 1 | Formato 2 |
|---|---|---|
| Función | `construir_v1` | `construir` |
| Tiene | fija, gira, fecha escrita por el reloj | todos los tipos |
| Lo usan | Marea Turquesa, Astro V2 y V8 | las demás |

Para una cara nueva, usa el **formato 2**.

Siguiente: [Los datos](04-los-datos.md)
