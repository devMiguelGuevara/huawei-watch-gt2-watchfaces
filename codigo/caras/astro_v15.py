"""Astro V15: la cruz queda quieta en X y cada pieza se mueve en su sitio.

Formato 2. Datos: 150 horario, 153 minutero, 64 mundo y diamante (10 poses, una por segundo),
154 jaula del tourbillon (1440 grados = 4 vueltas por minuto). El puente de oro va "encima" de la jaula.
Uso, desde codigo/:  python -m caras.astro_v15 [carpeta]

Autor: Miguel Guevara (devMiguelGuevara)
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from caras.comun import destino, terminar
from hwt import constructor, visor
from hwt.arte import ASTRO, bisel_fino, caja, diamante, fondo_suave, globo, pieza_centrada, quitar_magenta

S = 2; W = 454*S; C = W//2                                # se dibuja al doble y se reduce al final
A_CLK, A_EAR, A_TOU, A_DIA = -45, 45, 135, 225            # angulo de cada brazo: esfera, mundo, tourbillon, diamante
D_DIAL, R_DIAL = 150, 108*S                               # esfera: diametro y distancia al centro
T = 116                                                   # diametro del tourbillon


# ---------------------------------------------------------------- arte
def spr(n,d): return pieza_centrada(quitar_magenta(ASTRO+n+".png"), int(d*S))
fondo=pieza_centrada(fondo_suave(), 2*(193+6)*S)
bez=pieza_centrada(bisel_fino(0.5)[0], W)
cross=spr("03_cruz_orbita", 2*128/0.894)
dial=spr("09_esfera_horas",118); hh=quitar_magenta(ASTRO+"10_aguja_hora.png"); mm=quitar_magenta(ASTRO+"11_aguja_minuto.png")


def hand(im,length):
    k=length*S/(768-caja(im)[1])           # pivote del arte en (256,768)
    im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    return im,256*k,768*k

def put(cv,im,x,y,ang=0,shadow=True):
    r=im.rotate(-ang,Image.BICUBIC,expand=False) if ang else im
    xy=(int(round(x-r.width/2)),int(round(y-r.height/2)))
    if shadow:
        a=r.getchannel("A").point(lambda v:int(v*0.55))
        pad=20*S; m=Image.new("L",(r.width+2*pad,r.height+2*pad),0); m.paste(a,(pad,pad)); m=m.filter(ImageFilter.GaussianBlur(4*S))
        blk=Image.new("RGBA",m.size,(0,0,10,0)); blk.putalpha(m)
        layer=Image.new("RGBA",cv.size,(0,0,0,0)); layer.paste(blk,(xy[0]-pad+5*S,xy[1]-pad+7*S)); cv.alpha_composite(layer)
    layer=Image.new("RGBA",cv.size,(0,0,0,0)); layer.paste(r,xy); cv.alpha_composite(layer)

def pos(deg,r): a=math.radians(deg); return C+r*math.sin(a), C-r*math.cos(a)

def centro(a, R=128*S):                                  # centro ajustado a un pixel entero del reloj
    x, y = pos(a, R); return round(x/S)*S, round(y/S)*S



# ---------------------------------------------------------------- engranajes que engranan de verdad, pernos y barras
def pernos(cv,x,y,r):                       # eje vertical: dos pernos dorados arriba y abajo
    d=ImageDraw.Draw(cv)
    for s in (-1,1):
        d.line([x,y+s*(r-3*S),x,y+s*(r+7*S)],fill=(214,170,90,255),width=3*S)
        d.ellipse([x-4*S,y+s*(r+7*S)-4*S,x+4*S,y+s*(r+7*S)+4*S],fill=(244,214,140,255),outline=(150,105,45,255),width=S)

def engranaje(R,N,alfa,color,radios):
    m=2*R/N; k=3; ext=int((R+m*1.3)*S*k)+2; im=Image.new("RGBA",(2*ext,2*ext),(0,0,0,0)); d=ImageDraw.Draw(im)
    P=lambda ang,r:(ext+r*S*k*math.sin(math.radians(ang)),ext-r*S*k*math.cos(math.radians(ang)))
    p=360/N; pts=[]
    for i in range(N):
        a=alfa+i*p
        pts+=[P(a-0.31*p,R-1.05*m),P(a-0.15*p,R+0.85*m),P(a+0.15*p,R+0.85*m),P(a+0.31*p,R-1.05*m)]
    c=np.array(color,float); osc=tuple(int(v) for v in c*0.55)+(255,); luz=tuple(int(v) for v in np.clip(c*1.22,0,255))+(255,)
    d.polygon(pts,fill=tuple(color)+(255,),outline=osc)
    ri=R-2.6*m
    for j in range(radios):                  # huecos entre radios
        a0=alfa+j*360/radios+16; a1=alfa+(j+1)*360/radios-16
        hueco=[P(a0+(a1-a0)*t/8,ri) for t in range(9)]+[P(a1-(a1-a0)*t/8,ri*0.42) for t in range(9)]
        d.polygon(hueco,fill=(0,0,0,0),outline=osc)
    d.ellipse([ext-R*0.3*S*k,ext-R*0.3*S*k,ext+R*0.3*S*k,ext+R*0.3*S*k],fill=luz,outline=osc,width=k)
    d.ellipse([ext-R*0.1*S*k,ext-R*0.1*S*k,ext+R*0.1*S*k,ext+R*0.1*S*k],fill=(40,60,150,255))
    return im.resize((2*ext//k,2*ext//k),Image.LANCZOS)
def fase_engrane(psi,alfa_motriz,N1,N2):     # angulo del conducido para que sus dientes entren en los huecos
    p1,p2=360/N1,360/N2; f=(psi-alfa_motriz)/p1
    return psi+180-(0.5-f)*p2
ORO=(214,168,86); PLATA=(196,200,208); ORO_FIJO=(176,128,62)
RS,NS=32,24; RI,NI=32,24; RP,NP=20,15

def barra(cv,p0,p1,ancho,color):
    d=ImageDraw.Draw(cv); d.line([p0,p1],fill=(70,62,52,255),width=int(ancho*S)+2*S); d.line([p0,p1],fill=color,width=int(ancho*S))


# ---------------------------------------------------------------- tourbillon: fondo, aro y puente
def anillo(d_ext, ancho, color, tornillos=6, fase=0):
    n = d_ext*S; y, x = np.mgrid[0:n, 0:n].astype(np.float32); c = (n-1)/2
    r = np.hypot(x-c, y-c); th = np.arctan2(y-c, x-c); r1 = n/2-1; r0 = r1-ancho*S
    p = np.clip((r-r0)/(r1-r0), 0, 1)                    # 0 borde interior, 1 borde exterior
    luz = 0.78 + 0.30*np.cos(2*(th-2.2)) + 0.30*np.sin(p*math.pi) - 0.18
    rgb = np.clip(np.array(color, np.float32)*luz[..., None], 0, 255)
    al = np.clip(r1-r+0.5, 0, 1)*np.clip(r-r0+0.5, 0, 1)*255
    im = Image.fromarray(np.dstack([rgb, al]).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(im); rm = (r0+r1)/2
    for k in range(tornillos):
        a = math.radians(fase+360*k/tornillos); px, py = c+rm*math.cos(a), c+rm*math.sin(a); t = ancho*S*0.36
        d.ellipse([px-t, py-t, px+t, py+t], fill=(58, 92, 178, 255), outline=(20, 32, 80, 255), width=S)
        d.line([px-t*.7*math.cos(a+.8), py-t*.7*math.sin(a+.8), px+t*.7*math.cos(a+.8), py+t*.7*math.sin(a+.8)], fill=(14, 22, 58, 255), width=S)
    return im

def fondo_perlado(d, base=(16, 24, 52)):                 # fondo oscuro con graneado circular
    n = d*S; g = Image.new("RGBA", (n, n), base+(255,)); dr = ImageDraw.Draw(g); paso = 9*S
    for j, yy in enumerate(range(0, n+paso, paso)):
        for xx in range((j % 2)*paso//2, n+paso, paso):
            for k, tono in ((6, 8), (4, 18), (2, 30)):
                dr.arc([xx-k*S, yy-k*S, xx+k*S, yy+k*S], 150, 330, fill=tuple(min(255, v+tono) for v in base)+(255,), width=S)
    m = Image.new("L", (n, n), 0); ImageDraw.Draw(m).ellipse([0, 0, n-1, n-1], fill=255); g.putalpha(m); return g

def puente(d):                                           # puente fijo de oro con rubi, cruza por encima
    n = d*S; g = Image.new("RGBA", (n, n), (0, 0, 0, 0)); dr = ImageDraw.Draw(g); c = n/2; L = n/2-5*S
    forma = [(c-L, c-7*S), (c-20*S, c-3.5*S), (c, c-5*S), (c+20*S, c-3.5*S), (c+L, c-7*S),
             (c+L, c+7*S), (c+20*S, c+3.5*S), (c, c+5*S), (c-20*S, c+3.5*S), (c-L, c+7*S)]
    dr.polygon(forma, fill=(214, 170, 92, 255), outline=(108, 76, 30, 255), width=S)
    dr.line(forma[:5], fill=(250, 224, 160, 255), width=2*S)
    for sx in (-1, 1):
        px = c+sx*(L-6*S); dr.ellipse([px-4*S, c-4*S, px+4*S, c+4*S], fill=(58, 92, 178, 255), outline=(20, 32, 80, 255), width=S)
        dr.line([px-2.5*S, c-2*S, px+2.5*S, c+2*S], fill=(14, 22, 58, 255), width=S)
    dr.ellipse([c-9*S, c-9*S, c+9*S, c+9*S], fill=(236, 200, 120, 255), outline=(108, 76, 30, 255), width=S)
    dr.ellipse([c-5*S, c-5*S, c+5*S, c+5*S], fill=(186, 22, 52, 255), outline=(90, 6, 24, 255), width=S)
    dr.ellipse([c-3*S, c-3.5*S, c-0.5*S, c-1*S], fill=(255, 170, 190, 255))
    return g.rotate(20, Image.BICUBIC)

ORO_A = (232, 190, 112)


# ---------------------------------------------------------------- lo que no se mueve
def base_fija():
    cv = Image.new("RGBA", (W, W), (0, 0, 0, 255)); put(cv, fondo, C, C, shadow=False); put(cv, cross, C, C, -45)
    for a in (A_EAR, A_TOU, A_DIA): barra(cv, pos(a, (RS+RP)*S), pos(a, 104*S), 4, (206, 210, 220, 255))
    put(cv, engranaje(RS, NS, 0, ORO_FIJO, 6), C, C)
    for a in (A_EAR, A_TOU, A_DIA):
        x, y = pos(a, (RS+RP)*S); put(cv, engranaje(RP, NP, fase_engrane(a, 0, NS, NP), PLATA, 5), x, y)
    ai = fase_engrane(A_CLK, 0, NS, NI); ap = fase_engrane(A_CLK, ai, NI, NS)
    x, y = pos(A_CLK, 128*S); put(cv, engranaje(RS, NS, ap, ORO, 4), x, y)
    x, y = pos(A_CLK, (RS+RI)*S); put(cv, engranaje(RI, NI, ai, PLATA, 4), x, y)
    d = ImageDraw.Draw(cv)
    d.ellipse([C-11*S, C-11*S, C+11*S, C+11*S], fill=(236, 206, 132, 255), outline=(130, 92, 40, 255), width=2*S)
    d.line([C-7*S, C, C+7*S, C], fill=(90, 62, 30, 255), width=3*S)
    x, y = centro(A_EAR); pernos(cv, x, y, 46*S)
    x, y = centro(A_DIA); pernos(cv, x, y, 41*S)
    x, y = centro(A_CLK, R_DIAL); ImageDraw.Draw(cv).ellipse([x-58*S, y-58*S, x+58*S, y+58*S], fill=(232, 228, 216, 255))
    put(cv, dial.resize((D_DIAL*S,)*2, Image.LANCZOS), x, y)
    put(cv, bez, C, C, shadow=False)
    return cv


# ---------------------------------------------------------------- piezas sueltas para el reloj
def aligerar(im, color=4, alfa=8):
    v = np.array(im).astype(np.float32)
    v[..., :3] = np.round(v[..., :3]/color)*color
    medio = (v[..., 3] > 0) & (v[..., 3] < 255)
    v[..., 3] = np.where(medio, np.round(v[..., 3]/alfa)*alfa, v[..., 3]); v[v[..., 3] == 0] = 0
    return Image.fromarray(np.clip(v, 0, 255).astype(np.uint8), "RGBA")
def suelta(im, lado):                                    # pieza sola, centrada en un cuadro de lado x lado
    g = Image.new("RGBA", (lado*S, lado*S), (0, 0, 0, 0)); put(g, im, lado*S/2, lado*S/2, 0, False)
    return aligerar(g.resize((lado, lado), Image.LANCZOS))
def esquina(c, lado): return (c[0]//S - lado//2, c[1]//S - lado//2)
def aguja(h, eje=False):
    im, px, py = h
    pw = math.ceil(max(px, im.width-px)/S) + (4 if eje else 1); ph = math.ceil(max(py, im.height-py)/S) + 1
    g = Image.new("RGBA", (2*pw*S, 2*ph*S), (0, 0, 0, 0)); g.alpha_composite(im, (round(pw*S-px), round(ph*S-py)))
    if eje:
        ImageDraw.Draw(g).ellipse([pw*S-6*S, ph*S-6*S, pw*S+6*S, ph*S+6*S], fill=(210, 175, 95, 255), outline=(130, 92, 40, 255), width=S)
    return g.resize((2*pw, 2*ph), Image.LANCZOS), pw, ph


def capas():
    mundos = [globo(36*k, 92*S, 18) for k in range(10)]                          # America, Europa, Asia
    diamantes = [diamante(k).resize((92*S, 92*S), Image.LANCZOS) for k in range(10)]
    perlado = fondo_perlado(T-12)
    fijo = base_fija()                                                           # lo quieto, con las sombras de lo que se mueve
    put(fijo, mundos[0], *centro(A_EAR)); put(fijo, diamantes[0], *centro(A_DIA)); put(fijo, perlado, *centro(A_TOU))
    m = Image.new("L", (W, W), 0); ImageDraw.Draw(m).ellipse([0, 0, W-1, W-1], fill=255)
    negro = Image.new("RGBA", (W, W), (0, 0, 0, 255)); negro.paste(fijo, (0, 0), m)
    cx, cy = (v//S for v in centro(A_CLK, R_DIAL)); tx, ty = (v//S for v in centro(A_TOU))
    hora, hx, hy = aguja(hand(hh, 39)); minuto, mx, my = aguja(hand(mm, 56), eje=True)
    g = Image.new("RGBA", ((T+8)*S,)*2, (0, 0, 0, 0)); put(g, anillo(T, 10, ORO_A, 0), (T+8)*S/2, (T+8)*S/2, 0, False); put(g, puente(T), (T+8)*S/2, (T+8)*S/2)
    return [([aligerar(negro.resize((454, 454), Image.LANCZOS))], [(0, 0)], None),
            ([hora], [(cx, cy)], ("mano", hx, hy, 150, 360)),
            ([minuto], [(cx, cy)], ("mano", mx, my, 153, 360)),
            ([suelta(i, 94) for i in mundos], [esquina(centro(A_EAR), 94)], 64),
            ([suelta(i, 94) for i in diamantes], [esquina(centro(A_DIA), 94)], 64),
            ([suelta(spr("07_tourbillon_jaula", 96), 100)], [(tx, ty)], ("mano", 50, 50, 154, 1440)),
            ([aligerar(g.resize((T+8, T+8), Image.LANCZOS))], [(tx - (T+8)//2, ty - (T+8)//2)], "encima")]


def armar(ruta):
    cs = capas(); constructor.construir(ruta, cs, "Astro V15", Image.new("RGBA", (454, 454), (0, 0, 0, 255)))
    constructor.construir(ruta, cs, "Astro V15", visor.cara(visor.leer(ruta), 10, 9, 0))


if __name__ == "__main__":
    ruta = destino("AstroV15"); armar(ruta); terminar(ruta)
