# 4. Los datos: qué significa cada número

Cada capa que se mueve se liga a un número de dato. Hay cuatro grupos, y **no se mezclan**: el 9 es la batería en un número y otra cosa en una zona.

## Para girar

Se usan en `("mano", px, py, DATO, grados)`. Van de 0 a 1.

| Dato | Qué es | |
|---|---|---|
| **150** | Hora de 12 h: una vuelta cada 12 horas | ✅ |
| **151** | Hora de 24 h: una vuelta al día | ✅ |
| **153** | Minutos; salta cada minuto | ✅ |
| **154** | Segundos; un paso por segundo | ✅ |
| **118** | Mes. Enero vale 1/12 y diciembre 12/12 | ✅ |
| **156** | Día de la semana. Domingo vale 0, lunes 1/7… | ✅ |
| **157** | Pulso. Vale **pulso ÷ 255** | ✅ |
| 155 | Día del mes | 🟡 |
| 158 a 162 | Calorías, veces de pie, ejercicio, pasos, VO₂ máx. | 🟡 |
| 163 | Batería | 🟡 |
| 164, 165, 171 | Segunda zona horaria: hora de 12 h, de 24 h y minuto | 🟡 |
| 167 a 170, 172 | Temperatura, calidad del aire, presión, altitud, estrés | 🟡 |

## Para elegir una imagen

Se usan como `dato` de una lista.

| Dato | Qué es | Imágenes | |
|---|---|---|---|
| **59 / 60** | Hora: decenas / unidades | 3 / 10 | ✅ |
| **61 / 62** | Minuto: decenas / unidades | 6 / 10 | ✅ |
| **64** | Segundo: unidades | 10 | ✅ |
| 63 | Segundo: decenas | 6 | 🟡 |
| **70 / 71** | Día del mes: decenas / unidades | 4 / 10 | ✅ |
| **51** | Mes. La primera imagen es **relleno**; luego, enero a diciembre | 13 | ✅ |
| **52** | Día de la semana. La primera es **relleno**; luego, lunes a domingo | 8 | ✅ |
| **54** | Batería en niveles, de 0 % a 100 % | 11 | ✅ |
| **65 a 69** | Pasos: unidades, decenas, centenas, millares, decenas de millar | 10 | ✅ |
| **116** | Fase de la luna, de nueva a menguante | 8 | ✅ |
| **86** | Pantalla elegida al tocar | 5 | ✅ |
| 50 | AM / PM | 2 | 🟡 |
| 53 | Clima | hasta 13 | 🟡 |
| 72 | Hay mensajes sin leer | 2 | 🟡 |
| 139 | Signo del zodiaco | 12 | 🟡 |

La hora sigue el formato de 12 o 24 horas del reloj. En 24 h, la decena llega a 2: por eso son 3 imágenes.

## Para escribir un número

Se usan en `("numero", DATO)`, con las 10 imágenes de los dígitos.

| Dato | Qué es | |
|---|---|---|
| **0** | Pasos | ✅ |
| **2** | Pulso | ✅ |
| **9** | Batería | ✅ |

## Para una zona

Se usan en `("zona", APP, ancho, alto)`. Están en el [capítulo 5](05-toques-y-pantallas.md).

## Recetas

**Hora digital.** Cuatro listas que comparten los mismos diez dígitos:

```python
d = [digito(i) for i in range(10)]
capas += [(d[:3], [(126, 309)], 59), (d, [(172, 309)], 60), (d[:6], [(236, 309)], 61), (d, [(282, 309)], 62)]
```

**Un anillo de meses.** Los doce nombres van fijos en el fondo, y una casilla que gira con el dato 118 señala el actual. Así lo hace [Planetario V2](../codigo/caras/planetario_v2.py).

**Una barra de pasos que no se queda corta.** Los pasos van de 0 a más de 10 000, y una barra proporcional casi no se movería. Se usan cinco listas superpuestas, una por cada dígito (65 a 69): cada una enciende la barra que corresponde a su dígito y gana la más alta. Está en `barra_pasos` de [Agente MG](../codigo/caras/agente_mg.py).

**Una barra de pulso.** Como el dato vale pulso ÷ 255, una barra de 0 a 255 siempre se vería a medias. Decide tu rango (por ejemplo, de 50 a 120) y ajusta los ángulos del arco para que esos valores caigan en los extremos: es lo que hace `barra_pulso`.

**Movimiento casi imperceptible.** Un dato lento con muchos grados: el 151 con 26 000° al día son unos 18° por minuto.

Siguiente: [Toques y varias pantallas](05-toques-y-pantallas.md)
