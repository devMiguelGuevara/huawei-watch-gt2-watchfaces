"""Arma un .hwt a partir de una lista de capas.

Una capa es (imagenes, posiciones, dato), y la lista va de abajo arriba:

    dato                                       que hace                                      la posicion es
    ----------------------------------------   -------------------------------------------   -----------------------
    None                                       FIJA: imagen quieta, debajo de todo           esquina de arriba a la izq.
    59, 60, 64...                              LISTA: muestra la imagen numero [valor]       esquina de arriba a la izq.
    ("mano", px, py, dato, grados[, inicio])   GIRA alrededor del eje (px, py) de la imagen  centro del giro
    "encima"                                   fija, pero por encima de lo que gira          esquina de arriba a la izq.
    ("numero", dato)                           numero completo hecho con 10 digitos          centro del numero
    ("arcoz", app, {...})                      arco que se llena segun un dato               esquina (va en "rect")
    ("zona", app, ancho, alto)                 zona de toque, sin imagen ([None])            esquina de arriba a la izq.
    ("anim", {...})                            fotogramas que se repiten                     esquina de arriba a la izq.

Autor: Miguel Guevara (devMiguelGuevara)
"""
import io
import zipfile

import numpy as np
from PIL import Image, ImageDraw

from .formato import MARCA_1, MARCA_2, decimal, empaquetar, escribir_imagen, escribir_mensaje

LADO = 454
AUTOR = "devMiguelGuevara"


# ---------------------------------------------------------------- piezas del formato 2
def _punto(x, y):
    assert x >= 0 and y >= 0, "el formato no admite posiciones negativas: %r" % ((x, y),)
    return [(1, 0, x), (2, 0, y)]


def _rect(x, y, w, h):
    return [(1, 0, x), (2, 0, y), (3, 0, w), (4, 0, h)]


def _fija(i, nombre, x, y):
    return [(1, 0, i), (2, 0, 1), (4, 2, [(1, 2, nombre.encode()), (2, 2, _punto(x, y))])]


def _lista(i, nombres, x, y, dato):
    return [(1, 0, i), (2, 0, 2), (5, 2, [(1, 2, n.encode()) for n in nombres] + [(2, 2, _punto(x, y)), (3, 0, dato)])]


def _numero(i, nombres, x, y, dato):
    return [(1, 0, i), (2, 0, 3), (6, 2, [(1, 2, n.encode()) for n in nombres]
                                   + [(3, 2, _punto(x, y)), (4, 0, 1), (5, 0, dato), (7, 0, 0), (8, 0, 0), (13, 0, 0)])]


def _mano(i, nombre, cx, cy, px, py, dato, fin=360, inicio=0):
    assert cx >= py and cy >= py, "el recuadro que gira se sale de la pantalla"
    return [(1, 0, i), (2, 0, 5), (8, 2, [(1, 2, nombre.encode()), (2, 2, _rect(cx - py, cy - py, 2 * py, 2 * py)),
                                         (3, 2, _punto(px, py)), (4, 0, inicio), (5, 0, fin), (6, 0, dato)])]


def _arco(i, nombre, rect, centro, radio, ancho, ini, fin, valor):
    """la imagen (del tamano de rect) solo se ve en la franja radio +- ancho/2 alrededor de `centro` (relativo a rect),
    desde `ini` y hasta donde llegue el dato camino de `fin` (grados: 0 = arriba, sentido del reloj)"""
    return [(1, 0, i), (2, 0, 7), (10, 2, [(1, 2, nombre.encode()), (2, 2, _rect(*rect)), (3, 2, _punto(*centro)),
                                          (4, 0, radio), (5, 0, ancho), (6, 0, ini), (7, 0, fin), (8, 0, valor)])]


def _animacion(i, nombres, x, y, intervalo_ms=50, modo=1, click=0, minuto=0, retardo=0):
    """modo: 0 una vez, 1 en bucle, 2 ida y vuelta; click / minuto = 1: arranca al tocar / al cambiar el minuto"""
    orden = [(1, 2, n.encode()) for n in nombres] + [(2, 2, _punto(x, y)), (3, 0, intervalo_ms), (4, 0, 100),
                                                     (5, 0, modo), (6, 0, click), (7, 0, minuto), (8, 0, retardo)]
    vacia = [(11, 2, _punto(0, 0))] + [(f, 0, 0) for f in range(12, 18)]
    return [(1, 0, i), (2, 0, 11), (3, 2, orden), (4, 2, vacia)]


def _zona(i, x, y, ancho, alto, app):
    return [(1, 0, i), (2, 0, 0), (5, 2, _rect(x, y, ancho, alto)), (8, 0, app)]


def _elemento(etiqueta, capas=(), animadas=(), zonas=(), minimo=False):
    m = [(1, 0, etiqueta), (2, 0, 0)] if minimo else [(1, 0, etiqueta), (2, 0, 0), (3, 0, 0), (4, 2, b"")]
    return m + [(5, 2, c) for c in capas] + [(8, 2, z) for z in zonas] + [(9, 2, a) for a in animadas]


# ---------------------------------------------------------------- vistas previas y empaque
def _circulo(lado):
    m = Image.new("L", (lado * 4, lado * 4), 0)
    ImageDraw.Draw(m).ellipse([0, 0, lado * 4 - 1, lado * 4 - 1], fill=255)
    return m.resize((lado, lado), Image.LANCZOS)


def redonda(im):
    """la misma imagen con las esquinas transparentes"""
    im = im.convert("RGBA"); im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", im.size, 0), _circulo(im.width)))
    return im


def _png(im, lado, colores):
    b = io.BytesIO()
    redonda(im.resize((lado, lado), Image.LANCZOS)).quantize(colors=colores, method=Image.Quantize.FASTOCTREE).save(b, "PNG", optimize=True)
    return b.getvalue()


def _gif(cuadros, lado, ms=1500):
    """vista previa que se mueve: una sola paleta para todos los cuadros y el color 255 como transparente"""
    c = [im.resize((lado, lado), Image.LANCZOS).convert("RGB") for im in cuadros]
    hoja = Image.new("RGB", (lado, lado * len(c)))
    for i, im in enumerate(c):
        hoja.paste(im, (0, lado * i))
    paleta = hoja.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    colores = (paleta.getpalette() + [0] * 768)[:765] + [0, 0, 0]
    fuera = np.array(_circulo(lado)) < 128; q = []
    for im in c:
        a = np.array(im.quantize(palette=paleta, dither=Image.Dither.NONE)); a[fuera] = 255
        p = Image.fromarray(a, "P"); p.putpalette(colores); q.append(p)
    b = io.BytesIO()
    q[0].save(b, "GIF", save_all=True, append_images=q[1:], duration=ms, loop=0, transparency=255, disposal=2)
    return b.getvalue()


def _guardar(ruta, binario, titulo, autor, version, vista, colores):
    def previa(lado):
        return _gif(vista, lado) if isinstance(vista, list) else _png(vista, lado, colores)
    descripcion = ('<?xml version="1.0" encoding="UTF-8"?>\n<HwTheme>\n'
                   f'<title>{titulo}</title>\n<title-cn>{titulo}</title-cn>\n<author>{autor}</author>\n<designer>{autor}</designer>\n'
                   f'<screen>HWHD02</screen>\n<version>{version}</version>\n<font>Default</font>\n<font-cn>Default</font-cn>\n'
                   '<briefinfo>{}</briefinfo>\n</HwTheme>\n')
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("com.huawei.watchface", binario)
        z.writestr("description.xml", descripcion)
        z.writestr("preview/cover.jpg", previa(LADO))          # se llaman .jpg, pero llevan PNG o GIF: asi hay transparencia
        z.writestr("preview/icon_small.jpg", previa(160))


# ---------------------------------------------------------------- formato 2: el recomendado
def construir(ruta, capas, titulo, vista, autor=AUTOR, en_fondo=False):
    """Escribe el .hwt y devuelve el peso del binario.

    capas     lista de abajo arriba (ver la tabla de arriba)
    vista     imagen de 454 x 454 para la vista previa, o una lista de imagenes si se quiere animada
    en_fondo  True mete todas las capas en el elemento del fondo, en el orden exacto de la lista (fijas primero)
    """
    assert len(titulo) <= 13, "titulo de mas de 13 letras: la cara puede salir solo con el fondo"
    miniatura = (vista[0] if isinstance(vista, list) else vista).resize((250, 250), Image.LANCZOS)
    imagenes = [escribir_imagen(redonda(miniatura))]            # la "001" siempre es la miniatura
    fijas, moviles, animadas, zonas, guardadas = [], [], [], [], {}

    for ims, posiciones, dato in capas:
        clase = dato[0] if isinstance(dato, tuple) else dato
        if clase == "zona":
            for x, y in posiciones:
                zonas.append(_zona(len(zonas), x, y, dato[2], dato[3], dato[1]))
            continue
        nombres = []
        for im in ims:                                          # la misma imagen repetida se guarda una sola vez
            if id(im) not in guardadas:
                imagenes.append(escribir_imagen(im)); guardadas[id(im)] = "%03d" % len(imagenes)
            nombres.append(guardadas[id(im)])
        for x, y in posiciones:
            if clase is None:
                fijas.append(_fija(len(fijas), nombres[0], x, y))
            elif clase == "encima":
                moviles.append(_fija(len(moviles), nombres[0], x, y))
            elif clase == "mano":
                _, px, py, fuente, fin = dato[:5]
                moviles.append(_mano(len(moviles), nombres[0], x, y, px, py, fuente, fin, dato[5] if len(dato) > 5 else 0))
            elif clase == "numero":
                moviles.append(_numero(len(moviles), nombres, x, y, dato[1]))
            elif clase == "arcoz":                              # los arcos solo se dibujan dentro de un widget
                zonas.append([(1, 0, len(zonas)), (2, 0, 0), (6, 2, _arco(0, nombres[0], **dato[2])), (8, 0, dato[1])])
            elif clase == "anim":
                animadas.append(_animacion(len(animadas), nombres, x, y, **(dato[1] if isinstance(dato, tuple) else {})))
            else:
                moviles.append(_lista(len(moviles), nombres, x, y, dato))

    if en_fondo:
        todas = fijas + moviles
        for k, c in enumerate(todas):
            c[0] = (1, 0, k)
        elementos = [_elemento(0, todas, animadas), _elemento(1, minimo=True)]
    else:
        elementos = [_elemento(0, fijas, animadas), _elemento(1, moviles)]
    if zonas:
        elementos.append(_elemento(3, zonas=zonas, minimo=True))
    t = titulo.encode()[:20]
    lista = escribir_mensaje([(1, 2, e) for e in elementos] + [(2, 2, t), (3, 2, t)])
    binario = empaquetar(lista, imagenes, 2, MARCA_2)
    _guardar(ruta, binario, titulo, autor, "2.5.1", vista, 128)
    return len(binario)


# ---------------------------------------------------------------- formato 1: el antiguo, mas simple
def construir_v1(ruta, capas, titulo, vista, miniatura=None, codificar=escribir_imagen, autor=AUTOR):
    """Formato 1 (version 2.1.1). Capas de abajo arriba, cada una (imagen, posicion, dato):

        None                                     fija; la posicion es la esquina
        ("mano", px, py, dato, grados[, inicio]) gira; la posicion es el centro del giro
        ("fecha", ancho, alto, tamano)           dia del mes escrito por el reloj; sin imagen
    """
    titulo_, autor_ = titulo.encode(), autor.encode()
    imagenes = [codificar(miniatura or redonda(vista).resize((250, 250), Image.LANCZOS))]
    elementos = []
    for im, (x, y), dato in capas:
        if im is not None:
            imagenes.append(codificar(im)); nombre = b"%03d" % len(imagenes)
        if dato is None:
            cuerpo = [(1, 0, 0), (2, 2, [(1, 2, nombre), (2, 0, x), (3, 0, y)])]
        elif dato[0] == "mano":
            px, py, fuente, grados = dato[1:5]; inicio = dato[5] if len(dato) > 5 else 0
            cuerpo = [(1, 0, 1), (3, 2, [(1, 2, nombre), (2, 0, x - py), (3, 0, y - py), (4, 0, 2 * py), (5, 0, 2 * py), (6, 0, px), (7, 0, py),
                                         (8, 5, decimal(inicio)), (9, 5, decimal(grados)), (10, 0, fuente)])]
        else:
            ancho, alto, tamano = dato[1:4]
            cuerpo = [(1, 0, 3), (5, 2, [(1, 0, x), (2, 0, y), (3, 0, ancho), (4, 0, alto), (5, 0, 0), (6, 0, 0), (7, 0, 0),
                                         (8, 0, 17), (9, 0, 0), (10, 0, 1), (11, 0, tamano), (12, 0, 255)])]
        elementos += [(1, 2, cuerpo), (2, 2, titulo_), (3, 2, autor_)]
    binario = empaquetar(escribir_mensaje(elementos), imagenes, 1, MARCA_1)
    _guardar(ruta, binario, titulo, autor, "2.1.1", vista, 96)
    return len(binario)
