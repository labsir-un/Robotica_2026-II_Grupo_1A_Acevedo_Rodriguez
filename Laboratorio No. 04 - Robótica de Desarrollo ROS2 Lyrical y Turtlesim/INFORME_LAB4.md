# Informe técnico del laboratorio 4 · ROS 2 Lyrical Luth y Turtlesim

**Universidad Nacional de Colombia · Sede Bogotá · Robótica 2026-II · Grupo 1A**

| Integrante | Iniciales | Teclas de dibujo |
|---|---|---|
| Leonardo Acevedo Monroy | LAM | `L` · `A` · `M` |
| José Manuel Rodriguez Sandoval | JMRS | `J` · `M` · `R` · `S` |

[Volver al README](README.MD)

**Resumen.** Se verificó la interacción de tres nodos mediante mensajes de velocidad, muestras de posición y servicios. El seguidor alcanzó la distancia de parada y el controlador completó dos figuras y dos iniciales en la prueba de integración.

## Objetivo y método

El objetivo es controlar una tortuga con el teclado y hacer que una segunda siga su posición. El laboratorio compara dos formas de generar movimiento. El cuadrado y el triángulo usan velocidades y tiempos predefinidos. Las letras, la evasión de bordes y el seguimiento usan la posición que publica el simulador para corregir el movimiento.

El paquete [my_turtle_controller](src/my_turtle_controller/) contiene tres módulos de Python. [move_turtle.py](src/my_turtle_controller/my_turtle_controller/move_turtle.py) interpreta el teclado y dirige a la líder, [letters.py](src/my_turtle_controller/my_turtle_controller/letters.py) define los trazos y [turtle_follower.py](src/my_turtle_controller/my_turtle_controller/turtle_follower.py) controla la seguidora. Los nodos propios usan `rclpy`. El control manual prescinde de `turtle_teleop_key`.

## Preparación y ejecución

Se utilizó Ubuntu 26.04.1 LTS con ROS 2 Lyrical Luth. Se requieren Python 3, `colcon`, Turtlesim, `rqt_graph` y una sesión gráfica para ver las ventanas. Desde la raíz del [repositorio del grupo](https://github.com/labsir-un/Robotica_2026-II_Grupo_1A_Acevedo_Rodriguez), ejecutar en Bash como usuario normal.

```bash
cd "Laboratorio No. 04 - Robótica de Desarrollo ROS2 Lyrical y Turtlesim/src"
./check_system.sh
./setup_lab4.sh
```

En cada terminal, entrar en [src](src/) con el mismo comando `cd`. Solo se necesita compilar una vez. El instalador compila con `colcon build --symlink-install` en `.ws/`, comprueba la ubicación del paquete, los dos ejecutables y los trazos de las seis letras. Cada lanzador carga [env_lab4.sh](src/env_lab4.sh) en su terminal sin cambiar `~/.bashrc`.

| Terminal | Comando desde `src/` | Resultado esperado |
|---|---|---|
| 1 | `./run_turtlesim.sh` | Aparece `turtle1` en el centro. |
| 2 | `./run_controller.sh` | Aparece el menú. Dar el foco a esta terminal para enviar teclas. |
| 3 | `./run_follower.sh` | Se crea `turtle2`. Para ver las letras sin el trazo de la seguidora, iniciar esta terminal después de dibujar. |
| 4 | `./run_inspect.sh` | Se listan nodos, tópicos, una muestra de posición y servicios. |
| 4 | `./run_inspect.sh graph` | Se abre el grafo de ROS 2 con los tres nodos activos. |

Para finalizar, pulsar `q` y luego `x` en la terminal 2. Cerrar el grafo, el seguidor y el simulador con `Ctrl+C` en sus respectivas terminales. El seguidor tiene su propio proceso y puede seguir acercándose mientras la líder está quieta.

## Control manual

El temporizador de `_control_loop()` consulta el teclado cada 20 ms mediante `select`. `_dispatch_key()` traduce cada flecha en un pulso de 0,25 s y `move_manual()` publica un mensaje `Twist` en `/turtle1/cmd_vel`. Una flecha cancela la trayectoria en curso. Al salir, `restore_terminal()` restaura el teclado.

| Tecla | Acción | `linear.x` (u/s) | `angular.z` (rad/s) | Método modular |
| :---: | :--- | :---: | :---: | :--- |
| `↑` | Avanzar hacia adelante | `+2.0` | `0.0` | `move_manual(2.0, 0.0)` |
| `↓` | Retroceder | `-2.0` | `0.0` | `move_manual(-2.0, 0.0)` |
| `←` | Girar a la izquierda (CCW) | `0.0` | `+2.0` | `move_manual(0.0, 2.0)` |
| `→` | Girar a la derecha (CW) | `0.0` | `-2.0` | `move_manual(0.0, -2.0)` |

## Figuras, servicios y detención

El controlador procesa una etapa por ciclo y sigue leyendo teclas durante el dibujo. `MANUAL` ejecuta pulsos, `TIMED_SEQ` recorre pasos temporizados, `WAYPOINTS` sigue puntos y `AUTO_BOUNCE` evita bordes. En `IDLE` espera la siguiente orden.

| Tecla | Acción | Mecanismo / Parámetros | Método modular |
| :---: | :--- | :--- | :--- |
| `s` | Dibujar un **cuadrado** | 4 repeticiones de avance ($v = 2.0$ u/s, $t = 1.0$ s) y giro de $90^\circ$ ($\omega = \pi/2$ rad/s, $t = 1.0$ s) | `draw_square()` |
| `t` | Dibujar un **triángulo equilátero** | 3 repeticiones de avance ($v = 2.0$ u/s, $t = 1.1$ s) y giro exterior de $120^\circ$ ($\omega = 2\pi/3$ rad/s, $t = 1.0$ s) | `draw_triangle()` |
| `r` | **Reiniciar** posición de `turtle1` | Levanta el lápiz, llama a `/turtle1/teleport_absolute` hacia $(5.544, 5.544, 0)$, limpia con `/clear` y restaura el lápiz (sin eliminar `turtle2`) | `reset_turtle()` |
| `p` | **Activar / desactivar lápiz** | Alterna `off = 0 / 1` llamando de forma asíncrona a `/turtle1/set_pen` | `toggle_pen()` |
| `a` | **Trayectoria automática** con evasión de bordes | Avanza suavemente ($v = 2.2$, $\omega = 0.25$) y, al acercarse a los márgenes seguros $[1.2, 9.8]$ monitoreados con `/turtle1/pose`, gira automáticamente hacia el centro $(5.54, 5.54)$ | `start_auto_trajectory()` / `_step_auto_bounce()` |
| `q` | **Detener** completamente | Vacía las colas activas, pasa a `IDLE` y publica `Twist(0, 0)` | `stop_turtle()` |

Los tiempos se obtienen con $t=d/v$ y $t=\Delta\theta/\omega$. El triángulo requiere un giro exterior de 120° porque su ángulo interior es de 60°. Cada avance y cada giro incluyen una pausa posterior de 0,1 s. Para comparar figuras, pulsar `r` antes de cada prueba y esperar el mensaje de finalización.

## Iniciales personalizadas

Las órdenes usan minúsculas y las iniciales usan **Mayús + letra**. Así, `r` reinicia y `R` dibuja Rodriguez, `a` activa la trayectoria y `A` dibuja Acevedo, `s` inicia el cuadrado y `S` dibuja Sandoval. Manuel y Monroy comparten una sola `M`.

| Tecla | Nombre o apellido | Función en `letters.py` | Recorrido |
|---|---|---|---|
| `L` | Leonardo | `_build_letter_L()` | Baja por la izquierda y recorre la base. |
| `A` | Acevedo | `_build_letter_A()` | Dos diagonales y una barra independiente. |
| `M` | Monroy y Manuel | `_build_letter_M()` | Dos verticales unidas por dos diagonales. |
| `J` | José | `_build_letter_J()` | Barra superior y gancho inferior. |
| `R` | Rodriguez | `_build_letter_R()` | Asta y arco superior, seguidos de una diagonal. |
| `S` | Sandoval | `_build_letter_S()` | Doble curva formada por segmentos. |

`LETTER_BUILDERS` asocia cada tecla con sus trazos. `get_letter_strokes()` convierte un punto normalizado $(u,v)$ en $(x_0+1.6u, y_0+2.4v)$ y ajusta el origen para mantener la letra dentro del lienzo. `draw_letter()` prepara los desplazamientos y levanta el lápiz entre trazos. `_step_waypoints()` lee la pose, gira si el error angular supera 0,12 rad y considera alcanzado el punto a menos de 0,08 unidades.

Para verificar cada letra, activar el lápiz, pulsar `r`, enviar una mayúscula y esperar a que termine. Cada tecla dibuja una letra alrededor de la posición actual. Para conservar varias en la misma ventana, mover la tortuga con el lápiz apagado entre letras y volver a activarlo antes de dibujar.

## Sistema líder-seguidor

`_spawn_follower_turtle()` solicita `turtle2` en $(2,2)$ mediante `/spawn`. El seguidor configura un lápiz amarillo y espera ambas poses. A 20 Hz, `_follow_loop()` calcula la distancia y el error angular respecto a la líder.

$$
d=\sqrt{(x_1-x_2)^2+(y_1-y_2)^2}, \qquad e=\operatorname{atan2}(y_1-y_2,x_1-x_2)-\theta_2
$$

El error se normaliza con `atan2(sin(e), cos(e))`. Si $d>0.6$, se aplican las siguientes velocidades.

$$
v=\min(2.5,1.5d\max(0,\cos e)), \qquad \omega=\operatorname{clip}(4.5e,-4,4)
$$

Cuando la líder está detrás, el factor angular anula el avance y permite girar primero. A 0,6 unidades o menos, ambas velocidades pasan a cero. Si `/spawn` no está disponible en cinco segundos, el nodo informa del error. En ese caso, iniciar primero el simulador y volver a lanzar el seguidor.

## Diagrama de flujo

El simulador publica las poses mientras los dos controladores trabajan en paralelo. Las flechas discontinuas indican el intercambio de datos con Turtlesim.

```mermaid
flowchart TD
    INI(["Iniciar Turtlesim"]) --> SIM["Simular movimiento y publicar las poses"]
    INI --> C["Iniciar turtle_controller"]
    INI --> F["Iniciar turtle_follower"]
    C --> K{"Leer teclado a 50 Hz"}
    K -->|Flechas| MAN["Generar pulso manual"]
    K -->|s, t, a| AUTO["Ejecutar figura o evitar bordes"]
    K -->|L, A, M, J, R, S| LET["Seguir puntos y controlar el lápiz"]
    K -->|p, r| SRV["Cambiar lápiz o reiniciar la líder"]
    K -->|q| STOP["Vaciar colas y ordenar velocidad cero"]
    K -->|Sin tecla| MODE["Continuar el modo activo"]
    MAN --> PUB["Publicar en /turtle1/cmd_vel"]
    AUTO --> PUB
    LET --> PUB
    STOP --> PUB
    MODE -->|Movimiento| PUB
    MODE -->|Reposo| K
    SRV --> K
    PUB --> K
    PUB -.-> SIM
    SIM -.-> P["Leer /turtle1/pose"]
    P -.-> AUTO
    P -.-> LET
    F --> SP["Crear turtle2 mediante /spawn"]
    SP --> BOTH["Leer ambas poses a 20 Hz"]
    SIM -.-> BOTH
    BOTH --> CALC["Calcular distancia y error angular"]
    CALC --> D{"¿Distancia mayor que 0,6?"}
    D -->|Sí| V["Calcular velocidades proporcionales"]
    D -->|No| ZERO["Ordenar velocidad cero"]
    V --> OUT["Publicar en /turtle2/cmd_vel"]
    ZERO --> OUT
    OUT --> BOTH
    OUT -.-> SIM
    K -->|x o Ctrl+C| EXIT1(["Finalizar controlador y restaurar terminal"])
    BOTH -->|Ctrl+C| EXIT2(["Finalizar seguidor"])
```

## Arquitectura e inspección de ROS 2

| Elemento | Nombre | Tipo / Rol |
| :--- | :--- | :--- |
| **Nodo** | `/turtlesim` | Simulador 2D que consume `cmd_vel`, publica `pose` y expone servicios |
| **Nodo** | `/turtle_controller` | Control manual por teclado, figuras, letras y servicios de `turtle1` |
| **Nodo** | `/turtle_follower` | Crea `turtle2` y ejecuta control líder-seguidor hacia `turtle1` |
| **Tópico** | `/turtle1/cmd_vel` | `geometry_msgs/msg/Twist` — `/turtle_controller` → `/turtlesim` |
| **Tópico** | `/turtle2/cmd_vel` | `geometry_msgs/msg/Twist` — `/turtle_follower` → `/turtlesim` |
| **Tópico** | `/turtle1/pose`, `/turtle2/pose` | `turtlesim_msgs/msg/Pose` — `/turtlesim` → controladores |
| **Servicio** | `/spawn` | `turtlesim_msgs/srv/Spawn` — creación de `turtle2` |
| **Servicio** | `/turtle1/set_pen`, `/turtle2/set_pen` | `turtlesim_msgs/srv/SetPen` — control de trazo y color del lápiz |
| **Servicio** | `/turtle1/teleport_absolute`, `/clear` | `turtlesim_msgs/srv/TeleportAbsolute`, `std_srvs/srv/Empty` — reinicio y limpieza |

Para ejecutar los comandos por separado, abrir una terminal en `src/` y cargar `source ./env_lab4.sh`. Mantener los tres nodos activos.

| Comando | Qué observar | Relación con el sistema |
|---|---|---|
| `ros2 node list` | Los tres nodos de la tabla. | Permite comprobar que los dos controladores están activos junto al simulador. |
| `ros2 topic list` | Los canales `pose` y `cmd_vel` de ambas tortugas. | Cada tortuga tiene un espacio de nombres propio. |
| `ros2 topic echo /turtle1/pose` | Posición, orientación y velocidades al pulsar una flecha. Detener con `Ctrl+C`. | Es la realimentación que utilizan el dibujo, la evasión y el seguimiento. El script toma una muestra con `--once`. |
| `ros2 topic info /turtle1/cmd_vel` | Tipo `geometry_msgs/msg/Twist`, un publicador y un suscriptor en la prueba. | El controlador envía la orden y el simulador la recibe. |
| `ros2 service list` | `/spawn`, `/clear`, `set_pen` y `teleport_absolute` con sus rutas. | Son operaciones puntuales, como crear una tortuga o cambiar el lápiz. |
| `rqt_graph` | Conexiones entre nodos y tópicos. | Seguir la ruta de `/turtle1/pose` al seguidor y de `/turtle2/cmd_vel` al simulador. |

## Resultados y evidencias

Las ocho capturas se obtuvieron en una ejecución de Turtlesim con pantalla virtual y dominio ROS 84. El [registro del controlador](Resultados/ejecucion_visual.txt) muestra los nombres del equipo, las siete letras dibujadas y las dos figuras. Las mediciones de la tabla siguiente proceden de la prueba inicial sin pantalla en el dominio 83.

| Evidencia de la prueba | Observación |
|---|---|
| [Inspección de ROS 2](Resultados/inspeccion_ros2.txt) | Se detectaron los tres nodos, los cuatro tópicos de control y pose, y los servicios de ambas tortugas. |
| [Posiciones y distancia](Resultados/seguimiento.txt) | La distancia bajó de 1,191 a 0,784 y luego a 0,594 unidades entre los instantes 0,5 y 1,5 s. Permaneció en 0,594 hasta los 2,5 s. |

### Análisis de las mediciones

| Tiempo (s) | Líder (x, y) | Seguidora (x, y) | Distancia |
|---|---|---|---|
| 0,5 | (5,785 · 5,923) | (6,462 · 6,903) | 1,191 |
| 1,0 | (5,593 · 5,591) | (5,965 · 6,281) | 0,784 |
| 1,5 | (5,593 · 5,591) | (5,869 · 6,117) | 0,594 |
| 2,5 | (5,593 · 5,591) | (5,869 · 6,117) | 0,594 |

Entre 0,5 y 1 s se mueven ambas tortugas. Desde 1 s la líder permanece en la misma posición durante el intervalo mostrado. La seguidora se aproxima hasta que el error de distancia queda dentro del umbral. Las muestras se tomaron cada medio segundo, por lo que el instante exacto de parada puede estar entre dos lecturas.

El cuadrado tiene una duración nominal de 8,8 s y el triángulo de 6,9 s al incluir las pausas. Los registros muestran aproximadamente 9,02 s y 7,04 s. La diferencia es compatible con el procesamiento de los cambios de etapa cada 20 ms. El registro temporal por sí solo no mide el error geométrico de cierre.

### Iniciales de los integrantes

![Turtlesim con LAM en la fila superior y JMRS en la inferior](Img/letras_personalizadas.png)

**Figura 1.** La fila superior corresponde a **Leonardo Acevedo Monroy** y la inferior a **José Manuel Rodriguez Sandoval**. La M se ejecutó dos veces, una por cada integrante.

Para obtener las dos filas se enviaron las teclas `L A M` y `J M R S` al controlador, esperando el fin de cada letra. Entre letras se apagó el lápiz con `p`, se colocó la tortuga en el siguiente centro mediante `/turtle1/teleport_absolute` y se reactivó el lápiz. La última reubicación dejó libre el dibujo. La reubicación sirvió para separar las iniciales. Las formas se generaron con `letters.py` y el control por puntos de `move_turtle.py`.

### Movimiento y trayectorias

| Control manual | Trayectoria automática |
|:---:|:---:|
| ![Recorrido con las flechas del teclado](Img/control_manual.png) | ![Cambios de dirección cerca de los bordes](Img/trayectoria_auto.png) |
| **Figura 2.** Las flechas de avance y retroceso producen desplazamientos. Los giros cambian la dirección del tramo siguiente. | **Figura 3.** Con `a`, la líder avanza en curva y gira al acercarse a los límites. Se detuvo con `q`. |

| Cuadrado | Triángulo equilátero |
|:---:|:---:|
| ![Cuatro lados trazados con la tecla s](Img/cuadrado.png) | ![Tres lados trazados con la tecla t](Img/triangulo.png) |
| **Figura 4.** La tecla `s` ejecuta cuatro avances y giros de 90°. | **Figura 5.** La tecla `t` ejecuta tres avances y giros exteriores de 120°. |

### Seguimiento de la líder

![Turtle2 sigue a turtle1 durante el dibujo de un cuadrado](Img/lider_seguidor.png)

**Figura 6.** La seguidora parte de (2, 2) y se acerca a la líder. Al comenzar el cuadrado, la líder sigue segmentos rectos y la seguidora recorta las esquinas porque apunta a la posición actual de la líder. El [registro de distancias](Resultados/seguimiento.txt) complementa la captura con mediciones de la parada.

### Inspección y grafo de ROS 2

![Terminal con los nodos, tópicos, tipo de mensaje, pose y servicios de Turtlesim](Img/inspeccion_cli.png)

**Figura 7.** Los tres nodos están activos. La terminal presenta una lectura de la pose y los servicios de simulación. Para facilitar la lectura se omitieron los servicios de parámetros y de descripción de tipos en la captura. La [inspección completa](Resultados/inspeccion_visual.txt) se ejecutó con el grafo abierto, por lo que también aparece el nodo auxiliar de rqt.

![Grafo de rqt_graph con Turtlesim y ambos controladores](Img/rqt_graph.png)

**Figura 8.** El simulador publica las poses que lee el seguidor. Cada controlador publica comandos de velocidad para su propia tortuga. Los servicios se comprueban en la figura 7.

## Conclusiones

### 1. ROS 2 como herramienta de integración

El laboratorio nos permitió comprender cómo los nodos de ROS 2 coordinan el movimiento mediante tópicos y servicios. En Turtlesim, el seguidor recibe las posiciones de ambas tortugas y envía comandos de velocidad. En un robot físico, esta arquitectura permite comunicar sensores, unidades de procesamiento y actuadores.

### 2. Retardos en la comunicación y el control

Los tiempos de ejecución, la frecuencia de actualización y los posibles retardos de comunicación pueden afectar la precisión de las trayectorias y del seguimiento. El controlador de la líder opera a 50 Hz y el de la seguidora a 20 Hz. En esta práctica no medimos la latencia de comunicación, por lo que no podemos atribuirle las desviaciones observadas. También pueden influir las tolerancias del controlador y el uso de tiempos fijos para dibujar las figuras.

### 3. Documentación y comunidad

La documentación de ROS 2 y los ejemplos que comparte su comunidad facilitan el aprendizaje y la resolución de problemas. En esta práctica, las guías de LabSIR nos ayudaron a interpretar el grafo de comunicación y a comprobar qué nodos publican y reciben los mensajes de cada tortuga.

## Video explicativo

Enlace pendiente.

## Referencias y procedencia

El laboratorio adapta el [proyecto base lab4_shared](https://github.com/ArielDcg/lab4_shared) a las iniciales del grupo 1A y sigue la guía del Laboratorio 04 de LabSIR.

1. LabSIR UN. *Intro Linux - Ubuntu 22.04*. Disponible en: https://github.com/labsir-un/ROB_Intro_Linux
2. LabSIR UN. *Intro ROS 2 Lyrical Luth*. Disponible en: https://github.com/labsir-un/Robotica_2026-II_Instalacion_ROS2_Lyrical_Ubuntu_26.04
3. LabSIR UN. *Intro Turtlesim con ROS 2 Lyrical Luth*. Disponible en: https://github.com/labsir-un/Robotica_2026-II_Turtlesim_ROS2_Lyrical
4. LabSIR UN. *Arquitectura de funcionamiento de ROS 2 Lyrical Luth*. Disponible en: https://github.com/labsir-un/Robotica_2026-II_Arquitectura_Funcionamiento_ROS2_Graph
