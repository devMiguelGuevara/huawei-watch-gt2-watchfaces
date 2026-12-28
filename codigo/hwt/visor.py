"""Dibuja una cara leyendo solo el .hwt, y la revisa contra los limites del reloj.

    python -m hwt.visor cara.hwt salida.png [hora minuto segundo] [toque]
    python -m hwt.visor gif cara.hwt salida.gif segundos|toques
    python -m hwt.visor revisar cara.hwt

Autor: Miguel Guevara (devMiguelGuevara)
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .constructor import LADO, _gif, redonda
from .formato import Hwt, a_decimal, con_signo, leer_mensaje

# lo que el reloj "sabe" cuando se dibuja en el PC. semana: 1 lunes .. 7 domingo; luna: 0 nueva .. 4 llena
EJEMPLO = dict(mes=12, dia=24, semana=4, luna=4, bateria=80, pulso=72, pasos=6482)
LIMITES = dict(archivo=2048 * 1024, binario=4096 * 1024, memoria=2_621_440, capas=25, imagen=750 * 1024)


def _d(m):
    return {c: v for c, _, v in leer_mensaje(m)}


def _punto(m):
    p = _d(m)
    return p.get(1, 0), p.get(2, 0)


def _valores(m, campo):
    return [v for c, _, v in leer_mensaje(m) if c == campo]


# ---------------------------------------------------------------- leer las capas
def _capas_1(h):
    capas = []
    for campo, _, el in leer_mensaje(h.lista):
        if campo != 1:
            continue
        tipo = _d(el).get(1, 0)
        if tipo == 0:
            q = _d(_d(el)[2])
            capas.append(dict(tipo="fija", nombres=[q[1].decode()], pos=(con_signo(q.get(2, 0)), con_signo(q.get(3, 0)))))
        elif tipo == 1:
            q = _d(_d(el)[3])
            capas.append(dict(tipo="gira", nombres=[q[1].decode()], pos=(con_signo(q[2]), con_signo(q[3])), lado=q[4], eje=(q[6], q[7]),
                              inicio=a_decimal(q[8]), fin=a_decimal(q[9]), dato=q[10]))
        elif tipo == 3:
            q = _d(_d(el)[5])
            capas.append(dict(tipo="texto", nombres=[], pos=(q[1], q[2]), caja=(q[3], q[4]), color=(q.get(5, 0), q.get(6, 0), q.get(7, 0)), dato=q[8]))
        elif tipo == 6:
            m = [v for c, _, v in leer_mensaje(el) if isinstance(v, (bytes, bytearray))][0]
            q = _d(m)
            capas.append(dict(tipo="lista", nombres=[v.decode() for v in _valores(m, 5)], pos=(q.get(1, 0), q.get(2, 0)), dato=q[3]))
    return capas


def _capas_2(h):
    capas = []
    for campo, _, el in leer_mensaje(h.lista):
        if campo != 1:
            continue
        grupo = []
        for c, tipo, v in leer_mensaje(el):
            if tipo != 2 or c not in (5, 8, 9) or not v:
                continue
            L = _d(v)
            if c == 8 and 5 in L:                                       # zona de toque
                r = _d(L[5]); grupo.append(dict(tipo="zona", nombres=[], pos=(r.get(1, 0), r.get(2, 0)), caja=(r[3], r[4]), dato=L[8]))
                continue
            if c == 8:                                                  # widget con un arco dentro
                L = _d(L[6])
            if L[2] == 1:
                q = _d(L[4]); grupo.append(dict(tipo="fija", nombres=[q[1].decode()], pos=_punto(q[2])))
            elif L[2] == 2:
                grupo.append(dict(tipo="lista", nombres=[n.decode() for n in _valores(L[5], 1)], pos=_punto(_d(L[5])[2]), dato=_d(L[5])[3]))
            elif L[2] == 3:
                grupo.append(dict(tipo="numero", nombres=[n.decode() for n in _valores(L[6], 1)], pos=_punto(_d(L[6])[3]), dato=_d(L[6])[5]))
            elif L[2] == 5:
                q = _d(L[8]); r = _d(q[2])
                grupo.append(dict(tipo="gira", nombres=[q[1].decode()], pos=(r.get(1, 0), r.get(2, 0)), lado=r[3], eje=_punto(q[3]),
                                  inicio=q.get(4, 0), fin=q[5], dato=q[6]))
            elif L[2] == 7:
                q = _d(L[10]); r = _d(q[2])
                grupo.append(dict(tipo="arco", nombres=[q[1].decode()], pos=(r.get(1, 0), r.get(2, 0)), centro=_punto(q[3]), radio=q[4],
                                  ancho=q[5], inicio=q.get(6, 0), fin=q[7], dato=q[8]))
            elif L[2] == 11:
                grupo.append(dict(tipo="animacion", nombres=[n.decode() for n in _valores(L[3], 1)], pos=_punto(_d(L[3])[2]), dato=None))
        capas += grupo
    return capas


def leer(ruta):
    """devuelve (Hwt, capas de abajo arriba)"""
    h = Hwt(ruta)
    return h, (_capas_2(h) if h.version == 2 else _capas_1(h))


# ---------------------------------------------------------------- dibujar
def _para_lista(h, m, s, f, toque):
    h12 = (h - 1) % 12 + 1; pasos = "%05d" % min(f["pasos"], 99999)
    return {59: h12 // 10, 60: h12 % 10, 61: m // 10, 62: m % 10, 63: s // 10, 64: s % 10, 50: int(h >= 12), 51: f["mes"], 52: f["semana"],
            54: f["bateria"] // 10, 70: f["dia"] // 10, 71: f["dia"] % 10, 72: 0, 116: f["luna"], 86: toque,
            65: int(pasos[4]), 66: int(pasos[3]), 67: int(pasos[2]), 68: int(pasos[1]), 69: int(pasos[0])}


def _para_girar(h, m, s, f):
    return {150: ((h % 12) + m / 60) / 12, 151: (h + m / 60) / 24, 153: m / 60, 154: s / 60, 118: f["mes"] / 12,
            156: (f["semana"] % 7) / 7, 157: f["pulso"] / 255, 163: f["bateria"] / 100}


def fuente_texto(tam):
    """letra para la fecha del formato 1, que en el reloj escribe el propio reloj"""
    try:
        return ImageFont.truetype("arial.ttf", tam)
    except OSError:
        return ImageFont.load_default(tam)


def _poner(g, C, im, lista, giro, f):
    if C["tipo"] == "fija":
        g.alpha_composite(im[0], C["pos"])
    elif C["tipo"] == "lista":
        g.alpha_composite(im[lista[C["dato"]]], C["pos"])
    elif C["tipo"] == "animacion":
        g.alpha_composite(im[0], C["pos"])
    elif C["tipo"] == "numero":                                          # la posicion es el centro
        cifras = [im[int(c)] for c in str({9: f["bateria"], 0: f["pasos"], 2: f["pulso"]}[C["dato"]])]
        x = C["pos"][0] - sum(i.width for i in cifras) // 2
        for i in cifras:
            g.alpha_composite(i, (x, C["pos"][1] - i.height // 2)); x += i.width
    elif C["tipo"] == "gira":
        A = C["lado"]; capa = Image.new("RGBA", (A, A), (0, 0, 0, 0))
        capa.alpha_composite(im[0], (A // 2 - C["eje"][0], A // 2 - C["eje"][1]))
        g.alpha_composite(capa.rotate(-(C["inicio"] + giro[C["dato"]] * (C["fin"] - C["inicio"])), Image.BICUBIC), C["pos"])
    elif C["tipo"] == "arco":
        a = np.array(im[0]); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]] + .5
        dx, dy = xx - C["centro"][0], yy - C["centro"][1]; ang = np.degrees(np.arctan2(dx, -dy))
        lleno = (C["fin"] - C["inicio"]) * giro[C["dato"]]
        ve = ((ang - C["inicio"]) % 360 <= lleno) & (np.abs(np.hypot(dx, dy) - C["radio"]) <= C["ancho"] / 2)
        a[~ve] = 0; g.alpha_composite(Image.fromarray(a, "RGBA"), C["pos"])
    elif C["tipo"] == "texto":
        (x, y), (w, h) = C["pos"], C["caja"]
        ImageDraw.Draw(g).text((x + w / 2, y + h / 2), str(f["dia"]), font=fuente_texto(26), fill=C["color"] + (255,), anchor="mm")


def cara(abierta, h=10, m=9, s=0, toque=0, **datos):
    """la cara a una hora dada, redonda. `abierta` es lo que devuelve leer(); `datos` cambia los de EJEMPLO"""
    hwt, capas = abierta; f = {**EJEMPLO, **datos}
    lista, giro = _para_lista(h, m, s, f, toque), _para_girar(h, m, s, f)
    g = Image.new("RGBA", (LADO, LADO), (0, 0, 0, 255))
    for C in capas:
        if C["tipo"] != "zona":
            _poner(g, C, [hwt.imagenes[n] for n in C["nombres"]], lista, giro, f)
    return redonda(g)


def animar(ruta, salida, modo="segundos", lado=320):
    """GIF de la cara: 30 segundos seguidos, o sus cinco estados al tocar"""
    abierta = leer(ruta)
    if modo == "toques":
        cuadros, ms = [cara(abierta, toque=k) for k in range(5)], 1500
    else:
        cuadros, ms = [cara(abierta, s=s) for s in range(30)], 1000
    with open(salida, "wb") as f:
        f.write(_gif(cuadros, lado, ms))


# ---------------------------------------------------------------- revisar
def memoria(abierta):
    """ancho x alto x 4 de la primera imagen de cada capa, mas la miniatura; una animacion cuenta todos sus cuadros"""
    hwt, capas = abierta; cuentan = {"001"}
    for C in capas:
        cuentan |= set(C["nombres"] if C["tipo"] == "animacion" else C["nombres"][:1])
    return sum(4 * hwt.imagenes[n].width * hwt.imagenes[n].height for n in cuentan)


def revisar(ruta):
    """escribe el resumen de la cara y devuelve la lista de problemas"""
    import os
    abierta = leer(ruta); h, capas = abierta
    print("%s | %s | formato %d" % (h.dato("title"), h.dato("author"), h.version))
    for k, C in enumerate(capas):
        extra = " | eje %s, %g grados" % (C["eje"], C["fin"] - C["inicio"]) if C["tipo"] == "gira" else ""
        tam = " | %d x %d px" % h.imagenes[C["nombres"][0]].size if C["nombres"] else " | zona de %d x %d" % C.get("caja", (0, 0))
        print("  %2d  %-9s dato %-5s en %-11s %2d img%s%s" % (k, C["tipo"], C.get("dato") if C.get("dato") is not None else "-", C["pos"], len(C["nombres"]), tam, extra))
    medidas = dict(archivo=os.path.getsize(ruta), binario=h.peso_binario, memoria=memoria(abierta), capas=len(capas), imagen=max(h.pesos.values()))
    problemas = []
    for k, v in medidas.items():
        mal = v > LIMITES[k]; aviso = mal and k == "memoria" and h.version == 1      # en el formato 1 se ha visto funcionar por encima
        problemas += [k] * (mal and not aviso)
        print("  %-8s %9d de %9d  %s" % (k, v, LIMITES[k], "alta, pero en formato 1 funciona" if aviso else "SE PASA" if mal else "bien"))
    return problemas


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    if sys.argv[1] == "revisar":
        sys.exit(1 if revisar(sys.argv[2]) else 0)
    if sys.argv[1] == "gif":
        animar(*sys.argv[2:5]); sys.exit()
    n = [int(x) for x in sys.argv[3:7]] + [None] * 4
    cara(leer(sys.argv[1]), *(v if v is not None else d for v, d in zip(n, (10, 9, 0, 0)))).save(sys.argv[2])
