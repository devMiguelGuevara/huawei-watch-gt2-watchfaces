"""Agente MG: pantalla de vigilancia con un agente encubierto. Al tocar se abren cuatro expedientes de ciudades.

Formato 2, con todas las capas en el fondo (en_fondo=True). Datos: 59 a 62 hora, 52/70/71/51 fecha, 2 pulso, 9 bateria, 0 pasos,
65 a 69 barra de pasos, 157 barra de pulso (arco), 86 pantalla que cambia al tocar y zonas que abren mensajes, brujula y musica.
Uso, desde codigo/:  python -m caras.agente_mg [carpeta]

Autor: Miguel Guevara (devMiguelGuevara)
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from caras.comun import destino, terminar
from hwt import constructor, visor
from hwt.arte import AGENTE, fuente, fuente_sistema

V, VC, VO = (96, 232, 112), (190, 255, 196), (70, 196, 92)             # verdes de la pantalla
ROJO, AMARILLO, AZUL = (255, 110, 100), (252, 200, 40), (110, 190, 255)
CAJA = (108, 84, 346, 338); W, H = 214, 152; POS = (120, 148)          # marco verde y ventana que cambia al tocar


def vacio(w, h): return Image.new("RGBA", (w, h), (0, 0, 0, 0))
def lleno(c, w=454, h=454): return Image.new("RGBA", (w, h), c + (255,))
def rotulo(t, fuente, color, w, h, brillo=0):
    g = vacio(w, h)
    if brillo:
        halo = vacio(w, h); ImageDraw.Draw(halo).text((w/2, h/2), t, font=fuente, fill=color + (255,), anchor="mm")
        halo = halo.filter(ImageFilter.GaussianBlur(brillo)); g.alpha_composite(halo); g.alpha_composite(halo)
    ImageDraw.Draw(g).text((w/2, h/2), t, font=fuente, fill=color + (255,), anchor="mm"); return g


# ---------- letra de pixeles ----------
_F = ("A 01110 10001 10001 11111 10001 10001 10001|B 11110 10001 10001 11110 10001 10001 11110|C 01110 10001 10000 10000 10000 10001 01110|"
 "D 11110 10001 10001 10001 10001 10001 11110|E 11111 10000 10000 11110 10000 10000 11111|F 11111 10000 10000 11110 10000 10000 10000|"
 "G 01110 10001 10000 10111 10001 10001 01111|H 10001 10001 10001 11111 10001 10001 10001|I 01110 00100 00100 00100 00100 00100 01110|"
 "J 00111 00010 00010 00010 00010 10010 01100|L 10000 10000 10000 10000 10000 10000 11111|M 10001 11011 10101 10101 10001 10001 10001|"
 "N 10001 11001 10101 10011 10001 10001 10001|O 01110 10001 10001 10001 10001 10001 01110|P 11110 10001 10001 11110 10000 10000 10000|"
 "R 11110 10001 10001 11110 10100 10010 10001|S 01111 10000 10000 01110 00001 00001 11110|T 11111 00100 00100 00100 00100 00100 00100|"
 "U 10001 10001 10001 10001 10001 10001 01110|V 10001 10001 10001 01010 01010 00100 00100|X 10001 10001 01010 00100 01010 10001 10001|K 10001 10010 10100 11000 10100 10010 10001|W 10001 10001 10001 10101 10101 11011 10001|Z 11111 00001 00010 00100 01000 10000 11111|Q 01110 10001 10001 10001 10101 10010 01101|- 00000 00000 00000 11111 00000 00000 00000|Y 10001 10001 01010 00100 00100 00100 00100|"
 "0 01110 10001 10011 10101 11001 10001 01110|1 00100 01100 00100 00100 00100 00100 01110|2 01110 10001 00001 00110 01000 10000 11111|"
 "3 11110 00001 00001 01110 00001 00001 11110|4 00010 00110 01010 10010 11111 00010 00010|5 11111 10000 11110 00001 00001 10001 01110|"
 "6 00110 01000 10000 11110 10001 10001 01110|7 11111 00001 00010 00100 01000 01000 01000|8 01110 10001 10001 01110 10001 10001 01110|"
 "9 01110 10001 10001 01111 00001 00010 01100|: 00000 00100 00100 00000 00100 00100 00000")
BITS = {t[0]: t[2:].split() for t in _F.split("|")}
def px(t, k, color, sombra=None, ancho=None):
    w = len(t)*6*k; g = vacio(ancho or w, 8*k); d = ImageDraw.Draw(g); x0 = ((ancho or w) - w)//2
    for dx, c in ((1, sombra), (0, color)):
        if c is None: continue
        for n, ch in enumerate(t):
            for y, fila in enumerate(BITS.get(ch, [])):
                for x, b in enumerate(fila):
                    if b == "1":
                        X, Y = x0 + (n*6 + x + dx)*k, (y + dx)*k; d.rectangle([X, Y, X+k-1, Y+k-1], fill=c + (255,))
    return g
def texto(lienzo, t, cx, y, k, color, sombra=None):
    g = px(t, k, color, sombra); lienzo.alpha_composite(g, (cx - g.width//2, y))

DIAS = ["DOMINGO", "LUNES", "MARTES", "MIERCOLES", "JUEVES", "VIERNES", "SABADO", "DOMINGO"]       # 0 = relleno
MESES = ["ENE", "ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]


ICONO = 40
def icono(tipo):
    K = 4; g = vacio(28*K, 28*K); d = ImageDraw.Draw(g); c = VC + (255,); w = 2*K
    if tipo == "msg":
        d.rectangle([5*K, 8*K, 23*K, 20*K], outline=c, width=w); d.line([5*K, 8*K, 14*K, 15*K, 23*K, 8*K], fill=c, width=w)
    elif tipo == "brujula":
        d.ellipse([5*K, 5*K, 23*K, 23*K], outline=c, width=w)
        d.polygon([(14*K, 8*K), (17.5*K, 14*K), (10.5*K, 14*K)], fill=(255, 96, 88, 255))
        d.polygon([(14*K, 20*K), (17.5*K, 14*K), (10.5*K, 14*K)], fill=c)
    elif tipo == "musica":
        d.ellipse([6*K, 17*K, 13*K, 23*K], fill=c); d.ellipse([15*K, 15*K, 22*K, 21*K], fill=c)
        d.line([12.5*K, 20*K, 12.5*K, 7*K, 21.5*K, 5*K, 21.5*K, 18*K], fill=c, width=2*K, joint="curve")
    d.rounded_rectangle([0, 0, 28*K-1, 28*K-1], 3*K, outline=VO + (255,), width=K)
    return g.resize((ICONO, ICONO), Image.LANCZOS)



# ---------- barras laterales ----------
def pol(r, a): return (227*3 + r*3*math.cos(math.radians(a)), 227*3 + r*3*math.sin(math.radians(a)))
def mezcla(paradas, t):
    i = min(int(t*(len(paradas)-1)), len(paradas)-2); u = t*(len(paradas)-1) - i
    return tuple(int(a + (b-a)*u) for a, b in zip(paradas[i], paradas[i+1]))
VIDA = [(252, 224, 40), (244, 112, 0), (206, 24, 16)]; ESCUDO = [(140, 232, 255), (36, 116, 232), (30, 30, 168)]
def arco(n, derecha, solo_luz=True):
    """n segmentos encendidos, de abajo hacia arriba"""
    g = vacio(454*3, 454*3); d = ImageDraw.Draw(g)
    for i in range(10):
        a0 = 50 - (i+1)*10 if derecha else 130 + i*10
        col = mezcla(ESCUDO if derecha else VIDA, i/9)
        if i >= n:
            if solo_luz: continue
            col = tuple(c//6 for c in col)
        r0, r1 = 162, 216 - abs(i-4.5)*2.2
        aa = np.linspace(a0 + 1.1, a0 + 8.9, 8)
        d.polygon([pol(r1, a) for a in aa] + [pol(r0, a) for a in aa[::-1]], fill=col + (255,))
    return g.resize((454, 454), Image.LANCZOS)


UMBRALES = [1, 5, 20, 50, 150, 400, 1000, 2500, 6000, 10000]      # pasos con los que se enciende cada segmento (casi logaritmico)
PULSO_BAJO, PULSO_ALTO, PULSO_MAX = 50, 121, 255                  # ajusta los dos primeros a tu rango; el reloj entrega pulso/255


def nivel(n): return sum(1 for u in UMBRALES if n >= u)

def barra_pulso(izq):
    """arco lleno segun el pulso, dentro de un widget de pulso (dato 11); PULSO_BAJO cae en el segmento de abajo y PULSO_ALTO en el de arriba"""
    r0, r1 = 100*PULSO_BAJO/PULSO_MAX, 100*PULSO_ALTO/PULSO_MAX
    barrido = 100*100/(r1 - r0); ini = round(220 - barrido*r0/100); fin = round(ini + barrido)
    lit = vacio(228, 342); lit.alpha_composite(izq[10], (0, 0))
    return ([lit], [(0, 0)], ("arcoz", 11, dict(rect=(0, 56, 228, 342), centro=(227, 171), radio=189, ancho=60, ini=ini, fin=fin, valor=157)))


def barra_pasos(der, pos):
    """cinco capas, una por digito de los pasos: cada digito enciende los segmentos de su valor (10^posicion x digito); gana el mayor"""
    salida = []
    for p, dato in enumerate((65, 66, 67, 68, 69)):                  # unidades, decenas, centenas, millares, decenas de millar
        salida.append(([der[nivel(d * 10**p)] for d in range(10)], [pos], dato))
    return salida



# ---------- pantallas ----------
def tinte(gris, brillo=1.0):
    """gris -> verde de pantalla, con lineas de barrido"""
    a = np.asarray(gris.convert("L")).astype(np.float32)/255*brillo
    lo, hi = np.array((4, 34, 14), np.float32), np.array((150, 245, 160), np.float32)
    rgb = lo + (hi - lo)*np.clip(a, 0, 1)[..., None]; rgb[::4] *= .72
    return Image.fromarray(np.dstack([rgb, np.full(a.shape, 255)]).astype(np.uint8), "RGBA")


def silueta():
    """pantalla inicial: el agente a contraluz, en verde"""
    S = 4; g = Image.new("L", (W*S, H*S), 40); d = ImageDraw.Draw(g); c = W*S/2
    d.ellipse([c - 62*S, -10*S, c + 62*S, 114*S], fill=70)                                  # luz detras
    g = g.filter(ImageFilter.GaussianBlur(14*S)); d = ImageDraw.Draw(g)
    d.ellipse([c - 30*S, 14*S, c + 30*S, 88*S], fill=4)                                     # cabeza
    d.polygon([(c - 15*S, 72*S), (c + 15*S, 72*S), (c + 17*S, 100*S), (c - 17*S, 100*S)], fill=4)
    d.polygon([(c - 80*S, H*S), (c - 66*S, 112*S), (c - 18*S, 94*S), (c + 18*S, 94*S), (c + 66*S, 112*S), (c + 80*S, H*S)], fill=4)
    d.polygon([(c - 17*S, 96*S), (c, 140*S), (c + 17*S, 96*S)], fill=150)                   # camisa
    d.polygon([(c - 13*S, 100*S), (c, 106*S), (c - 13*S, 113*S)], fill=4); d.polygon([(c + 13*S, 100*S), (c, 106*S), (c + 13*S, 113*S)], fill=4)  # corbatin
    return tinte(g.resize((W, H), Image.LANCZOS))


# (archivo, nombre, pais, sello y su letra, texto de la pestana y su letra)
CIUDADES = [("london", "LONDON", "ENGLAND", "TOP SECRET", "arialbd.ttf", "CASE", "arialbd.ttf"),
            ("paris", "PARIS", "FRANCE", "CONFIDENTIEL", "arialbd.ttf", "DOSSIER", "arialbd.ttf"),
            ("tokyo", "TOKYO", "JAPAN", "\u6975\u79d8", "YuGothB.ttc", "\u6771\u4eac", "YuGothB.ttc"),
            ("moscow", "MOSCOW", "RUSSIA", "\u0421\u0415\u041a\u0420\u0415\u0422\u041d\u041e", "arialbd.ttf", "\u041c\u041e\u0421\u041a\u0412\u0410", "arialbd.ttf")]


def efecto_tenue(im):
    """el efecto de la pantalla del agente: bordes apagados y lineas de barrido"""
    w, h = im.size
    mk = Image.new("L", (w, h), 0); ImageDraw.Draw(mk).ellipse([-w*.12, -h*.2, w*1.12, h*1.2], fill=255); mk = mk.filter(ImageFilter.GaussianBlur(16))
    im = Image.composite(ImageEnhance.Color(im).enhance(.6), Image.new("RGB", (w, h), (6, 30, 14)), mk).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, h, 4): d.line([0, y, w, y], fill=(0, 20, 6, 105))
    return im


def letras(partes, color):
    """partes: [(texto, fuente, tamano)] en una sola linea, suavizadas"""
    S = 4; fs = [(t, fuente_sistema(n, z*S, "Orbitron")) for t, n, z in partes if t]
    ancho = int(sum(f.getlength(t) for t, f in fs) + (len(fs) - 1)*7*S) + 4*S
    g = Image.new("RGBA", (ancho, 22*S), color + (0,)); d = ImageDraw.Draw(g); x = 2*S
    for t, f in fs: d.text((x, 11*S), t, font=f, fill=color + (255,), anchor="lm"); x += f.getlength(t) + 7*S
    return g.resize((ancho//S, 22), Image.LANCZOS)


def abrir_foto(nombre):
    """arte/agente/<nombre>.jpg o .png; si no hay foto, un recuadro para poner la tuya"""
    for ext in (".jpg", ".png"):
        if os.path.exists(AGENTE + nombre + ext):
            return Image.open(AGENTE + nombre + ext).convert("RGB")
    g = Image.new("RGB", (600, 340), (92, 104, 98))
    ImageDraw.Draw(g).text((300, 170), "TU FOTO", font=fuente("Orbitron", 80, 700), fill=(232, 236, 228), anchor="mm")
    return g


def expediente(k):
    """carpeta del caso k: foto con clip, sello en el idioma del lugar y nombre de la ciudad"""
    archivo, ciudad, pais, sello_txt, sello_f, local, local_f = CIUDADES[k]; S = 3
    papel, borde, tinta = (206, 172, 112), (150, 116, 66), (52, 36, 20)
    g = Image.new("RGBA", (W*S, H*S), (6, 46, 18, 255)); d = ImageDraw.Draw(g)
    R = lambda b, r, f, o=None: d.rounded_rectangle([v*S for v in b], r*S, fill=f, outline=o, width=S*2 if o else 1)
    R((6, 2, 110, 26), 6, papel, borde); R((2, 16, W - 3, H - 2), 8, papel, borde)        # pestana y carpeta
    g = g.resize((W, H), Image.LANCZOS)
    rot = letras([(local, local_f, 13), ("%03d" % (k + 1), "arialbd.ttf", 13)], tinta)
    g.alpha_composite(rot, (6 + (104 - rot.width)//2, -1))
    im = ImageOps.fit(abrir_foto(archivo), (172, 90), Image.LANCZOS, centering=(.5, .45))
    im = ImageEnhance.Contrast(im).enhance(1.25).filter(ImageFilter.GaussianBlur(.5))
    im = efecto_tenue(im)
    marco = Image.new("RGBA", (180, 98), (246, 242, 232, 255)); marco.paste(im, (4, 4))
    marco = marco.rotate(2, Image.BICUBIC, expand=True); g.alpha_composite(marco, ((W - marco.width)//2, 24))
    d = ImageDraw.Draw(g)
    d.rounded_rectangle([22, 17, 30, 44], 4, outline=(214, 218, 226, 255), width=2); d.rounded_rectangle([25, 22, 28, 38], 1, outline=(150, 156, 166, 255), width=1)   # clip
    t = letras([(sello_txt, sello_f, 12)], (190, 26, 20))
    sello = Image.new("RGBA", (t.width + 6, 17), (248, 236, 218, 255)); sello.alpha_composite(t, (3, -3)); ImageDraw.Draw(sello).rectangle([0, 0, sello.width - 1, 16], outline=(190, 26, 20, 255), width=2)
    sello = sello.rotate(4, Image.BICUBIC, expand=True); g.alpha_composite(sello, (W - sello.width - 4, 2))
    nombre = letras([(ciudad + ", " + pais, "arialbd.ttf", 15)], tinta)
    g.alpha_composite(nombre, ((W - nombre.width)//2, H - 24))
    return g


def redondear(im):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 10, fill=255)
    g = im.convert("RGBA"); g.putalpha(Image.composite(g.getchannel("A"), Image.new("L", im.size, 0), m)); return g


# ---------- la cara ----------
def capas():
    izq = [arco(k, False).crop((0, 56, 128, 398)) for k in range(11)]; der = [arco(k, True).crop((326, 56, 454, 398)) for k in range(11)]
    fondo = lleno((0, 0, 0))
    for x0, x1, derecha in ((0, 105, False), (349, 454, True)):                       # segmentos apagados
        fondo.alpha_composite(arco(0, derecha, False).crop((x0, 56, x1, 398)), (x0, 56))
    texto(fondo, "AGENTE MG", 227, 44, 3, VC)
    ImageDraw.Draw(fondo).rounded_rectangle(CAJA, 18, fill=(6, 46, 18), outline=VO, width=4)
    for k, tipo in enumerate(("msg", "brujula", "musica")): fondo.alpha_composite(icono(tipo), (147 + 60*k, 342))
    for t, cx, col in (("PULSO", 150, ROJO), ("BAT", 227, AMARILLO), ("PASOS", 304, AZUL)): texto(fondo, t, cx, 390, 2, col)

    fc = fuente("Orbitron", 46, 600); hora = [rotulo(str(i), fc, VC, 34, 54, brillo=3) for i in range(10)]
    def digitos(color): return [px(str(i), 2, color) for i in range(10)]
    def palabra(t): return px(t, 2, V, ancho=40)
    cs = [([fondo], [(0, 0)], None)]
    cs += [(hora[:n], [(x, 92)], dato) for x, n, dato in ((152, 3, 59), (186, 10, 60), (234, 6, 61), (268, 10, 62))]
    cs += [([rotulo(":", fc, VC, 14, 54, brillo=3)], [(220, 92)], "encima"),
           ([palabra(d[:3]) for d in DIAS], [(167, 310)], 52), (digitos(V)[:4], [(215, 310)], 70), (digitos(V), [(227, 310)], 71), ([palabra(m) for m in MESES], [(247, 310)], 51),
           (digitos(ROJO), [(150, 416)], ("numero", 2)), (digitos(AMARILLO), [(227, 416)], ("numero", 9)), (digitos(AZUL), [(304, 416)], ("numero", 0))]
    bb = der[10].getbbox()                                                            # recortada: ahorra memoria
    cs += [barra_pulso(izq)] + barra_pasos([im.crop(bb) for im in der], (326 + bb[0], 56 + bb[1]))
    paneles = [redondear(silueta())] + [redondear(expediente(k)) for k in range(4)]     # 5 en total: los estados del dato 86
    cs += [(paneles, [POS], 86), ([None], [(120, 122)], ("zona", 19, 214, 200))]
    return cs + [([None], [(x, 336)], ("zona", app, 56, 52)) for x, app in ((139, 18), (199, 37), (259, 36))]


def armar(ruta):
    cs = capas(); constructor.construir(ruta, cs, "Agente MG", lleno((0, 0, 0)), en_fondo=True)
    abierta = visor.leer(ruta)
    constructor.construir(ruta, cs, "Agente MG", [visor.cara(abierta, 10, 9, toque=k) for k in range(5)], en_fondo=True)


if __name__ == "__main__":
    ruta = destino("AgenteMG"); armar(ruta); terminar(ruta)
