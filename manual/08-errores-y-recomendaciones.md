# 8. Errores y recomendaciones

## Lo que falló, y qué hacer

| Qué se veía | Por qué | Solución |
|---|---|---|
| La cara salía en blanco | El ZIP llevaba `hashCode` y `ability.xml`, copiados de otras caras | No incluirlos |
| Solo aparecía el fondo | Título demasiado largo (tenía 23 letras) | 13 letras como mucho |
| Faltaban las agujas y la fecha | En el formato 1, los ángulos iban como enteros | Escribirlos como decimales |
| Puntas negras alrededor de la vista previa | Era un JPG de verdad | PNG con transparencia, aunque se llame `.jpg` |
| La cara parecía vacía en la lista | La vista previa era un cuadro negro | Generarla leyendo el propio `.hwt` |
| Una pieza no giraba | Dos piezas sueltas con el mismo dato, en una prueba de formato 1 | Unirlas en una sola imagen o usar otro dato |
| «No se mueve» | Usaba los minutos: un salto por minuto | Usar los segundos (154 o 64) |
| La animación salía sin tocar | Las que arrancan al tocar también arrancan al encender la pantalla | Lista con el dato 86 y zona 19 |
| La animación no salía | Estaba en el elemento de los widgets | Ponerla en el del fondo |
| La barra de pulso no aparecía | Un arco suelto no se dibuja | Meterlo dentro de un widget |
| La barra de pulso marcaba de menos | Se supuso un máximo inventado | El dato vale pulso ÷ 255, y se ajusta al rango propio |
| La hora escondida se leía en otro orden | Los números estaban demasiado juntos | Franjas separadas y orden fijo de lectura |
| Los números encendidos no se leían | El halo de neón los emborronaba | Color pleno, sin brillo ni borde |
| Los fondos se veían pixelados | Piezas muy pequeñas y colores redondeados de 12 en 12 | Piezas más grandes y saltos de 4 |
| La Tierra no se reconocía | Se usó un mapa visto desde el polo | Un mapa por longitud y latitud |
| No cabía | Muchas imágenes grandes | Menos colores, recortes y menos poses |

## Recomendaciones

**De diseño**
- La hora manda. Si hay que buscarla, que sea a propósito.
- Un segundero que no aporta, sobra. Lo quitamos de Tablero después de probar tres versiones.
- Contraste alto en lo importante y fondos apagados en lo demás.
- Todo lo que se toca, grande y cerca del centro.
- Quitar movimiento puede ser la solución. En Astro, dejar la cruz quieta permitió que todas las piezas se vieran derechas y vivas.

**De trabajo**
- Una versión nueva por cada cambio, sin pisar la que ya funciona.
- Prueba **una cosa cada vez**. Si pruebas cinco y falla, no sabrás cuál fue.
- No supongas los datos: mide. Compara lo que marca la cara con lo que dice el reloj.
- Revisa los límites antes de instalar.
- Quita del reloj las pruebas viejas.

**Legales**
- Sin logos, nombres de marca ni personajes ajenos.
- Fotos propias o de licencia libre.
- Letras con licencia para compartir. Las dos que van aquí, Orbitron y Cinzel, la tienen.

Siguiente: [El archivo por dentro](09-el-archivo-por-dentro.md)
