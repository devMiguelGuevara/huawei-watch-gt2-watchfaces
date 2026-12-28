"""Piezas del Planetario: el Sol que hierve, la Tierra que gira, la Luna con su fase, el cometa, la bateria y el cielo.

Autor: Miguel Guevara (devMiguelGuevara)
"""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from hwt.arte import PLANETARIO, fuente, quitar_magenta, tex

S = 4
TINTA = (232, 237, 242)                                      # platino


def cinzel(tam): return fuente("Cinzel", tam, 500)
def orbitron(tam): return fuente("Orbitron", tam, 500)
def foto(n): return np.asarray(Image.open(PLANETARIO+n).convert("RGB")).astype(np.float32)
def rgba(rgb, alfa): return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(alfa, 0, 255)]).astype(np.uint8), "RGBA")
def campo(semilla, w, h, celda):
    rng = np.random.default_rng(semilla)
    m = rng.random((h//celda + 3, w//celda + 3)).astype(np.float32)
    return cv2.resize(m, (m.shape[1]*celda, m.shape[0]*celda), interpolation=cv2.INTER_CUBIC)[:h, :w]

def aligerar(im, paso=8, paso_a=16):
    """menos tonos = mas pixeles repetidos = archivo mas pequeno"""
    a = np.asarray(im).astype(np.int32).copy()
    a[..., :3] = np.clip(a[..., :3]//paso*paso + paso//2, 0, 255)
    al = a[..., 3]; al = np.where(al >= 248, 255, np.where(al < 12, 0, al//paso_a*paso_a + paso_a//2)); a[..., 3] = al
    a[al == 0] = 0
    return Image.fromarray(a.astype(np.uint8), "RGBA")

def de_negro(rgb, piso=6, fuerza=1.2):
    """foto sobre negro -> transparencia segun el brillo"""
    al = np.clip((rgb.max(axis=2) - piso)/255*fuerza, 0, 1)
    return rgb/np.maximum(al, 1e-3)[..., None], al

# ---------- Sol gigante: 5 fotogramas que se repiten ----------
SOL = dict(cx=-128, cy=228, r=238)
def soles():
    src = foto("01_sol.png"); CX, CY, R = 616.0, 609.0, 449.0; K = 2; W, H = 176, 454
    yy, xx = np.mgrid[0:H*K, 0:W*K].astype(np.float32); xx = (xx+0.5)/K; yy = (yy+0.5)/K
    sx = CX + (xx - SOL["cx"])*R/SOL["r"]; sy = CY + (yy - SOL["cy"])*R/SOL["r"]
    d = np.hypot(sx - CX, sy - CY)/R
    n = [campo(s, W*K, H*K, c) - .5 for s, c in ((1, 18), (2, 18), (3, 18), (4, 18), (5, 12), (6, 12))]
    cuadros = []
    for k in range(5):
        f = 2*math.pi*k/5; c_, s_ = math.cos(f), math.sin(f)
        mx = (sx + 6*(n[0]*c_ + n[1]*s_)).astype(np.float32); my = (sy + 6*(n[2]*c_ + n[3]*s_)).astype(np.float32)
        rgb = cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        rgb = rgb*(0.95 + 0.14*(n[4]*c_ + n[5]*s_))[..., None]
        fuera_rgb, al = de_negro(rgb, 8, 1.35)
        dentro = np.clip((0.997 - d)*120, 0, 1)
        col = rgb*dentro[..., None] + fuera_rgb*(1 - dentro[..., None])
        al = np.maximum(al, dentro)*np.clip((226.5 + 0.8 - np.hypot(xx - 227, yy - 227)), 0, 1)
        cuadros.append(aligerar(rgba(col, al*255).resize((W, H), Image.LANCZOS)))
    cajas = [c.getchannel("A").getbbox() for c in cuadros]
    caja = (min(b[0] for b in cajas), min(b[1] for b in cajas), max(b[2] for b in cajas), max(b[3] for b in cajas))
    return [c.crop(caja) for c in cuadros], (caja[0], caja[1])

# ---------- Tierra: la foto (America) puesta sobre un mapa completo; el otro lado es dibujado ----------
LAT0, LON0 = 8.0, -80.0
def campo_vuelta(semilla, W, H, celda, union=120):
    m = campo(semilla, W + union, H, celda); k = np.linspace(0, 1, union, dtype=np.float32)[None, :]
    m[:, :union] = m[:, :union]*k + m[:, W:W+union]*(1 - k)
    return m[:, :W]

def mapa_mundo(W=1440, H=720):
    src = foto("07_tierra.png"); CX, CY, R = 618.5, 620.0, 593.0
    lon = np.radians((np.arange(W) + .5)/W*360 - 180)[None, :].repeat(H, 0).astype(np.float32)
    lat = np.radians(90 - (np.arange(H) + .5)/H*180)[:, None].repeat(W, 1).astype(np.float32)
    p0 = math.radians(LAT0); dl = lon - math.radians(LON0)
    x = np.cos(lat)*np.sin(dl); y = math.cos(p0)*np.sin(lat) - math.sin(p0)*np.cos(lat)*np.cos(dl)
    cosc = math.sin(p0)*np.sin(lat) + math.cos(p0)*np.cos(lat)*np.cos(dl)
    de_foto = cv2.remap(src, (CX + x*R).astype(np.float32), (CY - y*R).astype(np.float32), cv2.INTER_LINEAR)
    peso = np.clip((cosc - 0.25)/0.3, 0, 1)[..., None]
    # el lado que la foto no muestra: continentes aproximados pintados con los colores de la foto
    tierra_ = cv2.resize(np.asarray(tex, np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    if tierra_.max() > 2: tierra_ /= 255
    r_, g_, b_ = src[..., 0], src[..., 1], src[..., 2]; yy, xx = np.mgrid[0:src.shape[0], 0:src.shape[1]]
    disco = np.hypot(xx-CX, yy-CY) < R*0.75
    mar = np.median(src[disco & (b_ > g_*1.5) & (b_ > 80) & (r_ < 80)], axis=0)
    verde = np.median(src[disco & (g_ > b_*1.3) & (g_ > 80)], axis=0)
    arena = np.median(src[disco & (r_ > 150) & (r_ > b_*1.4) & (g_ > 110)], axis=0)
    grano = [campo_vuelta(s_, W, H, c) - .5 for s_, c in ((11, 9), (12, 28), (13, 90))]
    lat_g = np.degrees(lat)
    seco = np.clip(1 - np.abs(np.abs(lat_g) - 24)/17 + grano[2]*1.6, 0, 1)[..., None]
    selva = np.array([40, 92, 34], np.float32); bosque = verde*np.array([0.55, 0.68, 0.62], np.float32)
    ecu = np.clip(1 - np.abs(lat_g)/16 + grano[2]*1.2, 0, 1)[..., None]
    suelo = (bosque*(1 - ecu) + selva*ecu)*(1 - seco) + arena*np.array([0.96, 0.9, 0.86], np.float32)*seco
    suelo = suelo*(1 + grano[0]*0.55 + grano[1]*0.45)[..., None]
    hielo = np.clip((np.abs(lat_g) - 64 + grano[1]*18)/6, 0, 1)[..., None]
    suelo = suelo*(1 - hielo) + np.array([232, 240, 248], np.float32)*hielo
    oceano = mar*(1 + grano[1]*0.22 + grano[2]*0.3)[..., None]
    m = np.clip((tierra_ - .5 + grano[0]*0.35)*4 + .5, 0, 1)[..., None]
    dibujo = oceano*(1 - m) + suelo*m
    nubes = np.clip((campo_vuelta(21, W, H, 60)*0.6 + campo_vuelta(22, W, H, 22)*0.3 + campo_vuelta(23, W, H, 7)*0.25) - 0.63, 0, 1)*3.2
    nubes = np.clip(nubes, 0, 0.85)[..., None]
    dibujo = dibujo*(1 - nubes) + 244*nubes
    return np.clip(de_foto*peso + dibujo*(1 - peso), 0, 255).astype(np.float32)

def tierras(lado=96):
    mapa = mapa_mundo(); H, W = mapa.shape[:2]; n = lado*4; c = (n-1)/2
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); X = (x-c)/c; Y = (c-y)/c; r2 = X*X + Y*Y; Z = np.sqrt(np.clip(1-r2, 0, 1))
    t = math.radians(LAT0); Yw = Y*math.cos(t) + Z*math.sin(t); Zw = -Y*math.sin(t) + Z*math.cos(t)
    lat = np.degrees(np.arcsin(np.clip(Yw, -1, 1))); lon_ = np.degrees(np.arctan2(X, Zw))
    L = np.array([-0.62, 0.22, 0.75]); L /= np.linalg.norm(L)                     # la luz viene del Sol, a la izquierda
    luz = np.clip(X*L[0] + Y*L[1] + Z*L[2], 0, 1)
    borde = np.clip((r2 - 0.7)/0.3, 0, 1)[..., None]
    alfa = np.clip((1 - np.sqrt(r2))*c, 0, 1)*255
    cuadros = []
    for k in range(10):                                        # America -> Europa -> Asia
        lon = (lon_ + LON0 + k*36 + 180) % 360 - 180
        u = ((lon + 180)*W/360).astype(np.float32) % W; v = np.clip((90-lat)*H/180, 0, H-1).astype(np.float32)
        col = cv2.remap(mapa, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        col = col*(0.40 + 0.76*luz)[..., None]
        col = col*(1 - borde*0.55) + np.array([96, 178, 255], np.float32)*borde*0.55
        cuadros.append(aligerar(rgba(col, alfa).resize((lado, lado), Image.LANCZOS), 6))
    return cuadros

# ---------- Luna: la luna llena, iluminada segun la fase (k*45 grados) ----------
def luna(k, r=21):
    n = 2*r*S
    base = Image.open(PLANETARIO+"06_luna.png").convert("RGB").crop((620-579, 617-579, 620+579, 617+579)).resize((n, n), Image.LANCZOS)
    y, x = (np.mgrid[0:n, 0:n] + 0.5 - n/2)/(n/2); d2 = x*x + y*y; z = np.sqrt(np.clip(1-d2, 0, 1))
    t = math.radians(k*45); luz = np.clip((x*math.sin(t) - z*math.cos(t))*5 + 0.1, 0, 1)
    rgb = np.asarray(base, np.float32)*(0.17 + 0.83*luz)[..., None]*1.05
    rgb[..., 2] *= 1 + 0.2*(1-luz)
    filo = (d2 > 0.84) & (d2 <= 1); rgb[filo] = rgb[filo]*0.6 + np.array([70, 90, 140])*0.55
    return aligerar(rgba(rgb, np.where(d2 <= 1, 255, 0)).resize((2*r, 2*r), Image.LANCZOS), 6)

# ---------- cometa: marca los segundos ----------
def cometa(radio=205, cabeza=13):
    rgb, al = de_negro(foto("05_cometa.png"), 6, 1.3)
    ys, xs = np.nonzero(al > 0.1); x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
    k = cabeza/150.0; im = rgba(rgb, al*255).crop((x0, y0, x1, y1))
    im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS)
    hx, hy = round((905 - x0)*k), round((595 - y0)*k)
    medio = max(hx, im.width - hx) + 1
    lienzo = Image.new("RGBA", (2*medio, 454), (0, 0, 0, 0)); lienzo.alpha_composite(im, (medio - hx, 227 - radio - hy))
    return aligerar(lienzo, 6), (medio, 227)

def dorado(mascara):
    """pinta la forma con el color elegido, con un brillo metalico muy suave y una sombra"""
    w, h = mascara.size; caja = mascara.getbbox() or (0, 0, w, h)
    y_ = np.clip((np.arange(h) - caja[1])/max(1, caja[3] - caja[1]), 0, 1)
    brillo = np.interp(y_, [0.0, 0.34, 0.55, 0.66, 1.0], [1.10, 1.02, 0.86, 0.98, 1.07])
    rgb = np.tile((brillo[:, None]*np.array(TINTA, np.float32))[:, None, :], (1, w, 1))
    cara_ = rgba(rgb, np.asarray(mascara, np.float32))
    sombra = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sombra.paste(Image.new("RGBA", (w, h), (0, 0, 0, 200)), (S, 2*S), mascara)
    sombra = sombra.filter(ImageFilter.GaussianBlur(S)); sombra.alpha_composite(cara_)
    return sombra

def oro(t, fuente, w, h):
    m = Image.new("L", (w*S, h*S), 0)
    ImageDraw.Draw(m).text((w*S/2, h*S/2), t, font=fuente, fill=255, anchor="mm")
    return dorado(m).resize((w, h), Image.LANCZOS)

# ---------- medidas ----------
TIERRA, ORBITA = (280, 214), 78                               # centro de la Tierra y radio de la orbita de la Luna
YHORA, YBAT = 338, 227
def ancho(f, textos): return int(max(f.getlength(x) for x in textos)/S) + 3
HORA_ = orbitron(52*S); BAT_ = orbitron(21*S)
HW, HH, PUNTOS = ancho(HORA_, "0123456789"), 58, 9
DW, DH = ancho(BAT_, "0123456789") - 2, 30
X_NUM = 92; X_RAYO = X_NUM + DW + 3                          # el rayo va pegado a un numero de dos cifras
CORRE = DW//2 + 1                                             # con la bateria llena el rayo se corre para dar sitio a "100"

def fondo():
    W = 454*S
    cielo = Image.open(PLANETARIO+"02_fondo.png").convert("RGB").resize((454, 454), Image.LANCZOS)
    a = np.asarray(cielo, np.float32)*0.94
    g = rgba(a//4*4 + 2, np.full((454, 454), 255)).resize((W, W), Image.BICUBIC)
    capa = Image.new("RGBA", g.size, (0, 0, 0, 0)); c = ImageDraw.Draw(capa)
    medio = math.degrees(math.asin(108/(TIERRA[0] - SOL["cx"])))                  # orbita de la Tierra
    R = math.hypot(TIERRA[0] - SOL["cx"], TIERRA[1] - 228)
    c.arc([(SOL["cx"]-R)*S, (228-R)*S, (SOL["cx"]+R)*S, (228+R)*S], -medio, medio, fill=TINTA+(95,), width=S)
    for k in range(120):                                                             # orbita de la Luna
        c.arc([(TIERRA[0]-ORBITA)*S, (TIERRA[1]-ORBITA)*S, (TIERRA[0]+ORBITA)*S, (TIERRA[1]+ORBITA)*S], k*3, k*3+1.3, fill=TINTA+(150,), width=S)
    for k in range(8):
        t_ = math.radians(180 - 45*k); px, py = TIERRA[0]+ORBITA*math.cos(t_), TIERRA[1]+ORBITA*math.sin(t_)
        c.ellipse([(px-2.6)*S, (py-2.6)*S, (px+2.6)*S, (py+2.6)*S], fill=TINTA+(240,))
    atm = Image.new("RGBA", g.size, (0, 0, 0, 0))
    ImageDraw.Draw(atm).ellipse([(TIERRA[0]-54)*S, (TIERRA[1]-54)*S, (TIERRA[0]+54)*S, (TIERRA[1]+54)*S], fill=(70, 140, 255, 105))
    g.alpha_composite(atm.filter(ImageFilter.GaussianBlur(5*S))); g.alpha_composite(capa)
    m = Image.new("L", g.size, 0); dm = ImageDraw.Draw(m)
    dm.text((227*S, YHORA*S), ":", font=HORA_, fill=255, anchor="mm")
    g.alpha_composite(dorado(m))
    g = g.resize((454, 454), Image.LANCZOS)
    # el cielo pesa mucho: se suaviza el grano de lo oscuro (las estrellas brillantes se quedan) y se usan menos tonos
    v = np.asarray(g.convert("RGB")).astype(np.float32); suave = cv2.GaussianBlur(v, (0, 0), 0.9)
    oscuro = np.clip((110 - v.max(axis=2))/50, 0, 1)[..., None]
    v = suave*oscuro + v*(1 - oscuro)
    g = rgba(v//6*6 + 3, np.full((454, 454), 255))
    return g

def digitos(n, fuente, w, h): return [oro(str(i), fuente, w, h) for i in range(n)]
def luna_en_orbita(k):
    m = luna(k); lado = 2*ORBITA + m.width + 2; g = Image.new("RGBA", (lado, lado), (0, 0, 0, 0)); a = math.radians(180 - 45*k)
    g.alpha_composite(m, (round(lado/2 + ORBITA*math.cos(a) - m.width/2), round(lado/2 + ORBITA*math.sin(a) - m.height/2)))
    return g

# ---------- bateria: lo que falta de carga se ve apagado ----------
ALTO_RAYO = 17                                                # como los numeros de la bateria
def rayo(nivel, alto=ALTO_RAYO):
    src = quitar_magenta(PLANETARIO+"04_rayo.png"); src = src.crop(src.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    oro_ = np.asarray(src.resize((round(src.width*alto/src.height), alto), Image.LANCZOS), np.float32)
    lum = oro_[..., :3].mean(axis=2, keepdims=True)
    apagado = lum*np.array([0.62, 0.17, 0.15] if nivel == 0 else [0.22, 0.26, 0.40], np.float32)     # menos de 10 %: rojo
    lleno = oro_[..., :3]*(np.array([1.0, 0.42, 0.36], np.float32) if nivel <= 2 else 1.0)
    fila = np.arange(alto)[:, None, None]
    col = np.where(fila >= alto*(1 - nivel/10), lleno, apagado)
    im = rgba(col, oro_[..., 3])
    lienzo = Image.new("RGBA", (im.width + CORRE, alto), (0, 0, 0, 0)); lienzo.alpha_composite(im, (CORRE if nivel == 10 else 0, 0))
    return lienzo
