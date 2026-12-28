"""Lo que comparten los scripts de las caras: donde se guardan y como se comprueban.

Autor: Miguel Guevara (devMiguelGuevara)
"""
import os
import sys

from hwt import visor
from hwt.arte import RAIZ


def destino(nombre):
    """ruta del .hwt: la carpeta que se pase al ejecutar o, si no, salida/ en la raiz del repositorio"""
    carpeta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "salida")
    os.makedirs(carpeta, exist_ok=True)
    return os.path.join(carpeta, nombre + ".hwt")


def terminar(ruta):
    """relee el archivo, lo revisa contra los limites y deja una vista al lado"""
    visor.revisar(ruta)
    png = ruta[:-4] + ".png"
    visor.cara(visor.leer(ruta), 10, 9, 36).save(png)
    print("listo:", ruta, "| vista:", png)
