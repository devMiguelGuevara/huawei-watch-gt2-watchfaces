"""Astro V2 y Astro V8: una cruz con el mundo, un diamante y engranajes que gira entera.

Formato 1.
  V2  la cruz da una vuelta por minuto (dato 154): toda la cruz es el segundero.
  V8  la cruz gira muy despacio (dato 151, 26000 grados al dia), el mundo gira segun el pulso (157) y la jaula va a 4 vueltas por minuto.
Uso, desde codigo/:  python -m caras.astro_gira [carpeta]

Autor: Miguel Guevara (devMiguelGuevara)
"""
import numpy as np
from PIL import Image

from caras.comun import destino, terminar
from caras.marea_turquesa import pocos_tonos
from hwt import constructor, visor
from hwt.arte import ASTRO, bisel_fino, brillo_a_transparencia, caja, fondo_ligero, fondo_suave, pieza_centrada, quitar_magenta
from hwt.constructor import redonda
from hwt.formato import escribir_imagen

W, C = 454, 227
RADIO = 193                                               # hueco util dentro del bisel
F = RADIO / 163.0


def P(x, y):
    return int(round(C + (x - C) * F)), int(round(C + (y - C) * F))


ESFERA, D_ESFERA = P(166, 176), int(160 * F)
TOURBILLON = P(294, 300)


def pieza(nombre, diametro):
    return pieza_centrada(quitar_magenta(ASTRO + nombre + ".png"), diametro)


def aguja(nombre, largo):
    """arte de 512 x 1024 con el eje en (256, 768); se escala para que la punta quede a `largo` px del eje"""
    im = quitar_magenta(ASTRO + nombre + ".png"); x0, y0, x1, y1 = caja(im, 128); s = largo / (768 - y0); m = 6
    r = im.crop((x0 - m, y0 - m, x1 + m, y1 + m)); r = r.resize((int(r.width * s), int(r.height * s)), Image.LANCZOS)
    return r, int(round((256 - (x0 - m)) * s)), int(round((768 - (y0 - m)) * s))


def codificar(img, tope=300_000):
    """menos tonos hasta que la imagen pese menos que el tope"""
    for paso in (6, 8, 12, 16):
        b = escribir_imagen(pocos_tonos(img.copy(), paso))
        if len(b) <= tope:
            break
    return b


def fondo():
    f = pieza_centrada(fondo_suave(), 2 * (RADIO + 6)); g = Image.new("RGBA", (W, W), (0, 0, 0, 255))
    g.alpha_composite(f, (int(C - f.width / 2), int(C - f.height / 2)))
    return fondo_ligero(redonda(g))


def bisel():
    """bisel y reflejo de la cupula, en una sola imagen que va encima de todo"""
    a = np.asarray(brillo_a_transparencia(ASTRO + "14_reflejo_cupula.png").resize((W, W), Image.LANCZOS)).copy()
    a[..., 3] = (a[..., 3] * 0.55).astype(np.uint8)
    g = Image.new("RGBA", (W, W), (0, 0, 0, 0)); g.alpha_composite(pieza_centrada(bisel_fino(0.5)[0], W)); g.alpha_composite(Image.fromarray(a, "RGBA"))
    return redonda(g)


def cruz(con_mundo):
    """todo lo que gira junto va en UNA imagen: asi no hacen falta varias piezas con el mismo dato"""
    lado = 410; c = lado / 2; asiento = 124 * F; g = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    def poner(im, x, y): g.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
    brazos = pieza("03_cruz_orbita", 2 * (RADIO - 12)); g.alpha_composite(brazos, ((lado - brazos.width) // 2, (lado - brazos.height) // 2))
    if con_mundo:
        poner(pieza("04_tierra_orbita", 66 * F), c, c - asiento)
    poner(pieza("06_diamante", 58 * F), c, c + asiento)
    if not con_mundo:
        poner(pieza("12_engranaje_a", 62 * F), c + asiento, c); poner(pieza("13_engranaje_b", 54 * F), c - asiento, c)
    return g


def gira(im, centro, dato, grados=360):
    return im, centro, ("mano", im.width // 2, im.height // 2, dato, grados)


def quieta(im, centro):
    return im, (centro[0] - im.width // 2, centro[1] - im.height // 2), None


def capas(version):
    hora, hx, hy = aguja("10_aguja_hora", 46 * F); minuto, mx, my = aguja("11_aguja_minuto", 70 * F)
    if version == 2:
        moviles = [gira(pieza("12_engranaje_a", int(78 * F)), P(326, 150), 154), gira(pieza("13_engranaje_b", int(64 * F)), P(138, 292), 154),
                   gira(cruz(True), (C, C), 154)]
        placa, vueltas = int(124 * F), 360
    else:
        moviles = [gira(cruz(False), (C, C), 151, 26000), gira(pieza("05_tierra_polar", 96), (C + 88, C - 104), 157, 2160)]
        placa, vueltas = 124, 1440
    return [(fondo(), (0, 0), None)] + moviles + [
        quieta(pieza("09_esfera_horas", D_ESFERA), ESFERA), quieta(pieza("08_placa_tourbillon", placa), TOURBILLON),
        gira(pieza("07_tourbillon_jaula", placa * 0.47 + 2), TOURBILLON, 154, vueltas),
        (hora, ESFERA, ("mano", hx, hy, 150, 360)), (minuto, ESFERA, ("mano", mx, my, 153, 360)),
        (bisel(), (0, 0), None)]


def armar(ruta, version):
    cs = capas(version); titulo = "Astro V%d" % version; negro = Image.new("RGBA", (W, W), (0, 0, 0, 255))
    constructor.construir_v1(ruta, cs, titulo, negro, codificar=codificar)
    vista = visor.cara(visor.leer(ruta), 10, 8, 36)
    constructor.construir_v1(ruta, cs, titulo, vista, miniatura=fondo_ligero(vista.resize((250, 250), Image.LANCZOS), stars=0), codificar=codificar)


if __name__ == "__main__":
    for v in (2, 8):
        ruta = destino("AstroV%d" % v); armar(ruta, v); terminar(ruta)
