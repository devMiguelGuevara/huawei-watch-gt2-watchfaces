"""Del dibujo a la pieza: quitar el fondo de color, recortar, centrar y aligerar.

Autor: Miguel Guevara (devMiguelGuevara)
"""
import math
import os
import random

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARTE = os.path.join(RAIZ, "arte") + os.sep
ASTRO, PLANETARIO, AGENTE, FUENTES = (ARTE + c + os.sep for c in ("astro", "planetario", "agente", "fuentes"))


def fuente(nombre, tam, peso):
    """letra variable incluida en arte/fuentes (Orbitron o Cinzel)"""
    f = ImageFont.truetype(FUENTES + nombre + ".ttf", tam); f.set_variation_by_axes([peso])
    return f


def fuente_sistema(archivo, tam, reserva="Cinzel"):
    """letra instalada en el sistema (Windows). Si no esta, usa una de las incluidas: la cara queda igual salvo la letra"""
    for ruta in (archivo, "C:/Windows/Fonts/" + archivo):
        try:
            return ImageFont.truetype(ruta, tam)
        except OSError:
            pass
    return fuente(reserva, tam, 600)


def quitar_magenta(path):
    """arte sobre fondo magenta #FF00FF -> imagen con transparencia"""
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.minimum(r, b) - g                      # cuanto magenta hay (~250 en el fondo, ~0 en oro, azul o plata)
    al = np.clip(1.0 - (m - 25.0) / (225.0 - 25.0), 0.0, 1.0)     # borde suave
    al[m > 225] = 0.0
    # quita el tinte magenta de los bordes medio transparentes
    M = np.array([255.0, 0.0, 255.0])
    safe = np.maximum(al, 1e-3)[..., None]
    rgb = np.clip((a - (1 - al)[..., None] * M) / safe, 0, 255)
    out = np.dstack([rgb, al * 255.0]).astype(np.uint8)
    out[..., :3][al < 0.02] = 0
    return Image.fromarray(out, "RGBA")


def brillo_a_transparencia(path):
    """arte claro sobre negro -> blanco con transparencia segun el brillo (reflejos)"""
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    lum = a.max(axis=2)
    out = np.dstack([np.full_like(lum, 255), np.full_like(lum, 255), np.full_like(lum, 255), lum]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def caja(im, thr=40):
    al = np.asarray(im)[..., 3]
    ys, xs = np.where(al > thr)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def pieza_centrada(im, diameter, thr=128):
    """recorta la pieza, la centra en un cuadrado y la lleva al diametro pedido: su centro es el eje"""
    x0, y0, x1, y1 = caja(im, thr)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    half = max(x1 - x0, y1 - y0) / 2
    big = Image.new("RGBA", (int(half * 2) + 2, int(half * 2) + 2), (0, 0, 0, 0))
    big.alpha_composite(im, (int(round(half + 1 - cx)), int(round(half + 1 - cy))))
    return big.resize((int(round(diameter)), int(round(diameter))), Image.LANCZOS)


def bisel_fino(frac=0.5, size=908):
    """el bisel adelgazado hacia fuera: el grosor se multiplica por `frac` y el borde exterior no se mueve"""
    b = pieza_centrada(quitar_magenta(ASTRO + "02_bisel.png"), size)
    a = np.asarray(b).astype(np.float32)
    a[..., :3] *= a[..., 3:4] / 255.0                       # color por transparencia
    c = (size - 1) / 2.0
    Rin, Rout = 0.7325 * size / 2, 0.995 * size / 2          # medido sobre el arte
    Rn = Rout - (Rout - Rin) * frac
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    dx, dy = xx - c, yy - c
    r = np.hypot(dx, dy); th = np.arctan2(dy, dx)
    src = np.where(r < Rn, Rin - 30, np.where(r <= Rout, Rin + (r - Rn) / frac, r))
    mx, my = c + src * np.cos(th), c + src * np.sin(th)
    out = cv2.remap(a, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    al = out[..., 3:4]
    out[..., :3] = np.where(al > 0.5, out[..., :3] * 255.0 / np.maximum(al, 1e-3), 0)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA"), Rn


def fondo_suave(k_light=0.55, k_dark=0.18, edge=0.5):
    """fondo con las lineas radiales atenuadas y con relieve: luz arriba a la izquierda, sombra abajo a la derecha"""
    im = quitar_magenta(ASTRO + "01_fondo.png")
    b = caja(im, 128); cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; R = (b[2] - b[0]) / 2
    f = np.asarray(im).astype(np.float32); rgb = f[..., :3]; H, W = f.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot(xx - cx, yy - cy)
    lum = rgb.max(axis=2)
    m = ((lum > 110) & (r < 0.95 * R)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] > 3000
    M = keep[lab].astype(np.uint8)
    M = cv2.dilate(M, np.ones((5, 5), np.uint8))
    Mf = cv2.GaussianBlur(M.astype(np.float32), (0, 0), 1.5)
    # lo que habria debajo de las lineas
    w = (1 - cv2.dilate(M, np.ones((9, 9), np.uint8))).astype(np.float32)
    num = cv2.GaussianBlur(rgb * w[..., None], (0, 0), 14); den = cv2.GaussianBlur(w, (0, 0), 14)[..., None]
    est = num / np.maximum(den, 1e-3)
    # luz: 1 arriba a la izquierda, 0 abajo a la derecha
    L = np.clip(0.5 - ((xx - cx) + (yy - cy)) / (2 * 1.6 * R), 0, 1)
    k = k_dark + (k_light - k_dark) * L                          # cuanto se ven las lineas
    body = est + (rgb - est) * k[..., None]
    out = rgb * (1 - Mf[..., None]) + body * Mf[..., None]
    # bisel: borde claro arriba, borde oscuro abajo
    s = 5
    Ms = Mf
    M_p = np.roll(Ms, (-s, -s), axis=(0, 1)); M_m = np.roll(Ms, (s, s), axis=(0, 1))
    d = (M_p - M_m)[..., None]                                    # +1 borde claro, -1 borde oscuro
    lit = np.array([205, 190, 150], np.float32); shade = np.array([4, 6, 16], np.float32)
    amt = edge * (0.35 + 0.65 * L)[..., None]
    out = np.where(d > 0, out + (lit - out) * np.clip(d, 0, 1) * amt, out + (shade - out) * np.clip(-d, 0, 1) * 0.55)
    res = np.dstack([np.clip(out, 0, 255), f[..., 3]]).astype(np.uint8)
    return Image.fromarray(res, "RGBA")


def fondo_ligero(disc_img, seed=7, stars=200):
    """cielo que pesa poco: se alisa, se dejan pocos tonos (muchos pixeles repetidos) y se siembran estrellas sueltas"""
    a = np.asarray(disc_img).astype(np.float32)
    rgb = cv2.GaussianBlur(a[..., :3], (0, 0), 3.0)
    q = 28.0
    rgb = np.round(rgb / q) * q
    out = np.dstack([np.clip(rgb, 0, 255), a[..., 3]]).astype(np.uint8)
    im = Image.fromarray(out, "RGBA")
    im = im.copy(); px = im.load(); W, H = im.size; rnd = random.Random(seed); cx, cy = W / 2, H / 2; R = min(W, H) / 2
    cols = [(240, 244, 255), (200, 215, 255), (255, 226, 160), (150, 175, 235)]
    n = 0
    while n < stars:
        x, y = rnd.randrange(W), rnd.randrange(H)
        if (x - cx) ** 2 + (y - cy) ** 2 > (R - 6) ** 2: continue
        c = rnd.choice(cols); px[x, y] = c + (255,)
        if rnd.random() < 0.25:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < W and 0 <= y + dy < H: px[x + dx, y + dy] = tuple(int(v * 0.55) for v in c) + (255,)
        n += 1
    return im


# ---------------------------------------------------------------- continentes y diamante
# contornos aproximados (longitud, latitud)
CONTINENTES=[[(-168,66),(-156,71),(-125,70),(-95,72),(-80,73),(-62,60),(-55,50),(-70,42),(-76,35),(-81,25),(-90,30),(-97,26),(-97,18),(-87,16),(-83,9),(-78,8),(-85,10),(-95,16),(-105,20),(-114,31),(-124,40),(-124,48),(-135,58),(-150,61),(-165,55)],
[(-78,8),(-72,12),(-60,11),(-50,2),(-35,-6),(-39,-15),(-48,-25),(-58,-35),(-65,-42),(-68,-52),(-74,-53),(-73,-40),(-71,-18),(-81,-6),(-78,1)],
[(-17,15),(-17,21),(-9,31),(-6,36),(10,37),(19,31),(32,31),(35,28),(43,12),(51,12),(40,-3),(40,-15),(35,-24),(27,-34),(18,-35),(12,-18),(13,-5),(8,4),(-8,4),(-15,10)],
[(-10,36),(-9,43),(-1,44),(-5,48),(2,51),(8,54),(5,60),(15,69),(28,71),(40,66),(60,69),(73,73),(105,77),(140,73),(180,69),(180,65),(163,60),(156,51),(142,54),(135,43),(129,35),(122,39),(122,30),(108,20),(105,9),(99,7),(98,16),(92,22),(80,13),(77,8),(72,20),(62,25),(57,26),(59,22),(52,17),(43,13),(35,28),(36,36),(27,37),(23,36),(19,42),(13,45),(8,44),(3,42),(-2,37)],
[(114,-22),(122,-17),(130,-12),(137,-12),(142,-11),(146,-19),(153,-27),(150,-37),(140,-38),(132,-32),(115,-34)],
[(-45,60),(-22,70),(-18,80),(-35,83),(-60,82),(-72,78),(-55,69)],
[(44,-16),(50,-15),(47,-25),(44,-22)],[(131,31),(141,36),(142,43),(138,37)],[(-5,50),(1,51),(-2,57),(-6,58),(-4,54)],
[(95,5),(106,-6),(120,-9),(118,0),(117,7),(109,1),(100,3)],[(131,-1),(141,-3),(150,-10),(138,-8)],
[(-180,-70),(-90,-73),(0,-70),(90,-67),(180,-70),(180,-90),(-180,-90)]]
TW,TH=1440,720
_m=Image.new("L",(TW,TH),0); _d=ImageDraw.Draw(_m)
for p in CONTINENTES: _d.polygon([((lon+180)*TW/360,(90-lat)*TH/180) for lon,lat in p],fill=255)
tex=np.asarray(_m.filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)/255
noise=cv2.resize(np.random.default_rng(5).random((45,90)).astype(np.float32),(TW,TH),interpolation=cv2.INTER_CUBIC)
def globo(lon0,size=300,tilt=20):
    """la Tierra vista de lado con la longitud lon0 al frente"""
    n=size*2; y,x=np.mgrid[0:n,0:n].astype(np.float32); c=(n-1)/2
    X=(x-c)/c; Y=(c-y)/c; r2=X*X+Y*Y; Z=np.sqrt(np.clip(1-r2,0,1))
    t=math.radians(tilt)
    Yw=Y*math.cos(t)+Z*math.sin(t); Zw=-Y*math.sin(t)+Z*math.cos(t)
    lat=np.degrees(np.arcsin(np.clip(Yw,-1,1))); lon=(np.degrees(np.arctan2(X,Zw))+lon0+180)%360-180
    u=((lon+180)*TW/360).astype(np.float32)%TW; v=np.clip((90-lat)*TH/180,0,TH-1).astype(np.float32)
    land=cv2.remap(tex,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)[...,None]
    nz=cv2.remap(noise,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)[...,None]
    col=np.array([8,32,170],np.float32)*(1-land)+np.array([222,218,205],np.float32)*(0.78+0.3*nz)*land
    L=np.array([-0.5,0.55,0.67]); L/=np.linalg.norm(L)
    sh=np.clip(X*L[0]+Y*L[1]+Z*L[2],0,1)[...,None]
    col=col*(0.28+0.85*sh)+np.clip((sh-0.93)/0.07,0,1)*90
    col+=np.clip((r2[...,None]-0.82)/0.18,0,1)*np.array([20,60,110],np.float32)
    al=np.clip((1-np.sqrt(r2))*c,0,1)*255
    return Image.fromarray(np.dstack([np.clip(col,0,255),al]).astype(np.uint8),"RGBA").resize((size,size),Image.LANCZOS)

def diamante(k):
    """pose k (0 a 9) del diamante: gira la piedra, las garras quedan quietas y un reflejo recorre las facetas"""
    dia=pieza_centrada(quitar_magenta(ASTRO+"06_diamante.png"),300)
    big=dia.resize((600,600),Image.LANCZOS)
    mask=Image.new("L",(600,600),0); ImageDraw.Draw(mask).ellipse([75,75,525,525],fill=255); mask=mask.filter(ImageFilter.GaussianBlur(3))
    rot=big.rotate(-36*k,Image.BICUBIC)                      # solo la piedra; las garras no se mueven
    out=big.copy(); out.paste(rot,(0,0),mask)
    # reflejo: dos abanicos de sombra y luz que recorren las facetas
    a_=np.asarray(out).astype(np.float32); yy,xx=np.mgrid[0:600,0:600].astype(np.float32)
    th=np.arctan2(yy-300,xx-300); wave=np.cos(2*(th-math.radians(36*k)))
    fac=1-0.34*np.clip(-wave,0,1)**1.5+0.22*np.clip(wave,0,1)**4
    fac=1+(fac-1)*(np.asarray(mask).astype(np.float32)/255)
    tint=np.stack([fac,fac,1+(fac-1)*0.6],-1)
    a_[...,:3]=np.clip(a_[...,:3]*tint,0,255); out=Image.fromarray(a_.astype(np.uint8),"RGBA")
    g=Image.new("RGBA",(600,600),(0,0,0,0)); gd=ImageDraw.Draw(g)
    a=math.radians(36*k); gx,gy=300+150*math.cos(a),300+150*math.sin(a); s=30+22*math.sin(a*2)**2
    gd.polygon([(gx-s,gy),(gx-4,gy-4),(gx,gy-s),(gx+4,gy-4),(gx+s,gy),(gx+4,gy+4),(gx,gy+s),(gx-4,gy+4)],fill=(255,255,255,235))
    out.alpha_composite(g.filter(ImageFilter.GaussianBlur(1.5)))
    return out.resize((300,300),Image.LANCZOS)
