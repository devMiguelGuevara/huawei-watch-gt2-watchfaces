# 10. Lo que falta

## La galería de imágenes editable ❌

**Existe, y todavía no la hemos logrado.** Hay caras en las que cada persona elige sus propias fotos o cambia una parte del diseño desde el reloj o el teléfono, sin volver a crear el archivo.

**Lo que se sabe**
- En las caras que lo tienen, algunas zonas están marcadas como **opción**, con una lista de alternativas. Vimos hasta 17 en una sola zona.
- El fondo, la hora y la fecha también admiten listas de **estilos** y de **colores**.
- Lo esperable es que se elijan con una pulsación larga sobre la esfera.

**Lo que falta**
- Construir una cara propia con esas zonas y que el reloj ofrezca elegir.
- Averiguar cómo se guardan y se envían las fotos de cada persona.

**Lo más parecido, hoy**
- Una lista de 5 imágenes que cambia al tocar ([capítulo 5](05-toques-y-pantallas.md)). Las fotos quedan dentro del `.hwt`: para cambiarlas hay que volver a crearlo.
- En [Agente MG](../codigo/caras/agente_mg.py) basta con reemplazar las cuatro fotos de `arte/agente/` y ejecutar el script.

## Otras cosas sin confirmar 🟡

- Segunda zona horaria (datos 164, 165 y 171).
- Animaciones en bucle.
- Qué abre exactamente cada zona de aplicación.
- Clima, zodiaco, mensajes sin leer y los demás datos marcados con 🟡 en el [capítulo 4](04-los-datos.md).
- Otros modelos: todo esto se hizo para el GT 2 de 46 mm. La versión de 42 mm tiene otra pantalla.

## Cómo ayudar

Si confirmas algo en tu reloj, abre un *issue* con tres cosas: el modelo, el dato o la zona que probaste y qué pasó. Un `.hwt` pequeño que pruebe **una sola cosa** vale más que una cara completa.

[Volver al índice](README.md)
