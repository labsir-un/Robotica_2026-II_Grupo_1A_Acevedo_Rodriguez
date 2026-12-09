<div align="center">

# 🤖 Laboratorio No. 03 — Robótica Industrial
## Análisis y Operación del Manipulador EPSON T3-401S

**Robótica 2026-II · Universidad Nacional de Colombia**

![Robot](https://img.shields.io/badge/Robot-EPSON%20T3--401S-003399?style=for-the-badge)
![Software](https://img.shields.io/badge/Software-EPSON%20RC%2B%207.0-0055CC?style=for-the-badge)
![Lenguaje](https://img.shields.io/badge/Lenguaje-SPEL%2B-orange?style=for-the-badge)
![Estado](https://img.shields.io/badge/Estado-En%20desarrollo-yellow?style=for-the-badge)

</div>

---

## 👥 Integrantes

| Nombre | Correo institucional | GitHub |
|---|---|---|
| Jose Manuel Rodríguez Sandoval | josrodriguezsa@unal.edu.co | [@Chemarod1406](https://github.com/Chemarod1406) |
| Leonardo Acevedo Monroy | leacevedo@unal.edu.co | [@LeonardoA29](https://github.com/LeonardoA29) |

> **Fecha de entrega:** `DD/MM/2026`

---

## 📑 Tabla de contenido (13 Requerimientos de la Guía)

1. [Introducción](#-introducción)
2. [Req. 1 — Cuadro comparativo: EPSON T3-401S vs Motoman MH6 vs ABB IRB140](#1--cuadro-comparativo-epson-t3-401s-vs-motoman-mh6-vs-abb-irb140)
3. [Req. 2 — Configuraciones iniciales: Posición Home](#2--configuraciones-iniciales-posición-home)
4. [Req. 3 — Procedimiento de movimientos manuales (Articulaciones y Cartesiano)](#3--movimientos-manuales)
5. [Req. 4 — Niveles de velocidad manual](#4--niveles-de-velocidad)
6. [Req. 5 — EPSON RC+ 7.0: funcionalidades, trayectorias y comunicación](#5--epson-rc-70-funcionalidades-trayectorias-y-comunicación)
7. [Req. 6 — Análisis comparativo: EPSON RC+ 7.0 vs RoboDK vs RobotStudio](#6--epson-rc-70-vs-robodk-vs-robotstudio)
8. [Req. 7 — Diseño técnico del gripper neumático por vacío y E/S digitales](#7--diseño-técnico-del-gripper-neumático-por-vacío)
9. [Req. 8 — Diagrama de flujo de la rutina (Patrón Caballo de Ajedrez)](#8--diagrama-de-flujo-de-acciones-del-robot)
10. [Req. 9 — Plano de planta (Cubeta 6x5 y posiciones iniciales)](#9--plano-de-planta)
11. [Req. 10 — Código desarrollado en EPSON RC+ 7.0 (SPEL+)](#10--código-desarrollado-en-epson-rc-70)
12. [Req. 11, 12 y 13 — Videos (Simulación, Implementación Física y Gripper con Intro LabSIR)](#11--videos)
13. [Referencias](#-referencias)

---

## 📖 Introducción

Este laboratorio tiene como objetivo analizar las características técnicas, configuraciones iniciales y operación del manipulador tipo SCARA **EPSON T3-401S** mediante el entorno **EPSON RC+ 7.0**. Como complemento a los laboratorios anteriores ([Laboratorio N°1](https://github.com/labsir-un/Robotica_2026-II_Grupo_1A_Acevedo_Rodriguez/tree/main/Laboratorio%20No.%2001%20-%20Rob%C3%B3tica%20Industrial%20ABB%20IRB140%20y%20RobotStudio) y [Laboratorio N°2](https://github.com/labsir-un/Robotica_2026-II_Grupo_1A_Acevedo_Rodriguez/tree/main/Laboratorio%20No.%2002%20-%20Rob%C3%B3tica%20Industrial%20Motoman%20MH6%20y%20RoboDK)), se compara este robot y su software frente a los manipuladores antropomorfos previamente estudiados, culminando con el diseño de un gripper neumático por vacío y la programación de una rutina de manipulación alternada sobre una cubeta de 30 huevos ($6\times 5$) siguiendo los movimientos del caballo en el ajedrez.

---

## 1. 📊 Cuadro comparativo: EPSON T3-401S vs Motoman MH6 vs ABB IRB140

| Característica | EPSON T3-401S | Yaskawa Motoman MH6 | ABB IRB140 |
|---|---|---|---|
| Fabricante | Epson | Yaskawa | ABB |
| Configuración | SCARA | Articulado | Articulado |
| Grados de libertad | 4 | 6 | 6 |
| Carga máxima (payload) | 3 kg | 6 Kg | 6 Kg |
| Alcance máximo | 0.4 m | 1.422 m | 0.8 m |
| Repetibilidad | ±0.02 mm (J1, J2,J3), ±0.02° (J4) | 0.08 mm | 0.03 mm |
| Peso del robot | 16 kg | 130 kg | 98 Kg |
||**Velocidad máx. por eje** |||
|Eje 1| 3700mm/s | 220°/s|200°/s|
|Eje 2| 3700mm/s | 200°/s|200°/s|
|Eje 3| 1000 mm/s | 220°/s|260°/s|
|Eje 4| 2600°/s | 410°/s|360°/s|
|Eje 5| N/A | 410°/s|360°/s|
|Eje 6| N/A | 610°/s|450°/s|
| |**Rango de movimiento por eje**|||
|Eje 1| +132° a -132° | +170° a -170°|+180° a -180°|
|Eje 2| +141° a -141° | +155° a -90°|+110° a -90°|
|Eje 3| 0 a -150 mm | +250° a -175°|+50° a -230°|
|Eje 4| +360° a -360° | +180° a -180°|+200° a -200°|
|Eje 5| N/A | +225° a -45°|+115° a -115°|
|Eje 6| N/A | +360° a -360°|+400° a -400°|
|-|-|-|-|
| Controlador | Integrado en la base | DX100 | IRC5 |
| Lenguaje de programación | SPEL+ | INFORM III | RAPID |
| Montaje | Mesa / Piso (pernos M8) | Permite montaje en piso, pared y techo M18 | Permite montaje en piso, pared o suspendido con anclaje mediante pernos M12 |
| Protección (IP) | IP20 | IP67 | IP67 |
| Aplicaciones típicas | Pick & Place de alta velocidad, ensamblaje ligero y dispensado | Soldadura, empaque y ensamblaje | Remoción de material, empaque, soldadura y ensamblaje |

---

## 2. 🏠 Configuraciones iniciales: Posición Home

### Posición de cada articulación

| Articulación | Tipo de movimiento | Posición en Home | Pulsos de encoder |
|---|:---:|:---:|:---:|
| J1 | Rotacional (Base) | `90.000°` | *204800* |
| J2 | Rotacional (Codo) | `0.000°` | *0* |
| J3 | Prismático (Eje Z) | `0.000 mm` | *0* |
| J4 | Rotacional (Muñeca U) | `0.000°` | *0* |

### Descripción y definición de Home

* **Descripción:** Es el punto en el que el robot tiene igual rango de movimiento en ambos sentidos de todas sus articulaciones, el home por defecto le da 42° de giro en dirección horario de la articulación 1, mientras que con este home la articulación 1 tiene ±132° en ambas direcciones de giro.
* **Manera como se define:** *Describir el procedimiento desde `Robot Manager -> Home Config` (botón `Teach` / `Set`) o mediante el comando `HomeSet` en SPEL+.*

---

## 3. 🕹️ Movimientos manuales

### 3.1 Procedimiento general

1. Encender el controlador del manipulador EPSON T3-401S y verificar la conexión con **EPSON RC+ 7.0**.
2. Abrir **Robot Manager** (`F6`) y seleccionar la pestaña **Jog & Teach**.
3. Habilitar los servomotores pulsando **`Motor On`** y seleccionar el nivel de potencia (`Low` o `High`).
4. Elegir el modo de movimiento (`Joint` para articulaciones o `World`/`Tool` para cartesiano) y el nivel de velocidad (`Low`, `Medium`, `High`).
5. Desplazar el manipulador usando los botones de control en pantalla o las teclas asignadas.

> El **botón de paro de emergencia** (Emergency Stop) siempre está disponible físicamente para desenergizar los motores ante cualquier imprevisto.

### 3.2 Teclas y controles por movimiento

**Modo articulaciones (`Joint`)**

| Eje | Articulación | Control / Tecla (−) | Control / Tecla (+) |
|---|---|---|---|
| J1 | Giro de la base | `J1 -` | `J1 +` |
| J2 | Giro del brazo (codo) | `J2 -` | `J2 +` |
| J3 | Desplazamiento vertical (Eje Z) | `J3 -` | `J3 +` |
| J4 | Rotación de la herramienta (Eje U) | `J4 -` | `J4 +` |

**Cambio a modo cartesiano (`World` / `Tool` / `Local`)**

En el menú desplegable **Mode** dentro de *Jog & Teach*, se cambia de **`Joint`** a **`World`** (coordenadas cartesianas respecto a la base):

**Joint → World → Tool → Local**

**Traslación y rotación en los ejes X, Y, Z**

| Movimiento | Eje | Control / Tecla (−) | Control / Tecla (+) |
|---|---|---|---|
| Traslación en X | Eje X | `X -` | `X +` |
| Traslación en Y | Eje Y | `Y -` | `Y +` |
| Traslación en Z | Eje Z | `Z -` | `Z +` |
| Rotación alrededor de Z (Roll) | Eje U | `U -` | `U +` |

*(Nota: Al ser un robot SCARA de 4 GDL, no dispone de rotaciones independientes alrededor de los ejes X e Y, únicamente traslación en X, Y, Z y rotación en Z/U).*

![Controles Jog & Teach en EPSON RC+ 7.0](Img/jog_and_teach.png)

---

## 4. ⚡ Niveles de velocidad

| Nivel | Descripción | Uso típico |
|---|---|---|
| **Low** | Velocidad baja (*~5% - 10%*) | Aproximación fina a los huevos y enseñanza de puntos (`Teach`). |
| **Medium** | Velocidad media (*~25% - 50%*) | Desplazamientos intermedios dentro del espacio de trabajo. |
| **High** | Velocidad alta (*100% manual*) | Traslados largos en espacio libre de obstáculos. |
| **Step / Inching** | Desplazamiento incremental fijo | Ajustes milimétricos o angulares exactos por cada pulsación. |

### Cómo se cambia entre niveles

En la pestaña **Jog & Teach** de *Robot Manager*, se despliega el selector **`Speed`** (o mediante las teclas rápidas de velocidad del entorno) para alternar entre niveles:

**Low ⇄ Medium ⇄ High**

### Cómo se identifica el nivel en pantalla

* **En Robot Manager:** El selector desplegable **`Speed`** indica textualmente el nivel activo (`Low`, `Medium` o `High`), acompañado del indicador de potencia (`Power: Low / High`).
* **En la barra de estado inferior de EPSON RC+ 7.0:** Se muestran los indicadores del estado de comunicación del controlador, estado de servomotores (`Motor On/Off`) y modo de ejecución activo.

![Niveles de velocidad en EPSON RC+ 7.0](Img/velocidad_manual.png)

---

## 5. 🧩 EPSON RC+ 7.0: funcionalidades, trayectorias y comunicación

### 5.1 Funcionalidades principales

- **Gestión de proyectos:** agrupa programas (`.prg`), puntos (`.pts`) y etiquetas de E/S en un solo proyecto.
- **Editor y compilador SPEL+:** resaltado de sintaxis, ayuda de escritura y detección de errores al compilar (*Build*).
- **Robot Manager:** encendido de motores, movimiento manual (*Jog & Teach*), enseñanza de puntos y definición de Tool, Local, Pallet y rangos de trabajo.
- **Simulador 3D:** permite probar la rutina con un controlador virtual antes de ejecutarla en el robot real.
- **Monitor de E/S:** visualiza y fuerza entradas y salidas digitales, útil para probar el gripper.
- **Depuración:** ejecución paso a paso, puntos de interrupción y observación de variables.
- **Ventanas Run y Command:** ejecución del programa y envío de instrucciones individuales al controlador.

### 5.2 Diferencias entre los tipos de trayectorias en EPSON RC+ 7.0

| Instrucción | Tipo de interpolación | Trayectoria del efector | Uso típico | Ejemplo |
|---|---|---|---|---|
| **`Go`** | Punto a punto (articular) | No necesariamente recta; las articulaciones se mueven de forma coordinada hasta el destino | Desplazamientos rápidos sin obstáculos | `Go P1` |
| **`Move`** | Lineal (cartesiana) | Línea recta entre la posición actual y el destino | Aproximaciones y retiradas precisas, dispensado | `Move P1` |
| **`Jump`** | Punto a punto en forma de puerta | Sube en Z, se desplaza horizontalmente y baja en Z | Pick & Place, esquivando objetos | `Jump P1 LimZ -10` |
| **`Arc` / `Arc3`** | Circular | Arco que pasa por un punto intermedio hasta el punto final; `Arc` se usa para arcos en el plano horizontal y `Arc3` en el espacio 3D | Contornos curvos, sellado | `Arc P2, P3` |

La velocidad y aceleración de `Go` y `Jump` se ajustan con `Speed` y `Accel`; las de `Move`, `Arc` y `Arc3` con `SpeedS` y `AccelS`.

En esta práctica `Jump` es la instrucción más conveniente, porque permite trasladar cada huevo por encima de los demás. La altura del salto se controla con `LimZ` y la forma de la trayectoria con `Arch`.

### 5.3 ¿Qué hace EPSON RC+ 7.0 para mover el manipulador y cómo se comunica?

EPSON RC+ 7.0 es el entorno de desarrollo instalado en el PC. El usuario escribe el programa en SPEL+ y define los puntos; el software lo compila y lo transfiere al controlador, que en el T3-401S está integrado en el propio manipulador. El controlador interpreta las instrucciones, calcula la cinemática y las trayectorias, y controla los servomotores usando la realimentación de los encoders. También gestiona las E/S digitales y las condiciones de seguridad, como el paro de emergencia.

**Comunicación PC – robot**

| Medio | Detalle |
|---|---|
| **USB** | Puerto de desarrollo (USB 2.0, conector tipo B en el manipulador). Es la conexión directa entre PC y robot. |
| **Ethernet** | Puerto LAN del manipulador; requiere configurar direcciones IP compatibles. |

La conexión se configura en `Setup → PC to Controller Communications`, donde se selecciona la conexión y se pulsa `Connect`.

**Secuencia de operación:** conectar el PC → abrir o crear el proyecto → enseñar los puntos → compilar (*Build*) → encender motores (`Motor On`) → ejecutar desde la ventana *Run*.

---

## 6. ⚖️ EPSON RC+ 7.0 vs RoboDK vs RobotStudio

| Criterio | EPSON RC+ 7.0 | RoboDK | RobotStudio |
|---|---|---|---|
| Fabricante | Epson | RoboDK Inc | ABB |
| Marcas de robot soportadas | Únicamente Epson | 80 Marcas | Únicamente ABB |
| Lenguaje / post-procesadores | SPEL+ | 100 Postprocesadores | RAPID |
| Simulación | Simulador 3D integrado con controlador virtual | Herramientas de simulación básicas-intermedias | Simulación avanzada |
| API / scripting | API externa (.NET, C#, LabVIEW) | Compatibilidad con múltiples lenguajes de alto nivel como MATLAB | Baja, de forma nativa |
| Licencia / costo | Incluido con manipuladores Epson | 145USD/año Licencia educativa | Gratuito para instituciones calificadas |
| Curva de aprendizaje | Rápida, interfaz intuitiva enfocada en puntos y rutinas SPEL+ | Aprendizaje rápido debido al uso de lenguajes muy conocidos como Python | Más lenta debido a la gran variedad de opciones que ofrece la interfaz |
| Aplicaciones | Puesta en marcha rápida, celdas Pick & Place, control directo de E/S y visión | Desarrollo rápido de rutinas apoyado en lenguajes de programación que facilitan la creación de trayectorias complejas | Desarrollo profesional con simulación de físicas realistas y que permiten una alta depuración del programa fuera de línea antes de correrlo en el manipulador |

### ¿Qué significa para el equipo cada una de estas herramientas?

* **EPSON RC+ 7.0:** Epson influyó en aprender a programar trayectorias desde una persepctiva un poco menos visual y más numérica
* **RoboDK:** Abrió la posibilidad de usar herramientas de aplicaciones externas para facilitar muchísimo el trazado de trayectorias, como en su momento fue el trazar los nombres de los integrantes del grupo.
* **RobotStudio:** Fue la introducción a el campo de programación de manipuladores, ofrecia un interfaz algo compleja pero muy visual que facilitaba rectificar y diseñar las trayectorias,

---

## 7. 🔧 Diseño técnico del gripper neumático por vacío

El efector final sujeta el huevo con una ventosa de fuelle. El vacío se genera con un eyector por efecto Venturi, alimentado con aire comprimido a través de una electroválvula 5/2 monoestable (accionada por solenoide, retorno por muelle) y comandada por la salida digital `DO_09`.

### 7.1 Componentes utilizados

| Componente | Cantidad | Función |
|---|:---:|---|
| Ventosa de fuelle, Ø exterior ≈ 47 mm | 1 | Contacto con el huevo; el fuelle absorbe pequeñas diferencias de altura y amortigua el contacto |
| Racor de la ventosa, vástago hueco y dos tuercas | 1 juego | Fijan la ventosa al soporte y conducen el vacío |
| Soporte con abrazadera de Ø16 mm | 1 | Une la ventosa al eje J3/J4 del manipulador |
| Eyector Venturi | 1 | Genera el vacío a partir del aire comprimido |
| Electroválvula 5/2 monoestable | 1 | Habilita o corta el aire hacia el eyector |
| Suministro de aire comprimido con regulación | 1 | Alimentación neumática |
| Fuente de 24 V DC | 1 | Alimentación de la bobina |
| Mangueras y racores | — | Conexiones neumáticas |

![Vistas del gripper](Img/gripper_cad.png)

**Geometría del conjunto (tomada del CAD):**

- Dimensiones totales: 112 × 52 × 80,3 mm.
- La ventosa queda desplazada 68,4 mm en X respecto al eje J4, y su cara de contacto 37,2 mm por debajo de la base del soporte.
- Por ese desplazamiento se definió la herramienta **`Tool 1`** = (X 68,4; Y −0,5; Z −37,2; U 0), de modo que los puntos programados correspondan al centro de la ventosa.

**Estimación del vacío necesario.** Suponiendo un huevo de 70 g, un factor de seguridad de 4 y un diámetro efectivo de contacto de 20 mm:

$$F = 4 \cdot m \cdot g = 4 \cdot 0{,}070 \cdot 9{,}81 \approx 2{,}75\ \text{N}$$

$$\Delta P = \frac{F}{\pi d^2/4} = \frac{2{,}75}{\pi (0{,}020)^2/4} \approx 8{,}7\ \text{kPa}$$

Basta un vacío moderado, lo que reduce el riesgo de dañar la cáscara.

### 7.2 Diagrama esquemático y configuración de E/S digitales

![Esquema neumático y eléctrico del gripper](Img/esquema_gripper.png)

| Señal en EPSON RC+ | Terminal del controlador | Dispositivo conectado | Estado / Lógica |
|---|---|---|---|
| **`DO_09`** (salida digital, bit 9) | Conector de salidas estándar: pin 15 (Out 9), común en pin 14 | Bobina Y1 de la electroválvula | `Off DO_09`: bobina sin energía, **succión activa** · `On DO_09`: bobina energizada, **succión apagada** |

Según el manual del manipulador, las salidas estándar trabajan entre 12 y 24 V DC, con una corriente típica máxima de 100 mA por salida.

### 7.3 Secuencia de operación

| Etapa | Instrucción | Efecto |
|---|---|---|
| Reposo | `On DO_09` | Succión apagada |
| Aproximación | `Jump P(n) LimZ 0` | La ventosa baja sobre el huevo |
| Tomar | `Off DO_09` + `Wait 0.5` | Se activa el vacío y se espera a que se establezca |
| Trasladar | `Jump P(m) LimZ 0` | El huevo se lleva por encima de los demás |
| Soltar | `On DO_09` + `Wait 0.5` | Se corta el aire y se libera el huevo |

> **Consideración de seguridad:** como la succión corresponde a la posición de reposo de la válvula, si se pierde la señal eléctrica el huevo permanece sujeto mientras haya aire comprimido. Como contrapartida, el programa debe ejecutar `On DO_09` al iniciar y al terminar para no consumir aire en vacío.
---

## 8. 🔀 Diagrama de flujo de acciones del robot
Para realizar la trayectoria especificada es necesario calibrar los puntos extremos de la cubeta para poder hacer el mapa de puntos correspondientes a cada posción del caballo dentro del tablero. Una vez calibrados los puntos *Origen*, *PuntoX* y *Punto Y*, se da inicio a la rutina.

```mermaid
flowchart TD
    A([Inicio]) --> B[Calcular puntos de la trayectoria a para cada huevo]
    B --> C[Energizar motores]
    C --> Z[Mover a posición Home]
    Z --> D[Ubicar Huevo 1 y Huevo 2 en extremos opuestos de la cubeta 6x5]
    D --> E[Seleccionar Huevo A y definir salto válido en L]
    E --> F[Jump a posición actual -> Activar vacío On 0 -> Jump a destino -> Liberar Off 0]
    F --> G[Seleccionar Huevo B y definir salto válido en L]
    G --> H[Jump a posición actual -> Activar vacío On 0 -> Jump a destino -> Liberar Off 0]
    H --> I{¿Se recorrieron las 30 posiciones?}
    I -- No --> E
    I -- Sí --> J[Regresar a Home y apagar motores]
    J --> K([Fin])
```

---

## 9. 🗺️ Plano de planta


![Plano de planta EPSON T3-401S](Img/plano_de_planta_page_0001.jpg)



---

## 10. ♞ Código desarrollado en EPSON RC+ 7.0

### 10.1 Lógica de trayectoria alternada (Patrón Caballo de Ajedrez 6x5)

Partiendo con dos huevos ubicados en extremos opuestos de la cubeta de **6 filas $\times$ 5 columnas** ($30$ posiciones), la rutina mueve alternadamente un huevo y luego el otro siguiendo exclusivamente saltos en "L", visitando **todas las 30 celdas** sin colisión.

![Secuencia de movimientos caballo 6x5](Img/matriz_caballo.png)

### 10.2 Fragmento principal en lenguaje SPEL+

    Global Integer gHuevoF(2, 30)
    Global Integer gHuevoC(2, 30)

    Function main
        Integer nPaso
        GeneraTablero(0, 180)
        On DO_09
        If Not PreparaTablero(0.0, 90.0) Then
            Exit Function
        EndIf
        Home

        If Not GuardaRuta(1, 1, 5) Then
            Exit Function
        EndIf
        If Not GuardaRuta(2, 6, 1) Then
            Exit Function
        EndIf
        If Not RutasSinChoque Then
            Exit Function
        EndIf

        For nPaso = 1 To 29
            If Not MueveHuevo(1, nPaso) Then
                Exit Function
            EndIf
            If Not MueveHuevo(2, nPaso) Then
                Exit Function
            EndIf
        Next nPaso
        On DO_09
        Home
        Print "Reto completado: cada huevo recorrio las 30 posiciones."
    Fend

📁 **Código completo y puntos anexos en el repositorio:** [`Main.prg`](src/Main.prg) | [`Points.pts`](src/Points.pts)

---

## 11. 🎬 Videos

| Requerimiento | Video | Enlace |
|---|---|---|
| Req. 11 | Video de simulación en EPSON RC+ 7.0 (trayectoria completa 6x5) | [▶️ Ver video](https://youtu.be/enlace-simulacion) |
| Req. 12 | Evidencia de implementación física en el manipulador EPSON T3-401S | [▶️ Ver video](https://youtu.be/enlace-fisico) |
| Req. 13 | Video demostrativo del gripper neumático levantando un huevo de manera segura | [▶️ Ver video](https://youtu.be/enlace-gripper) |

---

## 📚 Referencias

1. Seiko Epson Corporation. (s. f.). _EPSON T3-401S SCARA Robot Manual & Specifications_ [Ficha técnica, PDF].
2. Seiko Epson Corporation. (s. f.). _EPSON RC+ 7.0 User's Guide & SPEL+ Language Reference_.
3. Yaskawa Motoman. (s. f.). _Motoman MH6R robot — adatlap_ [Ficha técnica, PDF]. Archivo local: `1431-motoman-mh6r-robot-adatlap.pdf`.
4. ABB Robotics. (s. f.). _Product specification - IRB 140_ [Ficha técnica, PDF].
