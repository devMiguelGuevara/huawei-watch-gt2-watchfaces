"""PLANTILLA: una cara minima con todos los tipos de capa. Copiala, cambia los dibujos y las medidas.

Lleva fondo fijo, ruedas y agujas que giran, una lista por segundos, una pieza encima, la bateria en numero
y un toque que cambia el color de la esfera (cinco pantallas).
Uso, desde codigo/:  python -m caras.plantilla [carpeta]

Autor: Miguel Guevara (devMiguelGuevara)
"""
import math

from PIL import Image, ImageDraw

from caras.comun import destino, terminar
from hwt import constructor, visor
from hwt.arte import fuente

S = 4                                                     # se dibuja 4 veces mas grande y se reduce: bordes suaves
ORO, BLANCO, RUBI = (214, 172, 92), (235, 235, 240), (190, 30, 60)
COLORES = ((16, 24, 52), (52, 18, 26), (14, 46, 34), (46, 32, 12), (30, 30, 34))      # uno por toque: siempre cinco


def lienzo(w, h):
    g = Image.new("RGBA", (w*S, h*S), (0, 0, 0, 0))
    return g, ImageDraw.Draw(g)


def listo(g): return g.resize((g.width//S, g.height//S), Image.LANCZOS)
def circulo(d, cx, cy, r, **k): d.ellipse([(cx - r)*S, (cy - r)*S, (cx + r)*S, (cy + r)*S], **k)
def linea(d, x1, y1, x2, y2, color, ancho): d.line([x1*S, y1*S, x2*S, y2*S], fill=color, width=ancho*S)


def esfera(color):
    g, d = lienzo(454, 454); circulo(d, 227, 227, 227, fill=color)
    for k in range(60):
        a = math.radians(k*6); r = 196 if k % 5 == 0 else 208
        linea(d, 227 + r*math.sin(a), 227 - r*math.cos(a), 227 + 218*math.sin(a), 227 - 218*math.cos(a), BLANCO, 4 if k % 5 == 0 else 1)
    for cx in (122, 332):
        circulo(d, cx, 290, 56, fill=(8, 12, 28), outline=ORO, width=2*S)
    return listo(g)


def aguja(largo, ancho):
    g, d = lienzo(24, 2*largo)                            # el eje queda en (12, largo): el centro de la imagen
    d.polygon([((12 - ancho)*S, largo*S), (12*S, 4*S), ((12 + ancho)*S, largo*S), (12*S, (largo + 18)*S)], fill=BLANCO)
    circulo(d, 12, largo, 9, fill=ORO)
    return listo(g)


def rueda(lado=100):
    g, d = lienzo(lado, lado); c = lado/2
    circulo(d, c, c, c - 3, outline=ORO, width=6*S)
    for k in range(3):                                    # tres radios: asi se nota que gira
        a = math.radians(k*120); linea(d, c, c, c + (c - 6)*math.sin(a), c - (c - 6)*math.cos(a), BLANCO, 5)
    circulo(d, c, c, 8, fill=RUBI)
    return listo(g)


def pose(i, lado=100):
    """una luna que da la vuelta a un planeta: 10 poses, una por segundo"""
    g, d = lienzo(lado, lado); c = lado/2; a = math.radians(i*36)
    circulo(d, c, c, 40, outline=(70, 90, 150), width=2*S)
    circulo(d, c + 40*math.sin(a), c - 40*math.cos(a), 9, fill=BLANCO); circulo(d, c, c, 16, fill=(40, 110, 220))
    return listo(g)


def puente(lado=112):
    g, d = lienzo(lado, lado); c = lado/2
    linea(d, 6, c + 16, lado - 6, c - 16, ORO, 9); circulo(d, c, c, 11, fill=ORO); circulo(d, c, c, 5, fill=RUBI)
    return listo(g)


def digito(i):
    g, d = lienzo(22, 30); d.text((11*S, 15*S), str(i), font=fuente("Orbitron", 24*S, 600), fill=ORO, anchor="mm")
    return listo(g)


# ---------- la cara: (imagenes, posiciones, dato), de abajo arriba ----------
def capas():
    return [
        ([esfera(c) for c in COLORES],  [(0, 0)],     86),                             # LISTA que cambia al tocar
        ([rueda()],                     [(122, 290)], ("mano", 50, 50, 154, 1440)),    # GIRA: 4 vueltas por minuto
        ([pose(i) for i in range(10)],  [(282, 240)], 64),                             # LISTA: una imagen por segundo
        ([puente()],                    [(66, 234)],  "encima"),                       # FIJA por encima de la rueda
        ([digito(i) for i in range(10)], [(227, 130)], ("numero", 9)),                 # NUMERO: bateria
        ([aguja(90, 8)],                [(227, 227)], ("mano", 12, 90, 150, 360)),     # horario
        ([aguja(140, 6)],               [(227, 227)], ("mano", 12, 140, 153, 360)),    # minutero
        ([None],                        [(77, 77)],   ("zona", 19, 300, 150)),         # ZONA DE TOQUE: avanza el dato 86
    ]


def armar(ruta):
    cs = capas()
    constructor.construir(ruta, cs, "Plantilla", Image.new("RGBA", (454, 454), (0, 0, 0, 255)))   # primera pasada, para poder leerla
    constructor.construir(ruta, cs, "Plantilla", visor.cara(visor.leer(ruta)))                    # la vista previa sale del propio archivo


if __name__ == "__main__":
    ruta = destino("Plantilla"); armar(ruta); terminar(ruta)
