"""El archivo .hwt por dentro: mensajes, imagenes y contenedor.

    com.huawei.watchface = cabecera de 16 bytes | lista de elementos (protobuf) | tabla de imagenes | marca de 8 bytes | imagenes
    imagen               = 45 23 88 88 | ancho (2 bytes) | alto (2 bytes) | pixeles BGRA
    pixeles repetidos    = 89 67 45 23 | pixel BGRA | cantidad (4 bytes)

Autor: Miguel Guevara (devMiguelGuevara)
"""
import struct
import zipfile

import numpy as np
from PIL import Image

REPETIR = bytes([0x89, 0x67, 0x45, 0x23])
_REPETIR = struct.unpack("<I", REPETIR)[0]
INICIO_IMAGEN = bytes([0x45, 0x23, 0x88, 0x88])
MARCA_1 = b"\x55" * 8                               # formato 1
MARCA_2 = bytes.fromhex("5555555501000000")         # formato 2


# ---------------------------------------------------------------- mensajes (protobuf)
def leer_varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1
        r |= (c & 0x7F) << s
        if not c & 0x80:
            return r, i
        s += 7


def leer_mensaje(b):
    """bytes -> [(campo, tipo, valor), ...]. Devuelve None si no es un mensaje valido."""
    out, i = [], 0
    try:
        while i < len(b):
            k, i = leer_varint(b, i)
            campo, tipo = k >> 3, k & 7
            if campo == 0:
                return None
            if tipo == 0:
                v, i = leer_varint(b, i)
            elif tipo == 2:
                n, i = leer_varint(b, i)
                if i + n > len(b):
                    return None
                v = b[i:i + n]; i += n
            elif tipo == 5:
                v = struct.unpack("<I", b[i:i + 4])[0]; i += 4
            elif tipo == 1:
                v = struct.unpack("<Q", b[i:i + 8])[0]; i += 8
            else:
                return None
            out.append((campo, tipo, v))
    except (IndexError, struct.error):
        return None
    return out


def escribir_varint(v):
    if v < 0:
        v += 1 << 64
    out = bytearray()
    while True:
        b = v & 0x7F; v >>= 7
        if v:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def escribir_mensaje(msg):
    """[(campo, tipo, valor), ...] -> bytes. Un valor puede ser otra lista: queda como mensaje interno."""
    out = bytearray()
    for campo, tipo, v in msg:
        out += escribir_varint((campo << 3) | tipo)
        if tipo == 0:
            out += escribir_varint(v)
        elif tipo == 2:
            vb = v if isinstance(v, (bytes, bytearray)) else escribir_mensaje(v)
            out += escribir_varint(len(vb)) + vb
        elif tipo == 5:
            out += struct.pack("<I", v)
        elif tipo == 1:
            out += struct.pack("<Q", v)
    return bytes(out)


def con_signo(v):
    return v - (1 << 64) if v >= (1 << 63) else v


def decimal(x):
    """numero decimal listo para un campo de tipo 5 (los angulos del formato 1 van asi)"""
    return struct.unpack("<I", struct.pack("<f", x))[0]


def a_decimal(u32):
    return struct.unpack("<f", struct.pack("<I", u32))[0]


# ---------------------------------------------------------------- imagenes
def leer_imagen(cuerpo, desde):
    """devuelve (imagen RGBA, posicion donde termina)"""
    w, h = struct.unpack_from("<HH", cuerpo, desde + 4)
    inicio, total = desde + 8, w * h
    palabras = np.frombuffer(cuerpo, "<u4", min(3 * total, (len(cuerpo) - inicio) // 4), inicio)      # 1 palabra = 1 pixel BGRA
    marcas = np.flatnonzero(palabras == _REPETIR)
    px = np.zeros(total, "<u4"); i = n = 0
    while n < total:
        k = np.searchsorted(marcas, i)
        m = int(marcas[k]) if k < len(marcas) else i + total - n
        sueltos = min(m - i, total - n)
        px[n:n + sueltos] = palabras[i:i + sueltos]; n += sueltos; i += sueltos
        if n < total:
            veces = int(palabras[i + 2]); px[n:n + veces] = palabras[i + 1]; n += veces; i += 3
    bgra = px.view(np.uint8).reshape(h, w, 4)
    return Image.fromarray(bgra[..., [2, 1, 0, 3]].copy()), inicio + 4 * i


def escribir_imagen(img):
    img = img.convert("RGBA")
    px = np.asarray(img)[..., [2, 1, 0, 3]].copy().view("<u4").ravel()
    cambia = np.flatnonzero(px[1:] != px[:-1]) + 1                      # donde empieza cada grupo de pixeles iguales
    inicios = np.concatenate([[0], cambia]); veces = np.diff(np.concatenate([inicios, [len(px)]]))
    out = bytearray(INICIO_IMAGEN) + struct.pack("<HH", *img.size)
    for i, n in zip(inicios.tolist(), veces.tolist()):
        v = int(px[i])
        if n >= 2:
            out += REPETIR + struct.pack("<II", v, n)
        else:                                       # un pixel suelto nunca puede parecerse a la marca de repeticion
            out += struct.pack("<I", v ^ 1 if v == _REPETIR else v)
    return bytes(out)


# ---------------------------------------------------------------- contenedor
def empaquetar(elementos, imagenes, version, marca):
    """elementos: bytes de la lista; imagenes: imagenes ya codificadas, en orden (la primera es la "001")"""
    tabla, pos, cuerpo = bytearray(), 0, bytearray()
    for im in imagenes:
        tabla += struct.pack("<II", pos + 8, len(im))
        cuerpo += im; pos += len(im)
    cabecera = struct.pack("<HHIII", version, len(elementos), len(tabla), len(cuerpo) + 8, 0)
    return cabecera + elementos + bytes(tabla) + marca + bytes(cuerpo)


class Hwt:
    """un .hwt abierto: version (1 o 2), elementos, imagenes por nombre ("001"...) y descripcion"""

    def __init__(self, ruta):
        with zipfile.ZipFile(ruta) as z:
            self.archivos = {n: z.getinfo(n).file_size for n in z.namelist()}
            self.descripcion = z.read("description.xml").decode("utf-8", "replace")
            crudo = z.read("com.huawei.watchface")
        self.peso_binario = len(crudo)
        self.version, n_el, n_tabla, _, _ = struct.unpack("<HHIII", crudo[:16])
        self.lista = crudo[16:16 + n_el]
        tabla = crudo[16 + n_el:16 + n_el + n_tabla]
        cuerpo = crudo[16 + n_el + n_tabla:]                  # las posiciones se cuentan desde la marca
        self.pesos, self.imagenes = {}, {}
        for k in range(n_tabla // 8):
            pos, peso = struct.unpack_from("<II", tabla, 8 * k)
            nombre = "%03d" % (k + 1)
            self.pesos[nombre] = peso
            self.imagenes[nombre] = leer_imagen(cuerpo, pos)[0]

    def dato(self, etiqueta):
        a, b = "<%s>" % etiqueta, "</%s>" % etiqueta
        return self.descripcion.split(a)[1].split(b)[0] if a in self.descripcion else ""
