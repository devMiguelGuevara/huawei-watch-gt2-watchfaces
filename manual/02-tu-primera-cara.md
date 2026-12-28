# 2. Tu primera cara

## Preparar el PC

Hace falta Python 3.10 o más nuevo. Descarga el repositorio y, en su carpeta:

```bash
pip install -r requirements.txt
cd codigo
python -m caras.plantilla
```

Queda en `salida/Plantilla.hwt`, con una vista `Plantilla.png` al lado:

![La plantilla en tres momentos](imagenes/06_plantilla.png)

La [plantilla](../codigo/caras/plantilla.py) usa todos los tipos de capa importantes. Copia el archivo, cambia los dibujos y ya tienes tu cara.

## Una cara mínima, línea por línea

```python
from PIL import Image, ImageDraw
from hwt import constructor, visor

# 1. los dibujos
fondo = Image.new("RGBA", (454, 454), (16, 24, 52, 255))

def aguja(largo, ancho):
    g = Image.new("RGBA", (24, 2 * largo), (0, 0, 0, 0))              # el eje queda en (12, largo)
    ImageDraw.Draw(g).rectangle([12 - ancho, 4, 12 + ancho, largo], fill="white")
    return g

# 2. las capas: (imagenes, posiciones, dato), de abajo arriba
capas = [
    ([fondo],         [(0, 0)],     None),                            # fija
    ([aguja(90, 5)],  [(227, 227)], ("mano", 12, 90, 150, 360)),      # horario
    ([aguja(150, 3)], [(227, 227)], ("mano", 12, 150, 153, 360)),     # minutero
    ([aguja(190, 1)], [(227, 227)], ("mano", 12, 190, 154, 360)),     # segundero
]

# 3. armar, leer el archivo y volver a armar con la vista previa real
constructor.construir("MiCara.hwt", capas, "Mi cara", fondo, autor="Tu nombre")
vista = visor.cara(visor.leer("MiCara.hwt"), 10, 9, 36)
constructor.construir("MiCara.hwt", capas, "Mi cara", vista, autor="Tu nombre")
```

**¿Por qué dos veces?** La vista previa se saca del propio archivo, no de un dibujo aparte. Así, si algo quedó mal armado, se nota antes de llegar al reloj.

## El orden de trabajo

1. **Dibuja primero.** Haz una imagen o un GIF de cómo se verá, con los pasos reales del reloj: un cambio por segundo.
2. **Reparte en capas.** Qué se queda quieto, qué gira, qué cambia.
3. **Arma** el `.hwt`.
4. **Revisa** en el PC: `python -m hwt.visor revisar MiCara.hwt`.
5. **Pasa al reloj** ([capítulo 7](07-vista-previa-y-reloj.md)).
6. **Mira y corrige.** Guarda cada cambio como versión nueva, sin pisar la que ya funciona.

Siguiente: [Las capas](03-las-capas.md)
