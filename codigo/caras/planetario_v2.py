"""Planetario V2: el ano como un viaje alrededor del Sol. Meses y dias en dos anillos; al tocar cambia el idioma.

Formato 2. Datos: 118 mes y 156 dia de la semana (giran las casillas doradas), 70/71 dia, 51 mes, 59 a 62 hora,
54 y 9 bateria, 64 Sol y Tierra, 116 Luna, 154 cometa. El toque es una zona 19 que cambia el dato 86 (5 estados).
Uso, desde codigo/:  python -m caras.planetario_v2 [carpeta]

Autor: Miguel Guevara (devMiguelGuevara)
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import caras.planetario_piezas as PL
from caras.comun import destino, terminar
from hwt import constructor, visor
from hwt.arte import fuente_sistema

K, RM, RD = 3, 213, 189                                        # suavizado; radios de meses (fuera) y dias (dentro)
ORO_, PLATA = (248, 224, 166, 255), (248, 249, 252, 255)
FY, XDIA, XMES = 90, 186, 268                                  # fecha 24 / 12: altura y centros del dia y del mes
IDIOMAS = [
 ("Enero Febrero Marzo Abril Mayo Junio Julio Agosto Septiembre Octubre Noviembre Diciembre", "Domingo Lunes Martes Miércoles Jueves Viernes Sábado"),
 ("January February March April May June July August September October November December", "Sunday Monday Tuesday Wednesday Thursday Friday Saturday"),
 ("Janeiro Fevereiro Março Abril Maio Junho Julho Agosto Setembro Outubro Novembro Dezembro", "Domingo Segunda-feira Terça-feira Quarta-feira Quinta-feira Sexta-feira Sábado"),
 ("Gennaio Febbraio Marzo Aprile Maggio Giugno Luglio Agosto Settembre Ottobre Novembre Dicembre", "Domenica Lunedì Martedì Mercoledì Giovedì Venerdì Sabato"),
 ("Janvier Février Mars Avril Mai Juin Juillet Août Septembre Octobre Novembre Décembre", "Dimanche Lundi Mardi Mercredi Jeudi Vendredi Samedi")]

def LETRA(tam): return fuente_sistema("seguisb.ttf", tam, "Orbitron")
TM, TD, ESP = 15, 18, 1.1                                      # tamano de meses y dias; aire entre letras (px)

def oscurecer(rgb, x0, y0):
    """borde oscuro y parejo para que los nombres se lean tambien sobre el Sol"""
    h, w = rgb.shape[:2]; xx, yy = np.meshgrid(np.arange(w) + x0 + .5, np.arange(h) + y0 + .5)
    k = (np.clip((np.hypot(xx - 227, yy - 227) - 164)/18, 0, 1)*.78)[..., None]
    return (rgb*(1 - k) + np.array([5, 5, 18])*k).astype(np.uint8)

def curvo(g, t, tam, centro, R, color):
    """texto que sigue el borde; en la mitad de abajo se voltea para leerlo derecho"""
    f = LETRA(tam*K); abajo = 90 < centro % 360 < 270
    alto = -f.getbbox("H", anchor="ls")[1]; x = -(sum(f.getlength(ch) for ch in t) + ESP*K*(len(t) - 1))/2; lado = tam*K*3
    for ch in t:
        w = f.getlength(ch); med = x + w/2; x += w + ESP*K
        th = centro + math.degrees(med/(R*K))*(-1 if abajo else 1)
        m = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        ImageDraw.Draw(m).text((lado/2, lado/2 + alto/2), ch, font=f, fill=color, anchor="ms", stroke_width=K, stroke_fill=(8, 6, 20, 215))
        m = m.rotate(-(th - 180 if abajo else th), Image.BICUBIC)
        px = 227*K + R*K*math.sin(math.radians(th)); py = 227*K - R*K*math.cos(math.radians(th))
        g.alpha_composite(m, (round(px - lado/2), round(py - lado/2)))

def cielo():
    """el fondo, con una sombra suave bajo la bateria y la barra de la fecha"""
    g = PL.fondo()
    m = Image.new("RGBA", g.size, (0, 0, 0, 0))                # sombra suave para leer la bateria sobre el Sol
    ImageDraw.Draw(m).ellipse([62, 208, 146, 246], fill=(12, 6, 20, 235)); g.alpha_composite(m.filter(ImageFilter.GaussianBlur(5)))
    m = Image.new("RGBA", (454*4, 454*4), (0, 0, 0, 0))        # la barra de la fecha
    ImageDraw.Draw(m).line([(235*4, (FY - 19)*4), (219*4, (FY + 19)*4)], fill=(232, 237, 242, 230), width=8)
    g.alpha_composite(m.resize((454, 454), Image.LANCZOS))
    return g

def sol_por_dentro(cuadros, donde, limite=178):
    """el Sol hierve solo por dentro de los anillos; en el borde queda quieto (va pintado en el fondo) para no tapar los nombres"""
    x0, y0 = donde; w, h = cuadros[0].size
    xx, yy = np.meshgrid(np.arange(w) + x0 + .5, np.arange(h) + y0 + .5)
    k = np.clip((limite - np.hypot(xx - 227, yy - 227))/6, 0, 1)
    som = Image.new("L", (454, 454), 0); ImageDraw.Draw(som).ellipse([66, 209, 146, 245], fill=215)     # sombra bajo la bateria
    som = np.array(som.filter(ImageFilter.GaussianBlur(6)).crop((x0, y0, x0 + w, y0 + h)), np.float32)[..., None]/255
    out = []
    for c in cuadros:
        a = np.array(c); a[..., :3] = oscurecer(a[..., :3], x0, y0); a[..., :3] = (a[..., :3]*(1 - som) + np.array([14, 6, 18])*som).astype(np.uint8); a[..., 3] = (a[..., 3]*k).astype(np.uint8); a[a[..., 3] == 0] = 0; out.append(Image.fromarray(a, "RGBA"))
    cajas = out[0].getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()      # sin el halo mas tenue: ahorra memoria
    return [c.crop(cajas) for c in out], (x0 + cajas[0], y0 + cajas[1])

def panel(meses, dias):
    g = Image.new("RGBA", (454*K, 454*K), (0, 0, 0, 0))
    for k, t in enumerate(meses.split()): curvo(g, t, TM, k*30 + 15, RM, ORO_)
    for k, t in enumerate(dias.split()): curvo(g, t, TD, k*360/7, RD, PLATA)
    return PL.aligerar(g.resize((454, 454), Image.LANCZOS), 8)    # solo las letras: el fondo es una capa aparte

RELLENOS = ((168, 114, 14), (168, 114, 14))                   # casillas doradas del mes y del dia

def marca(centro, R, medio, alto, dato, relleno):
    """casilla de color que gira con el mes o el dia: se dibuja en su posicion para el valor 0"""
    g = Image.new("RGBA", (454*K, 454*K), (0, 0, 0, 0)); d = ImageDraw.Draw(g); c = centro - 90
    def punto(r, a): return (227*K + r*K*math.cos(math.radians(a)), 227*K + r*K*math.sin(math.radians(a)))
    r0, r1 = R - alto, R + alto
    lados = [c - medio + 2*medio*i/40 for i in range(41)]
    d.polygon([punto(r1, a) for a in lados] + [punto(r0, a) for a in lados[::-1]], fill=relleno + (255,))
    g = g.resize((454, 454), Image.LANCZOS)
    x0, y0, x1, y1 = g.getbbox(); x0, x1 = min(x0, 226), max(x1, 228)          # el eje queda dentro del ancho y del alto
    return ([g.crop((x0, y0, x1, 228))], [(227, 227)], ("mano", 227 - x0, 227 - y0, dato, 360))

def centrado(t, fuente, color, w, h):
    antes = PL.TINTA; PL.TINTA = color; im = PL.oro(t, fuente, w, h); PL.TINTA = antes
    return im

def capas():
    base = cielo(); soles, donde = PL.soles()
    base.alpha_composite(soles[0], donde)                      # Sol quieto en el fondo
    a = np.array(base); a[..., :3] = oscurecer(a[..., :3], 0, 0); base = Image.fromarray(a, "RGBA")
    dentro, donde2 = sol_por_dentro(soles, donde)
    paneles = [panel(m, d) for m, d in IDIOMAS]
    fondo = PL.aligerar(base, 8)
    letra = PL.cinzel(46*4); ad = PL.ancho(letra, "0123456789") - 3
    dias = [centrado(str(i), letra, (246, 247, 251), ad, 58) for i in range(10)]
    meses = [centrado("%02d" % max(i, 1), letra, (240, 208, 142), 2*ad + 6, 58) for i in range(13)]
    com, eje = PL.cometa(169); cx0, _, cx1, _ = com.getbbox(); cx0, cx1 = min(cx0, eje[0] - 1), max(cx1, eje[0] + 1)     # recortado: ahorra memoria
    com = com.crop((cx0, 0, cx1, 228)); eje = (eje[0] - cx0, eje[1])
    horas = PL.digitos(10, PL.HORA_, PL.HW, PL.HH); lunas = [PL.luna_en_orbita(k) for k in range(8)]; lado = lunas[0].width
    xs = [227 - 2*PL.HW - PL.PUNTOS, 227 - PL.HW - PL.PUNTOS, 227 + PL.PUNTOS, 227 + PL.HW + PL.PUNTOS]; yh = PL.YHORA - PL.HH//2; tx, ty = PL.TIERRA
    return [([fondo], [(0, 0)], None),
            (dentro*2, [donde2], 64),                           # 5 imagenes del Sol, dos vueltas cada 10 segundos
            marca(-15, RM, 14, 11.5, 118, RELLENOS[0]),         # enero = 1 -> 15 grados
            marca(0, RD, 23, 12.5, 156, RELLENOS[1]),
            (paneles, [(0, 0)], 86),                            # solo las letras: un panel por idioma
            (PL.tierras(), [(tx - 48, ty - 48)], 64),
            (lunas, [(tx - lado//2, ty - lado//2)], 116),
            (dias[:4], [(XDIA - ad, FY - 29)], 70), (dias, [(XDIA, FY - 29)], 71), (meses, [(XMES - ad - 3, FY - 29)], 51),
            (horas[:3], [(xs[0], yh)], 59), (horas, [(xs[1], yh)], 60), (horas[:6], [(xs[2], yh)], 61), (horas, [(xs[3], yh)], 62),
            ([PL.rayo(k) for k in range(11)], [(PL.X_RAYO, PL.YBAT - PL.ALTO_RAYO//2)], 54),
            (PL.digitos(10, PL.BAT_, PL.DW, PL.DH), [(PL.X_NUM, PL.YBAT)], ("numero", 9)),
            ([com], [(227, 227)], ("mano", eje[0], eje[1], 154, 360)),
            ([None], [(127, 135)], ("zona", 19, 200, 180))]


def armar(ruta):
    cs = capas(); constructor.construir(ruta, cs, "Planetario V2", Image.new("RGBA", (454, 454), (0, 0, 0, 255)))
    constructor.construir(ruta, cs, "Planetario V2", visor.cara(visor.leer(ruta), 10, 9, 25))


if __name__ == "__main__":
    ruta = destino("PlanetarioV2"); armar(ruta); terminar(ruta)
