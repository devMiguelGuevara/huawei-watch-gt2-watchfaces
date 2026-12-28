# 7. Vista previa y paso al reloj

## Verla en el PC

El visor dibuja la cara **leyendo solo el `.hwt`**, como haría el reloj. Desde `codigo/`:

```bash
python -m hwt.visor MiCara.hwt vista.png 10 9 36        # a las 10:09:36
python -m hwt.visor MiCara.hwt vista.png 10 9 36 2      # después de dos toques
python -m hwt.visor gif MiCara.hwt cara.gif segundos    # 30 segundos en movimiento
python -m hwt.visor gif MiCara.hwt cara.gif toques      # los cinco estados
python -m hwt.visor revisar MiCara.hwt                  # capas, datos y límites
```

Mírala al **tamaño real**: en la pantalla del PC todo se lee, en 1,39 pulgadas no.

## Las vistas previas del archivo

El `.hwt` lleva dos imágenes que se ven al elegir la cara:

| Archivo | Tamaño |
|---|---|
| `preview/cover.jpg` | 454 × 454 |
| `preview/icon_small.jpg` | 160 × 160 |

- Se llaman `.jpg`, pero **por dentro llevan PNG**. Con un JPG de verdad salen puntas negras alrededor del círculo.
- También pueden llevar un **GIF animado**. Agente MG lo usa para mostrar sus cinco pantallas: pasa una lista de imágenes como `vista`.
- Usa siempre la cara real. Con un cuadro negro, en la lista parece vacía.

El constructor se encarga de todo esto.

## Pasarla al reloj

Hace falta **una herramienta que instale archivos `.hwt`** en el reloj desde el teléfono. Hay varias; este manual no depende de ninguna. La aplicación oficial no importa archivos sueltos.

En general, el camino es:

1. Copia el `.hwt` al teléfono.
2. Ábrelo con la herramienta. Comprueba que muestre el título y la vista previa.
3. Instálalo y espera a que termine, con el reloj cerca y con batería.
4. Elige la cara en el reloj, con una pulsación larga sobre la esfera.

Instalar caras propias corre por tu cuenta. Si una sale mal, elige otra en el reloj y bórrala.

## Qué mirar en la muñeca

El PC no lo dice todo. Con la cara puesta, comprueba:

- [ ] ¿La hora y la fecha son correctas? Espera un cambio de minuto y, si puedes, de hora.
- [ ] ¿Se mueve todo lo que debía moverse?
- [ ] ¿Se lee de un vistazo, con el brazo a distancia normal?
- [ ] ¿El toque pasa por las cinco pantallas y vuelve a la primera?
- [ ] ¿Los datos coinciden con los del reloj (pasos, pulso, batería)?

Siguiente: [Errores y recomendaciones](08-errores-y-recomendaciones.md)
