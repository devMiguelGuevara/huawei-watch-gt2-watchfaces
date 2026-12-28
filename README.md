# Caras para el Huawei Watch GT 2

Siete caras listas para usar, el código que las crea y un manual para que hagas la tuya.

Creado por **Miguel Guevara** · [devMiguelGuevara](https://github.com/devMiguelGuevara)

| [![Astro V15](caras/vistas/AstroV15.gif)](caras/README.md#astro-v15) | [![Planetario V2](caras/vistas/PlanetarioV2.gif)](caras/README.md#planetario-v2) | [![Agente MG](caras/vistas/AgenteMG.gif)](caras/README.md#agente-mg) |
|:---:|:---:|:---:|
| **Astro V15**<br>[Descargar](caras/AstroV15.hwt?raw=true) | **Planetario V2**<br>[Descargar](caras/PlanetarioV2.hwt?raw=true) | **Agente MG**<br>[Descargar](caras/AgenteMG.hwt?raw=true) |

| [![Tablero V5](caras/vistas/TableroV5.gif)](caras/README.md#tablero-v5) | [![Marea Turquesa](caras/vistas/MareaTurquesa.gif)](caras/README.md#marea-turquesa) | [![Astro V8](caras/vistas/AstroV8.gif)](caras/README.md#astro-v8) | [![Astro V2](caras/vistas/AstroV2.gif)](caras/README.md#astro-v2) |
|:---:|:---:|:---:|:---:|
| **Tablero V5**<br>[Descargar](caras/TableroV5.hwt?raw=true) | **Marea Turquesa**<br>[Descargar](caras/MareaTurquesa.hwt?raw=true) | **Astro V8**<br>[Descargar](caras/AstroV8.hwt?raw=true) | **Astro V2**<br>[Descargar](caras/AstroV2.hwt?raw=true) |

## Solo quiero usar una cara

1. Descarga el `.hwt`.
2. Pásalo al teléfono.
3. Instálalo en el reloj con una herramienta que acepte archivos `.hwt` ([más detalles](manual/07-vista-previa-y-reloj.md#pasarla-al-reloj)).

Son para el **Huawei Watch GT 2 de 46 mm** (454 × 454). En otros modelos no están probadas.

## Quiero hacer la mía

```bash
pip install -r requirements.txt
cd codigo
python -m caras.plantilla
```

Con eso tienes una cara completa en `salida/`. Cambia sus dibujos y sigue el **[manual](manual/README.md)**:

| | |
|---|---|
| [El reloj y sus límites](manual/01-el-reloj-y-sus-limites.md) | Qué puede hacer y cuánto cabe |
| [Tu primera cara](manual/02-tu-primera-cara.md) | De cero a un `.hwt` |
| [Las capas](manual/03-las-capas.md) | Fijas, que giran, listas, números, arcos |
| [Los datos](manual/04-los-datos.md) | Qué significa cada número |
| [Toques y varias pantallas](manual/05-toques-y-pantallas.md) | Cinco pantallas en una cara |
| [El arte](manual/06-el-arte.md) | Tamaños, sprites y cómo pedir las piezas |
| [Vista previa y paso al reloj](manual/07-vista-previa-y-reloj.md) | Revisar e instalar |
| [Errores y recomendaciones](manual/08-errores-y-recomendaciones.md) | Lo que aprendimos fallando |
| [El archivo por dentro](manual/09-el-archivo-por-dentro.md) | El formato, byte a byte |
| [Lo que falta](manual/10-lo-que-falta.md) | La galería editable y otros pendientes |

## Qué hay en cada carpeta

```text
caras/     las siete caras (.hwt), sus vistas y su historia
manual/    cómo se construye una cara, paso a paso
codigo/    hwt/    leer, armar, dibujar y revisar archivos .hwt
           caras/  un script por cara, y la plantilla
arte/      las piezas originales y las letras
```

Para volver a crear las siete caras: `cd codigo` y `python hacer_todo.py`.

## Cómo se hizo

Todo parte de estudiar caras existentes para este reloj y la información pública sobre su formato: abrir sus archivos, entender qué hace cada número y probarlo en caras propias. Lo que funcionó está aquí como código; lo que no, en los capítulos [8](manual/08-errores-y-recomendaciones.md) y [10](manual/10-lo-que-falta.md).

## Licencias

- **Código y manual:** [MIT](LICENSE).
- **Caras y arte:** [CC BY-NC 4.0](LICENSE-ARTE.md). Úsalas, modifícalas y compártelas citando a Miguel Guevara, sin venderlas.
- **Fotos** de Agente MG: [dominio público (CC0)](arte/agente/FOTOS.md).
- **Letras** Orbitron y Cinzel: [SIL Open Font License 1.1](arte/fuentes/LICENCIAS.md).

Proyecto personal, sin relación con Huawei ni con ninguna marca de relojes. Instalar caras propias es responsabilidad de cada persona.
