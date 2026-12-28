"""Arma las siete caras y sus vistas (PNG y GIF) en la carpeta caras/ del repositorio.

Uso, desde codigo/:  python hacer_todo.py [carpeta]

Autor: Miguel Guevara (devMiguelGuevara)
"""
import importlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from hwt import visor
from hwt.arte import RAIZ

# (archivo, modulo, argumentos extra, que se anima en el GIF)
CARAS = (("AstroV15", "astro_v15", (), "segundos"), ("AstroV8", "astro_gira", (8,), "segundos"), ("AstroV2", "astro_gira", (2,), "segundos"),
         ("MareaTurquesa", "marea_turquesa", (), "segundos"), ("PlanetarioV2", "planetario_v2", (), "toques"),
         ("TableroV5", "tablero_v5", (), "toques"), ("AgenteMG", "agente_mg", (), "toques"))


def una(carpeta, nombre, modulo, extra, modo):
    ruta = os.path.join(carpeta, nombre + ".hwt"); vista = os.path.join(carpeta, "vistas", nombre)
    importlib.import_module("caras." + modulo).armar(ruta, *extra)
    visor.cara(visor.leer(ruta), 10, 9, 36).save(vista + ".png")
    visor.animar(ruta, vista + ".gif", modo)
    return ruta


if __name__ == "__main__":
    carpeta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "caras")
    os.makedirs(os.path.join(carpeta, "vistas"), exist_ok=True)
    with ProcessPoolExecutor(4) as grupo:
        rutas = [t.result() for t in [grupo.submit(una, carpeta, *c) for c in CARAS]]
    mal = [r for r in rutas if visor.revisar(r)]
    sys.exit("se pasan de los limites: %s" % mal if mal else 0)
