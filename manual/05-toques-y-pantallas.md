# 5. Toques y varias pantallas

El archivo no guarda «al tocar aquí haz esto». Guarda **zonas**: un rectángulo con un número. **El reloj decide qué hacer según ese número.**

## Cambiar la cara al tocarla ✅

Es el recurso más útil que encontramos. Necesita dos capas:

```python
(paneles, [(0, 0)], 86),                          # 1. una lista de CINCO imágenes, con el dato 86
([None],  [(77, 77)], ("zona", 19, 300, 300)),    # 2. la zona que se toca, con el número 19
```

La zona 19 es «cambiar fondo». Cada toque suma uno al dato 86, y la lista muestra la imagen siguiente. Después de la quinta vuelve a la primera, y la elegida **se queda** hasta el próximo toque.

![Los cinco estados de cuatro caras](imagenes/07_toque.png)

### Las reglas

- **Son 5 estados, de 0 a 4.** Ni uno más. Pon siempre cinco imágenes; si necesitas menos, repite alguna.
- Las cinco deben medir lo mismo.
- En memoria cuentan **como una sola**, así que pueden ser a pantalla completa. Vigila el binario (4096 KB).
- La zona puede ser más grande o más pequeña que la imagen, y estar en otro sitio.
- Puede haber **varias listas con el dato 86**: todas cambian a la vez.

### Qué poner en cada pantalla

| Idea | Ejemplo |
|---|---|
| Cambiar solo una ventana y dejar fijas la hora y la fecha | [Agente MG](../codigo/caras/agente_mg.py): silueta y cuatro expedientes |
| Cambiar todo el fondo | [Tablero V5](../codigo/caras/tablero_v5.py): cinco escondites |
| Cambiar solo los textos, con transparencia, sobre el mismo fondo | [Planetario V2](../codigo/caras/planetario_v2.py): cinco idiomas |
| Mostrar algo solo al tocar | El estado 0 es una imagen transparente |

El tercer caso ahorra mucho: el cielo se guarda una vez, y los cinco paneles son solo letras.

### Por qué no una animación

Lo primero que probamos fue una animación que arranca al tocar. Funciona, pero **también arranca sola** cada vez que se enciende la pantalla. Para algo que deba aparecer únicamente al tocar, no sirve.

## Abrir aplicaciones 🟡

Una zona con otro número abre una aplicación. El icono se dibuja en el fondo, y la zona va encima, sin imagen:

```python
([None], [(139, 336)], ("zona", 18, 56, 52))
```

| Número | Abre |
|---|---|
| 18 | Mensajes |
| 26 | Ejercicio |
| 27 | Pago |
| 28 / 29 / 30 | Alarma / cronómetro / temporizador |
| 31 / 32 / 33 | Registro de ejercicio / estado de entrenamiento / actividad |
| 34 | Respiración |
| 35 / 38 | Llamar a un contacto / registro de llamadas |
| 36 | Música |
| 37 | Brújula |
| 40 | Oxígeno en sangre |
| 9, 11, 13, 15, 16, 20 a 25 | Amanecer, pulso, fuerza, de pie, estrés, aire, clima, altitud, presión, distancia, sueño |

Agente MG lleva las zonas 18, 37 y 36. Los números salen de caras existentes y de la documentación del editor oficial; aquí no se ha confirmado una por una qué abre cada una.

**Tamaño:** en caras existentes, las zonas de los iconos miden de 40 a 90 píxeles. Menos de 50 cuesta acertar con el dedo.

Siguiente: [El arte](06-el-arte.md)
