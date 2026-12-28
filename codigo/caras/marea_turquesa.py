"""Marea Turquesa: reloj clasico de agujas con lineas como olas, fecha y segundero.

Formato 1. Datos: 150 horario, 153 minutero, 154 segundero, 17 dia del mes (lo escribe el reloj).
Uso, desde codigo/:  python -m caras.marea_turquesa [carpeta]

Autor: Miguel Guevara (devMiguelGuevara)
"""
import math

from PIL import Image, ImageDraw

from caras.comun import destino, terminar
from hwt import constructor, visor

W, C, SS = 454, 227, 3                                    # pantalla, centro y suavizado
TURQUESA, TURQUESA_OSC, TURQUESA_CLA = (115, 201, 204), (98, 166, 174), (138, 207, 212)
ACERO, ACERO_OSC, ACERO_CLA = (201, 204, 208), (141, 147, 153), (236, 238, 240)


def pocos_tonos(img, step=4):
    """redondea los colores: mas pixeles iguales seguidos, archivo mas pequeno"""
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            px[x, y] = (min(255, (r + step // 2) // step * step), min(255, (g + step // 2) // step * step),
                        min(255, (b + step // 2) // step * step), a)
    return img


def borde_cojin(theta, a, n):
    dx, dy = math.sin(theta), -math.cos(theta)
    return a / (abs(dx) ** n + abs(dy) ** n) ** (1 / n), dx, dy


def barra_girada(cx, cy, length, width, ang, k=SS):
    """rectangulo centrado en (cx, cy) y alargado hacia `ang` (radianes, 0 = arriba)"""
    ux, uy = math.sin(ang), -math.cos(ang)       # a lo largo
    vx, vy = -uy, ux                              # a lo ancho
    hl, hw = length / 2, width / 2
    return [((cx + sx * hl * ux + sy * hw * vx) * k, (cy + sx * hl * uy + sy * hw * vy) * k)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def esfera():
    """llena toda la pantalla; la forma de cojin la dan los indices y los puntos de los minutos"""
    N = 3.2
    im = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    R = C * SS
    def disc(r, fill):
        d.ellipse((R - r * SS, R - r * SS, R + r * SS, R + r * SS), fill=fill)
    # bisel fino de acero
    disc(227, ACERO_CLA); disc(224, ACERO); disc(216, ACERO_OSC); disc(213, (47, 98, 108)); disc(211, TURQUESA)
    # lineas horizontales en relieve: las olas
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse((R - 211 * SS, R - 211 * SS, R + 211 * SS, R + 211 * SS), fill=255)
    stripes = Image.new("RGBA", im.size, TURQUESA)
    sd = ImageDraw.Draw(stripes)
    for y in range(1, W, 9):
        sd.rectangle((0, y * SS, W * SS, (y + 2) * SS - 1), fill=TURQUESA_OSC)
        sd.rectangle((0, (y + 2) * SS, W * SS, (y + 3) * SS - 1), fill=TURQUESA_CLA)
    im.paste(stripes, (0, 0), mask)
    d = ImageDraw.Draw(im)
    def en_cojin(th, a):
        r, dx, dy = borde_cojin(th, a, N)
        r = min(r, a * 1.12)
        return C + dx * r, C + dy * r, dx, dy
    # puntos de los minutos, grandes para que se lean en 1,39 pulgadas
    for i in range(60):
        th = i * 6 * math.pi / 180
        x, y, _, _ = en_cojin(th, 196)
        rad = 3.4 if i % 5 == 0 else 2.2
        d.ellipse(((x - rad - 0.8) * SS, (y - rad - 0.8) * SS, (x + rad + 0.8) * SS, (y + rad + 0.8) * SS), fill=(47, 98, 108))
        d.ellipse(((x - rad) * SS, (y - rad) * SS, (x + rad) * SS, (y + rad) * SS), fill=(244, 250, 250))
    # barras de las horas
    for k in range(12):
        if k == 3:
            continue
        th = k * 30 * math.pi / 180
        cx, cy, dx, dy = en_cojin(th, 150)
        centers, wd = [(cx, cy)], 17
        if k == 0:                                # doble barra a las 12
            centers = [(cx - dy * 11, cy + dx * 11), (cx + dy * 11, cy - dx * 11)]
            wd = 12
        ln = 58 if k in (0, 6) else 52
        for (bx, by) in centers:
            d.polygon(barra_girada(bx, by, ln + 5, wd + 5, th), fill=(47, 98, 108))
            d.polygon(barra_girada(bx, by, ln, wd, th), fill=(208, 212, 215))
            d.polygon(barra_girada(bx, by, ln - 8, wd - 6, th), fill=(246, 251, 246))
    # ventana de la fecha: el numero lo escribe el reloj
    wx, wy, ww, wh = 342, 227, 58, 40
    for pad, col in ((4, (47, 98, 108)), (2, ACERO), (0, (248, 251, 251))):
        d.rectangle(((wx - ww / 2 - pad) * SS, (wy - wh / 2 - pad) * SS, (wx + ww / 2 + pad) * SS, (wy + wh / 2 + pad) * SS), fill=col)
    im = im.resize((W, W), Image.LANCZOS)
    m = Image.new("L", (W * 4, W * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, W * 4 - 1, W * 4 - 1), fill=255)
    im.putalpha(m.resize((W, W), Image.LANCZOS))
    return im


def aguja(length, tail, width, style):
    """aguja que apunta hacia arriba: devuelve (imagen, eje x, eje y)"""
    k = 4
    w = int(width + 8); h = int(length + tail + 6)
    px, py = w // 2, int(length) + 3
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, x1 = (px - width / 2) * k, (px + width / 2) * k
    y0, y1 = (py - length) * k, (py + tail) * k
    if style == "barra":
        d.rounded_rectangle((x0 - k, y0 - k, x1 + k, y1 + k), radius=2 * k, fill=(47, 98, 108, 255))
        d.rounded_rectangle((x0, y0, x1, y1), radius=1.5 * k, fill=(214, 218, 221, 255))
        ly0, ly1 = (py - length + 6) * k, (py - 12) * k
        d.rectangle((x0 + 2.5 * k, ly0, x1 - 2.5 * k, ly1), fill=(242, 248, 243, 255))
    else:                                         # segundero: aguja fina con contrapeso
        d.rectangle((x0, y0, x1, y1), fill=(222, 226, 229, 255))
        d.ellipse((px * k - 5 * k, (py + 22) * k - 5 * k, px * k + 5 * k, (py + 22) * k + 5 * k), fill=(222, 226, 229, 255))
    return im.resize((w, h), Image.LANCZOS), px, py


def tapa():
    g = Image.new("RGBA", (96, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((0, 0, 95, 95), fill=(47, 98, 108, 255)); d.ellipse((5, 5, 90, 90), fill=(214, 218, 221, 255)); d.ellipse((32, 32, 63, 63), fill=(120, 128, 134, 255))
    return g.resize((24, 24), Image.LANCZOS)


def capas():
    hora, hx, hy = aguja(122, 16, 21, "barra")
    minuto, mx, my = aguja(196, 16, 17, "barra")
    segundo, sx, sy = aguja(214, 50, 3.6, "fina")
    return [(pocos_tonos(esfera()), (0, 0), None),
            (None, (292, 211), ("fecha", 100, 32, 130)),
            (hora, (C, C), ("mano", hx, hy, 150, 360)),
            (minuto, (C, C), ("mano", mx, my, 153, 360)),
            (tapa(), (C - 12, C - 12), None),
            (segundo, (C, C), ("mano", sx, sy, 154, 360))]


def armar(ruta):
    cs = capas(); negro = Image.new("RGBA", (W, W), (0, 0, 0, 255))
    constructor.construir_v1(ruta, cs, "MareaTurquesa", negro)                       # primera pasada, para poder leerla
    vista = visor.cara(visor.leer(ruta), 10, 8, 36)                          # la vista previa sale del propio archivo
    constructor.construir_v1(ruta, cs, "MareaTurquesa", vista)


if __name__ == "__main__":
    ruta = destino("MareaTurquesa"); armar(ruta); terminar(ruta)
