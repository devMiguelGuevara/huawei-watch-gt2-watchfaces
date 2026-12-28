"""Tablero V5: la hora escondida entre decenas de numeros. Al tocar cambia el escondite.

Formato 2. Datos: 59 a 62 (los cuatro digitos encendidos, que se leen de arriba abajo) y 86 (cinco fondos).
Cada fondo esta hecho de numeros de verdad y numeros falsos del mismo material, para que la hora se esconda.
Uso, desde codigo/:  python -m caras.tablero_v5 [carpeta]

Autor: Miguel Guevara (devMiguelGuevara)
"""
import colorsys
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from caras.comun import destino, terminar
from hwt import constructor, visor
from hwt.arte import fuente

S = 4                                             # suavizado
LADO = 88                                         # lado del cuadro de cada numero encendido
GRUPOS = ((0, 7, 3, 59), (7, 23, 10, 60), (23, 33, 6, 61), (33, 48, 10, 62))      # (desde, hasta, cifras, dato)
COLORES = ((255, 30, 30), (255, 232, 0), (0, 255, 120), (30, 205, 255))           # rojo, amarillo, verde, celeste: HH:MM
FILAS = (62, 116, 171, 227, 283, 338, 392)


def color(h, s, v): return tuple(int(c*255) for c in colorsys.hsv_to_rgb(h, s, v))


# ---------------------------------------------------------------- donde va cada numero
def sorteo():
    """48 sitios sueltos y, para cada digito de la hora, el sitio de cada cifra"""
    rng = random.Random(11); sitios = []
    for y, n in zip(FILAS, (5, 7, 8, 8, 8, 7, 5)):
        for i in range(n): sitios.append((227 + (i - (n-1)/2)*50 + rng.uniform(-5, 5), y + rng.uniform(-7, 7)))
    grupos = []
    for a, b, n, dato in GRUPOS:
        ks = rng.sample(range(a, b), n)
        grupos.append((dato, ks))
    return sitios, grupos


SITIOS, _GRUPOS_0 = sorteo()
CUARTO = np.array([(x >= 227) + 2*(y >= 227) for x, y in SITIOS])           # 0 ↖  1 ↗  2 ↙  3 ↘
HORAS = [(h, m) for h in range(1, 13) for m in range(60)]
VALORES = np.array([(h//10, h % 10, m//10, m % 10) for h, m in HORAS])



def medir(grupos):
    cuartos = np.stack([CUARTO[np.array(ks)][VALORES[:, i]] for i, (_, ks) in enumerate(grupos)], axis=1)
    n = np.stack([(cuartos == q).sum(axis=1) for q in range(4)], axis=1)
    izq, arriba = n[:, 0] + n[:, 2], n[:, 0] + n[:, 1]
    return n, izq, arriba

def nota(grupos):
    n, izq, arriba = medir(grupos)
    return ((n - 1.0)**2).sum(axis=1).mean() + 2*((izq - 2.0)**2).mean() + ((arriba - 2.0)**2).mean() + (np.abs(n.mean(axis=0) - 1)).sum()*4


def buscar():
    """cada cifra sigue saliendo en su franja (se lee en el mismo orden); solo se cambia en que sitio de la franja"""
    rng = random.Random(3); grupos = _GRUPOS_0; mejor = nota(grupos)
    for _ in range(30000):
        g = rng.randrange(4); a, b, n, dato = GRUPOS[g]; ks = list(grupos[g][1])
        i = rng.randrange(n); nuevo = rng.randrange(a, b)
        if nuevo in ks: j = ks.index(nuevo); ks[i], ks[j] = ks[j], ks[i]
        else: ks[i] = nuevo
        prueba = list(grupos); prueba[g] = (dato, ks); v = nota(prueba)
        if v < mejor: grupos, mejor = prueba, v
    return grupos


REPARTO = buscar()                                # la hora queda repartida por igual entre los cuatro cuartos


def cifras():
    rng = random.Random(11); de_la_hora = {k: c for _, ks in REPARTO for c, k in enumerate(ks)}
    return [de_la_hora.get(k, rng.randrange(10)) for k in range(len(SITIOS))]


CIFRAS = cifras()

# trazos de cada cifra en un cuadro de 18 x 22 (misma traza cuadrada que la letra de la hora)
L, R, A, M, B = -9, 9, -11, 0, 11
TRAZOS = {0: [[(L, A), (R, A), (R, B), (L, B), (L, A)]], 1: [[(-3, A + 5), (3, A), (3, B)]], 2: [[(L, A), (R, A), (R, M), (L, M), (L, B), (R, B)]],
          3: [[(L, A), (R, A), (R, B), (L, B)], [(L + 3, M), (R, M)]], 4: [[(L, A), (L, M + 2), (R, M + 2)], [(R - 2, A), (R - 2, B)]],
          5: [[(R, A), (L, A), (L, M), (R, M), (R, B), (L, B)]], 6: [[(R, A), (L, A), (L, B), (R, B), (R, M), (L, M)]], 7: [[(L, A), (R, A), (R, B)]],
          8: [[(L, A), (R, A), (R, B), (L, B), (L, A)], [(L, M), (R, M)]], 9: [[(R, M), (L, M), (L, A), (R, A), (R, B), (L, B)]]}

def falso(rng):
    """algo que parece un numero y no lo es: una cifra en espejo, al reves o con trazos cambiados"""
    base = TRAZOS[rng.choice((2, 3, 4, 5, 6, 7, 9))]; modo = rng.choice(("espejo", "vuelta", "corto", "mezcla", "mezcla"))
    if modo == "espejo": return [[(-x, y) for x, y in t] for t in base]
    if modo == "vuelta": return [[(x, -y) for x, y in t] for t in base]
    if modo == "corto": return [base[0][1:]] + base[1:] if len(base[0]) > 3 else [[(x, -y) for x, y in t] for t in base]
    seg = [[(L, A), (R, A)], [(R, A), (R, M)], [(R, M), (R, B)], [(L, B), (R, B)], [(L, M), (L, B)], [(L, A), (L, M)], [(L, M), (R, M)]]
    return rng.sample(seg, rng.choice((4, 5)))

def puestos():
    """sitios de los falsos: a medio camino entre dos numeros de la misma fila y en los extremos"""
    filas = {}
    for x, y in SITIOS: filas.setdefault(min(FILAS, key=lambda f: abs(f - y)), []).append((x, y))
    out = []
    for fila in filas.values():
        fila.sort(); out += [((a[0] + b[0])/2, (a[1] + b[1])/2) for a, b in zip(fila, fila[1:])]
        out += [(fila[0][0] - 25, fila[0][1]), (fila[-1][0] + 25, fila[-1][1])]
    return [(x, y) for x, y in out if math.hypot(x - 227, y - 227) < 208]

# ---------- estilos: monton de piezas + "numeros" hechos con esas mismas piezas ----------
VIVOS = [(214, 40, 40), (240, 130, 30), (246, 204, 36), (36, 150, 70), (28, 104, 190), (30, 170, 190), (232, 232, 226), (210, 80, 160), (120, 70, 170)]
def punto(d, p, r, col): d.ellipse([p[0] - r*S, p[1] - r*S, p[0] + r*S, p[1] + r*S], fill=col)
def tono(c, k): return tuple(max(0, min(255, int(v*k))) for v in c[:3]) + (255,)
def rect_(cx, cy, w, h, a):
    c, s_ = math.cos(a), math.sin(a)
    return [(cx + x*c - y*s_, cy + x*s_ + y*c) for x, y in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))]
def a_lo_largo(trazos, x, y, k, paso):
    """puntos (x, y, angulo) repartidos por los trazos de una cifra, en el lienzo grande"""
    for t in trazos:
        p = [((x + px*k)*S, (y + py*k)*S) for px, py in t]
        for a, b in zip(p, p[1:]):
            largo = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(largo/(paso*S)))
            for i in range(n):
                u = (i + .5)/n; yield a[0] + (b[0] - a[0])*u, a[1] + (b[1] - a[1])*u, math.atan2(b[1] - a[1], b[0] - a[0])

def ladrillo(d, x, y, a, col, w=26, h=14):
    d.polygon(rect_(x + 2.5*S, y + 3*S, w*S, h*S, a), fill=(0, 0, 0, 200)); d.polygon(rect_(x, y, w*S, h*S, a), fill=col, outline=tono(col, 1.35), width=S)
    for u in (-w/4, w/4):
        q = (x + u*S*math.cos(a), y + u*S*math.sin(a)); punto(d, (q[0] + S, q[1] + S), 4.4, tono(col, .55)); punto(d, q, 4.2, tono(col, 1.2))

def bloques(d, rng):
    for _ in range(620): ladrillo(d, rng.uniform(0, 454)*S, rng.uniform(0, 454)*S, rng.uniform(0, math.pi), rng.choice(VIVOS) + (255,))
def bloques_cifra(d, t, x, y, k, rng):
    col = rng.choice(VIVOS) + (255,)
    trazo_solido(d, t, x, y, k, col, 8)
    for px, py, a in a_lo_largo(t, x, y, k, 9): punto(d, (px, py), 2.6, tono(col, 1.3))

def trazo_solido(d, t, x, y, k, col, ancho):
    """cifra de trazos limpios: borde oscuro, color y filo claro"""
    ps_ = [[((x + px*k)*S, (y + py*k)*S) for px, py in tr] for tr in t]
    for extra, c, dx in ((4, (0, 0, 0, 235), 1), (0, col, 0)):
        for p in ps_:
            d.line([(u + dx*S, v + dx*S) for u, v in p], fill=c, width=int((ancho + extra)*S), joint="curve")
            for q in (p[0], p[-1]): punto(d, (q[0] + dx*S, q[1] + dx*S), (ancho + extra)/2, c)

def rompecabezas(d, rng):
    L = 34; n = 454//L + 2; salen = {}
    def borde(p0, p1, sale):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; nx, ny = -dy, dx; r = [p0]
        for i in range(11):
            t = math.pi*i/10; u = .5 - .17*math.cos(t); v = .24*math.sin(t)*sale
            r.append((p0[0] + dx*u + nx*v, p0[1] + dy*u + ny*v))
        return r
    esq = {(i, j): ((i*L - 14 + rng.uniform(-2, 2))*S, (j*L - 14 + rng.uniform(-2, 2))*S) for i in range(n + 1) for j in range(n + 1)}
    for i in range(n + 1):
        for j in range(n + 1): salen[(i, j, 0)] = rng.choice((-1, 1)); salen[(i, j, 1)] = rng.choice((-1, 1))
    antes = None
    for j in range(n):
        for i in range(n):
            col = rng.choice([c for c in VIVOS[:6] + VIVOS[7:] if c != antes]); antes = col
            p = (borde(esq[i, j], esq[i + 1, j], salen[i, j, 0]) + borde(esq[i + 1, j], esq[i + 1, j + 1], salen[i + 1, j, 1])
                 + list(reversed(borde(esq[i, j + 1], esq[i + 1, j + 1], salen[i, j + 1, 0])))[:-1] + list(reversed(borde(esq[i, j], esq[i, j + 1], salen[i, j, 1])))[:-1])
            d.polygon(p, fill=col + (255,)); d.line(p + p[:1], fill=(8, 8, 12, 255), width=int(2.2*S), joint="curve")
def rompecabezas_cifra(d, t, x, y, k, rng):
    col = rng.choice(VIVOS[:6] + VIVOS[7:]) + (255,)
    trazo_solido(d, t, x, y, k, col, 6.5)
    for tr in t[:1]:                                              # un saliente de ficha a media barra
        (ax, ay), (bx, by) = tr[0], tr[1]; q = ((x + (ax + bx)/2*k)*S, (y + (ay + by)/2*k)*S)
        punto(d, q, 5.6, (0, 0, 0, 235)); punto(d, q, 4.2, col)

ORO, PISTA = (232, 196, 92, 255), (96, 214, 116, 255)

def circuito(d, rng):
    """placa de circuito verde: pistas en 45 grados, puntos de soldadura, chips con patas y piezas pequenas"""
    d.rectangle([0, 0, 454*S, 454*S], fill=(14, 104, 58, 255))
    for _ in range(70):                                           # buses de tres pistas paralelas
        x, y = rng.randrange(-20, 454, 10), rng.randrange(-20, 454, 10); l = rng.randrange(30, 90, 10); m = rng.choice((-1, 1))*rng.choice((14, 22)); n = rng.randrange(20, 60, 10); v = rng.random() < .5
        for k in range(3):
            p = [(x, y + 6*k), (x + l, y + 6*k), (x + l + abs(m), y + 6*k + m), (x + l + abs(m) + n, y + 6*k + m)]
            p = [((b_ if v else a_)*S, (a_ if v else b_)*S) for a_, b_ in p]; d.line(p, fill=(46, 158, 82, 255), width=int(2.2*S), joint="curve")
            for q in (p[0], p[-1]): punto(d, q, 2.8, ORO); punto(d, q, 1.2, (8, 50, 28, 255))
    for _ in range(26):                                           # chips con patas
        x, y = rng.uniform(10, 444)*S, rng.uniform(10, 444)*S; w, h = rng.choice(((30, 30), (34, 18), (22, 22)))
        for u in range(-w//2 + 4, w//2, 6):
            for v in (-1, 1): d.rectangle([x + (u - 1.4)*S, y + (v*(h/2 + 4) - 3)*S, x + (u + 1.4)*S, y + (v*(h/2 + 4) + 3)*S], fill=(210, 214, 206, 255))
        d.rectangle([x - w/2*S, y - h/2*S, x + w/2*S, y + h/2*S], fill=(16, 20, 20, 255), outline=(70, 80, 78, 255), width=S)
        punto(d, (x - (w/2 - 5)*S, y - (h/2 - 5)*S), 1.8, (150, 160, 155, 255))
    for _ in range(150):                                          # resistencias y condensadores
        x, y, a = rng.uniform(0, 454)*S, rng.uniform(0, 454)*S, rng.choice((0, math.pi/2))
        d.polygon(rect_(x, y, 12*S, 6*S, a), fill=(214, 216, 208, 255)); d.polygon(rect_(x, y, 6*S, 6*S, a), fill=rng.choice(((150, 100, 56), (30, 30, 34), (60, 190, 90))) + (255,))
def circuito_cifra(d, t, x, y, k, rng):
    col = rng.choice((PISTA, PISTA, ORO, (190, 240, 190, 255)))
    for tr in t:
        p = [((x + px*k)*S, (y + py*k)*S) for px, py in tr]
        d.line(p, fill=(6, 40, 22, 255), width=int(7.5*S), joint="curve"); d.line(p, fill=col, width=int(3.8*S), joint="curve")
        for q in (p[0], p[-1]): punto(d, q, 4, ORO); punto(d, q, 1.6, (8, 40, 24, 255))

def cubo(d, x, y, w, h, col, alto=6):
    """bloque en relieve: cara y dos costados"""
    e = alto*S
    d.polygon([(x + w, y), (x + w + e, y + e), (x + w + e, y + h + e), (x + w, y + h)], fill=tono(col, .45))
    d.polygon([(x, y + h), (x + w, y + h), (x + w + e, y + h + e), (x + e, y + h + e)], fill=tono(col, .62))
    d.rectangle([x, y, x + w, y + h], fill=col, outline=tono(col, 1.3), width=S)
def relieve(d, rng):
    for gy in range(-12, 466, 27):
        x = -rng.uniform(0, 40)
        while x < 466:
            w = rng.choice((28, 40, 56)); cubo(d, x*S, gy*S, (w - 6)*S, 21*S, rng.choice(VIVOS[:6] + VIVOS[7:]) + (255,)); x += w
def relieve_cifra(d, t, x, y, k, rng):
    col = rng.choice(VIVOS[:7]) + (255,)
    for paso in range(5, -1, -1):                                 # grosor de la cifra, de atras hacia delante
        c = col if paso == 0 else tono(col, .42)
        for tr in t:
            p = [((x + px*k + paso*.8)*S, (y + py*k + paso*.8)*S) for px, py in tr]
            d.line(p, fill=c, width=int(6*S))
            for q in p: d.rectangle([q[0] - 3*S, q[1] - 3*S, q[0] + 3*S, q[1] + 3*S], fill=c)
    for tr in t: d.line([((x + px*k - 1.5)*S, (y + py*k - 1.5)*S) for px, py in tr], fill=tono(col, 1.45), width=int(1.2*S))

def fondo(monton, cifra, luz):
    rng = random.Random(8); g = Image.new("RGBA", (454*S, 454*S), (10, 10, 16, 255)); d = ImageDraw.Draw(g)
    monton(d, rng)
    for x, y in puestos(): cifra(d, falso(rng), x, y + rng.uniform(-3, 3), .82, rng)
    for k, (x, y) in enumerate(SITIOS): cifra(d, TRAZOS[CIFRAS[k]], x, y, 1.0, rng)
    g = g.resize((454, 454), Image.LANCZOS).convert("RGB").point(lambda v: int(v*luz)//4*4)      # apagado, para que brille la hora
    return g.convert("RGBA")


APAGADA = fuente("Orbitron", 34, 700)


def clasico():
    g = Image.new("RGBA", (454, 454), (0, 0, 0, 255)); d = ImageDraw.Draw(g)              # negro puro: en AMOLED son pixeles apagados
    for k, (x, y) in enumerate(SITIOS): d.text((x, y), str(CIFRAS[k]), font=APAGADA, fill=color((k*0.618) % 1.0, 0.55, 0.30) + (255,), anchor="mm")
    return g


LUZ = 0.54                                                     # cuanto se ven los fondos (1 = a plena luz)


def paneles(l=LUZ):
    return [clasico(), fondo(bloques, bloques_cifra, l), fondo(rompecabezas, rompecabezas_cifra, l), fondo(circuito, circuito_cifra, l*1.15), fondo(relieve, relieve_cifra, l)]


# ---------------------------------------------------------------- la hora encendida
def encendido(cifra, x, y, c):
    """numero nitido, sin halo: color pleno"""
    x0, y0 = int(round(x)) - LADO//2, int(round(y)) - LADO//2
    g = Image.new("RGBA", (LADO*S, LADO*S), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.text(((x - x0)*S, (y - y0)*S), str(cifra), font=fuente("Orbitron", 40*S, 800), anchor="mm", fill=c + (255,), stroke_width=S//4, stroke_fill=c + (255,))
    return g.resize((LADO, LADO), Image.LANCZOS), x0, y0


def capas():
    salida = [(paneles(), [(0, 0)], 86)]
    for (dato, ks), c in zip(REPARTO, COLORES):
        luces = [encendido(CIFRAS[k], *SITIOS[k], c) for k in ks]
        x0, y0 = min(x for _, x, _ in luces), min(y for _, _, y in luces)
        w, h = max(x for _, x, _ in luces) + LADO - x0, max(y for _, _, y in luces) + LADO - y0
        ims = []
        for g, x, y in luces:                                  # todas las imagenes de una lista comparten esquina y tamano
            lienzo = Image.new("RGBA", (w, h), (0, 0, 0, 0)); lienzo.alpha_composite(g, (x - x0, y - y0)); ims.append(lienzo)
        salida.append((ims, [(x0, y0)], dato))
    return salida + [([None], [(77, 77)], ("zona", 19, 300, 300))]


def armar(ruta):
    cs = capas(); constructor.construir(ruta, cs, "Tablero V5", Image.new("RGBA", (454, 454), (0, 0, 0, 255)))
    constructor.construir(ruta, cs, "Tablero V5", visor.cara(visor.leer(ruta), 10, 9))


if __name__ == "__main__":
    ruta = destino("TableroV5"); armar(ruta); terminar(ruta)
