<div align="center">

# Laboratorio No. 05 — Robótica de Desarrollo
## Cinemática y control del Phantom X Pincher X100

**Robótica 2026-II · Universidad Nacional de Colombia**

**Ubuntu 26.04 LTS · ROS 2 Lyrical Luth · Python 3 · RViz2**

**Modalidad · Práctica sin robot físico**

</div>

---

## Integrantes

| Nombre | Correo institucional | GitHub |
|---|---|---|
| Leonardo Acevedo Monroy | leacevedo@unal.edu.co | [@LeonardoA29](https://github.com/LeonardoA29) |
| Jose Manuel Rodríguez Sandoval | josrodriguezsa@unal.edu.co | [@Chemarod1406](https://github.com/Chemarod1406) |

**Fecha de entrega** · [Completar según Moodle]

> Informe de resultados sin hardware. Los enlaces apuntan a las gráficas, datos, programas y grabaciones de RViz. Cada integrante puede revisar su borrador de conclusiones.

## Índice

- [Introducción](#introducción)
- [Alcance de la práctica sin hardware](#alcance-de-la-práctica-sin-hardware)
- [Solución propuesta](#solución-propuesta)
- [1. Preparación del robot](#1-preparación-del-robot)
- [2. Motores y articulaciones](#2-motores-y-articulaciones)
- [3. Medición del robot](#3-medición-del-robot)
- [4. Movimiento individual](#4-movimiento-individual)
- [5. Calibración de cero y error articular](#5-calibración-de-cero-y-error-articular)
- [6. Límites seguros](#6-límites-seguros)
- [7. Movimiento simultáneo](#7-movimiento-simultáneo)
- [8. Movimiento secuencial](#8-movimiento-secuencial)
- [9. Interpolación de trayectorias](#9-interpolación-de-trayectorias)
- [10. Trayectoria sinusoidal](#10-trayectoria-sinusoidal)
- [11. Cinemática directa](#11-cinemática-directa)
- [12. Cinemática inversa](#12-cinemática-inversa)
- [13. Enseñanza y repetición de poses](#13-enseñanza-y-repetición-de-poses)
- [14. Trazado de una figura](#14-trazado-de-una-figura)
- [15. Coreografía robótica](#15-coreografía-robótica)
- [Videos](#videos)
- [Conclusiones individuales](#conclusiones-individuales)
- [Referencias](#referencias)

---

## Introducción

El laboratorio se desarrolla con el modelo del **Phantom X Pincher X100** en ROS 2 Lyrical y RViz2, con el controlador en modo `use_hardware:=false`. Se documentan la geometría del modelo, los estados articulares publicados, las transformaciones del TCP y las trayectorias calculadas. Se probó el flujo de consignas, estados y TF contra el controlador virtual. El plano de planta, el análisis de trayectorias y los puntos del trazado se obtuvieron del modelo y sus archivos STL.

## Alcance de la práctica sin hardware

| Actividades | Evidencia que se puede obtener | Parte física pendiente |
|---|---|---|
| 1–2 · Preparación e identificación | Puesta en marcha en RViz, correspondencia entre articulaciones y marcos, signos del modelo e IDs declarados en el perfil. | Cableado, energización, escaneo del bus, sentido real y comparación de posturas. |
| 3 · Geometría | Medición de archivos STL, cotas entre ejes del modelo y diagrama geométrico. El enunciado admite STL como alternativa. | — |
| 4 y 7–10 · Movimiento y trayectorias | Secuencias, gráfica de posición, trayectoria virtual del TCP, tiempos observados por ROS 2 y error del flujo simulado. | Desempeño mecánico, seguimiento real y comportamiento bajo carga. |
| 5–6 · Cero y límites | Validación del cálculo de errores, ajuste de un cero virtual con desviación conocida si se implementa, rangos de prueba y rechazo por software. | Calibración del cero de los servos y determinación experimental de márgenes del brazo asignado. |
| 11–13 · FK, IK y poses | Comparación DH con TF, ramas IK y alcanzabilidad, captura de ocho estados virtuales en YAML y reproducción. | Validación sobre el brazo físico. |
| 14 · Trazado | Figura cartesiana resuelta por IK y visualizada en RViz. El enunciado admite el trazado virtual. | — |
| 15 · Coreografía | Rutina autónoma de al menos 45 s, sincronía con audio, cinco juntas y video de RViz. | Ejecución sobre el brazo físico. |

En el controlador base, el estado publicado en modo sin hardware se obtiene de la consigna convertida a ticks y de vuelta a radianes, con el redondeo y la saturación del perfil. El error frente a la consigna describe ese flujo de software. Para estudiar retraso o sesgo, distingue la corrida base de una prueba con un modelo sintético explícito y registra sus parámetros. La aceptación de los videos simulados para las actividades que piden robot físico queda sujeta al docente.

## Solución propuesta

**Arquitectura** · Los programas de prueba mandan un `sensor_msgs/msg/JointState` en radianes a `/pincher/command`. El controlador AX-12A virtual convierte ángulos a ticks y publica el estado en `/joint_states`. El nodo `robot_state_publisher` combina ese estado con el URDF y publica `/tf` y `/tf_static`. RViz visualiza esas transformaciones. Las tablas del informe usan grados y milímetros.

**Evidencia de la práctica** · [Registro ROS 2 y TF](resultados/pruebas_ros.json), [análisis de geometría y trayectorias](resultados/analisis_offline.json) y [grabaciones en RViz](#videos).

| Componente | Archivo o enlace relativo | Responsabilidad |
|---|---|---|
| Lanzamiento ROS 2 | `lab05_cli.launch.py` | Lanzamiento del controlador, modelo y RViz |
| Control articular y validación | `control_servo.py` y [pruebas_ros.py](src/pruebas_ros.py) | Consignas, estados y validación previa al envío |
| Cinemática y trayectorias | `kinematics.py` y [analisis_offline.py](src/analisis_offline.py) | FK, IK, interpolación y figuras del informe |
| Enseñanza y coreografía | `choreography.py`, [pruebas_ros.py](src/pruebas_ros.py) y [poses_simuladas.yaml](resultados/poses_simuladas.yaml) | Captura, persistencia y reproducción |

### Diagrama de flujo

Flujo de las pruebas virtuales. El programa confirma el modo sin hardware y valida los ángulos antes de publicar.

```mermaid
flowchart TD
    A([Inicio]) --> B["Verificar entorno y postura inicial"]
    B --> C["Generar consignas o trayectoria"]
    C --> D{"Trayectoria válida"}
    D -- Sí --> E["Ejecutar y registrar estados articulares"]
    D -- No --> F["Corregir objetivo o parámetros"]
    F --> C
    E --> G["Volver a la postura segura"]
    G --> H([Fin])
```

### Plano de planta

Vista superior acotada a partir de `kit.xacro`. La placa gira 90° en el modelo, por lo que ocupa 554 mm en X y 360 mm en Y, con centro en (155; 0) mm respecto al eje del brazo. La línea naranja proyecta el triángulo situado en el plano vertical $x=165$ mm. El círculo punteado indica la cota radial geométrica de 282,5 mm antes de considerar límites, orientación y colisiones.

![Plano de planta del modelo Bioloid con KIT](Img/plano_planta.png)

### Ejecución del código

En dos terminales con el entorno de ROS 2 Lyrical y los paquetes de la práctica cargados, inicia el controlador en modo virtual. Las corridas de medición usaron `start_rviz:=false`. Para visualizarlas en RViz, usa el siguiente lanzamiento.

```bash
# Terminal A
ros2 launch lab05_code lab05_cli.launch.py use_hardware:=false start_rviz:=true
```

```bash
# Terminal B
ros2 param get /pincher_controller use_hardware
ros2 topic echo /joint_states --once
```

Antes de publicar consignas, comprueba que `use_hardware` sea `false`. Los scripts adjuntos se ejecutan desde la carpeta de trabajo que contiene las mallas y los YAML de entrada. Usa una carpeta de salida de prueba para conservar las evidencias del informe.

```bash
INFORME="/ruta/al/Laboratorio05"
SALIDA="$(mktemp -d)"
python3 "$INFORME/src/pruebas_ros.py" "$SALIDA/resultados"
python3 "$INFORME/src/analisis_offline.py" "$SALIDA"
```

---

## 1. Preparación del robot

| Dato | Registro |
| --- | --- |
| Sistema y distribución | Ubuntu 26.04.1 LTS, ROS 2 Lyrical Luth |
| Variante y perfil virtual | Bioloid con KIT, AX-12A |
| Postura al inicio y al cierre de las pruebas | `0; 0; 0; 0; 0` ° (HOME) |
| Parámetro `use_hardware` | `false`, interrogado por el script antes de enviar consignas |
| Estado y transformaciones | `/joint_states`, con cinco articulaciones. TCP HOME en (0; 0; 336,50) mm desde `arm_base_link`. |

[Registro ROS 2 de las pruebas](resultados/pruebas_ros.json). La comprobación de postura se hizo por TF. Los movimientos en RViz se documentan en la sección de videos.

## 2. Motores y articulaciones

| Articulación | Nombre ROS | ID del perfil | Referencia | Signo del perfil | Función |
| --- | --- | --- | --- | --- | --- |
| Base | `waist` | 1 | 0° / 512 ticks | + | Giro de base |
| Hombro | `shoulder` | 2 | 0° / 512 ticks | − | Elevación del brazo |
| Codo | `elbow` | 3 | 0° / 512 ticks | − | Flexión del codo |
| Muñeca | `wrist` | 4 | 0° / 512 ticks | − | Inclinación de herramienta |
| Pinza | `gripper` | 5 | 0° / 512 ticks | + | Accionamiento de la pinza |

El signo indica cómo un aumento del ángulo ROS se convierte en ticks según `packages/pincher_control/config/ax12a.yaml`. El signo y los IDs corresponden al perfil virtual.

## 3. Medición del robot

Se calcularon las envolventes XYZ de los STL con `read_stl_bbox_mm()`. Las distancias entre ejes y al TCP se tomaron del modelo cinemático Bioloid. Una envolvente de malla describe el tamaño exterior de una pieza.

| Cota | Valor (mm) | Fuente |
|---|---|---|
| Altura de la base del brazo respecto al origen del KIT | 70,00 | URDF, `baseFija_link → arm_base_link` |
| Altura del eje del hombro respecto a la base del brazo | 54,00 | Parámetro $L_1$ |
| Distancia hombro–codo | 99,50 | Parámetro $L_2$ |
| Distancia codo–muñeca | 99,50 | Parámetro $L_3$ |
| Distancia muñeca–TCP | 83,50 | Parámetro $L_4$ |
| Cuerpo de la pinza, envolvente XYZ | 44,00 × 66,45 × 46,70 | `px100_5_gripper.stl` |
| Dedo de la pinza, envolvente XYZ | 55,30 × 16,05 × 29,00 | `px100_8_gripper_finger.stl` |

La anotación previa del equipo para **altura de la base fue 100 mm**. Falta identificar sus planos de referencia o la variante del modelo para compararla con los 70 mm del URDF. Los cálculos siguientes usan el URDF.

[Datos de las mallas](resultados/analisis_offline.json) y diagrama de los marcos.

![Diagrama geométrico del modelo](Img/diagrama_geometrico.png)

## 4. Movimiento individual

Se enviaron −5°, +5° y +10° a cada articulación por separado y se regresó a 0°. Las otras cuatro juntas permanecieron a cero. La tabla registra el estado publicado por el controlador virtual.

| Articulación | Estado con −5° | Estado con +5° | Estado con +10° | Retorno |
| --- | --- | --- | --- | --- |
| Base | -4,985 | 4,985 | 9,971 | 0,000 |
| Hombro | -4,985 | 4,985 | 9,971 | 0,000 |
| Codo | -4,985 | 4,985 | 9,971 | 0,000 |
| Muñeca | -4,985 | 4,985 | 9,971 | 0,000 |
| Pinza | -4,985 | 4,985 | 9,971 | 0,000 |

[Script y validación](src/pruebas_ros.py) · [Registro de estados](resultados/pruebas_ros.json).

## 5. Calibración de cero y error articular

Se ejecutó `ros2 run lab05_code calibration --motor-model ax12a` con estados de retorno del controlador virtual. Cada celda registra `(consigna; estado; error)` en grados. El error es consigna menos estado.

| Articulación | Muestra 1 | Muestra 2 | Muestra 3 | Muestra 4 | Muestra 5 |
| --- | --- | --- | --- | --- | --- |
| Base | `-60,000; -60,117; 0,117` | `-30,000; -29,912; -0,088` | `0,000; 0,000; 0,000` | `30,000; 29,912; 0,088` | `60,000; 60,117; -0,117` |
| Hombro | `-30,000; -29,912; -0,088` | `-15,000; -14,956; -0,044` | `0,000; 0,000; 0,000` | `30,000; 29,912; 0,088` | `60,000; 60,117; -0,117` |
| Codo | `-60,000; -60,117; 0,117` | `-30,000; -29,912; -0,088` | `0,000; 0,000; 0,000` | `30,000; 29,912; 0,088` | `60,000; 60,117; -0,117` |
| Muñeca | `-60,000; -60,117; 0,117` | `-30,000; -29,912; -0,088` | `0,000; 0,000; 0,000` | `30,000; 29,912; 0,088` | `60,000; 60,117; -0,117` |
| Pinza | `-30,000; -29,912; -0,088` | `-15,000; -14,956; -0,044` | `0,000; 0,000; 0,000` | `15,000; 14,956; 0,044` | `30,000; 29,912; 0,088` |

| Articulación | Error máx. absoluto (°) | Error medio (°) | HOME recomendado (ticks) |
| --- | --- | --- | --- |
| Base | 0,117 | 0,000 | 512 |
| Hombro | 0,117 | -0,032 | 512 |
| Codo | 0,117 | 0,000 | 512 |
| Muñeca | 0,117 | 0,000 | 512 |
| Pinza | 0,088 | 0,000 | 512 |

El perfil convierte un tick en aproximadamente 0,293°. Los errores de esta corrida quedaron dentro de medio tick y la herramienta mantuvo el cero en 512 para las cinco juntas. La corrida se hizo con el perfil AX-12A cargado en el controlador virtual y sin sesgo inyectado.

[Datos completos](resultados/calibracion_resultados.yaml) · [Base](Img/calibracion_waist.png) · [Hombro](Img/calibracion_shoulder.png) · [Codo](Img/calibracion_elbow.png) · [Muñeca](Img/calibracion_wrist.png) · [Pinza](Img/calibracion_gripper.png)

![Resumen de error articular en ROS 2 sin hardware](Img/calibracion_resumen.png)

## 6. Límites seguros

Rangos predeterminados y márgenes nominales de `kinematics.py`, todos en grados. El margen es la separación entre el rango lógico y los límites nominales declarados como URDF por el repositorio.

| Articulación | Rango URDF nominal | Rango virtual de prueba | Margen inf. y sup. |
| --- | --- | --- | --- |
| Base | `-150; 150` | `-145; 145` | `5; 5` |
| Hombro | `-120; 120` | `-96; 96` | `24; 24` |
| Codo | `-139; 139` | `-135; 135` | `4; 4` |
| Muñeca | `-98; 103` | `-94; 99` | `4; 4` |
| Pinza | `-90; 90` | `-60; 60` | `30; 30` |

El [publicador de prueba](src/pruebas_ros.py) rechazó `waist = 999°` antes de publicar y el estado permaneció en HOME. El filtro actúa en este programa. El controlador base acepta otras fuentes de consignas y aplica la saturación del perfil. [Registro del rechazo](resultados/pruebas_ros.json).

## 7. Movimiento simultáneo

Para cada configuración se publicó un solo mensaje con cinco ángulos. Se esperó la lectura correspondiente y se volvió a HOME al finalizar.

| Configuración | Consigna (°) | Estado virtual (°) |
| --- | --- | --- |
| C1 | `0; 0; 0; 0; 0` | `0,000; 0,000; 0,000; 0,000; 0,000` |
| C2 | `25; 25; 20; -20; 0` | `24,927; 24,927; 19,941; -19,941; 0,000` |
| C3 | `-35; 35; -30; 30; 0` | `-34,897; 34,897; -29,912; 29,912; 0,000` |
| C4 | `85; -20; 55; 25; 0` | `85,044; -19,941; 55,132; 24,927; 0,000` |
| C5 | `80; -35; 55; -45; 0` | `80,059; -34,897; 55,132; -44,868; 0,000` |

Las cinco consignas se conservaron. Las pequeñas diferencias en el estado provienen del redondeo a ticks. [Registro de estados y TF](resultados/pruebas_ros.json).

## 8. Movimiento secuencial

Se comparó **HOME → C2** por cálculo, con interpolación quíntica a 40 Hz. La secuencia asigna 2 s a cada etapa, incluso a la pinza, cuya consigna se mantiene en cero. Los tiempos son parámetros de la prueba y excluyen el retorno.

| Paso | Articulación | Objetivo (°) | Fin programado (s) |
|---|---|---|---|
| 1 | Base | +25 | 2 |
| 2 | Hombro | +25 | 4 |
| 3 | Codo | +20 | 6 |
| 4 | Muñeca | −20 | 8 |
| 5 | Pinza | 0 | 10 |

| Magnitud calculada | Simultáneo | Secuencial |
| --- | --- | --- |
| Tiempo (s) | 6,00 | 10,00 |
| Longitud del TCP (mm) | 161,75 | 216,29 |
| Velocidad pico del TCP (mm/s) | 50,34 | 115,51 |

En este ensayo, la trayectoria simultánea fue más corta. El método secuencial produjo picos de velocidad mayores porque cada eje activo recorrió su desplazamiento en 2 s. Estos resultados dependen de los tiempos elegidos.

![Trayectoria del TCP para las dos estrategias](Img/comparacion_tcp.png)

## 9. Interpolación de trayectorias

Se compararon tres perfiles para mover HOME a C4 en 6 s, con 241 muestras a 40 Hz, incluidos ambos extremos. Los máximos analíticos corresponden a la base, que tiene el mayor desplazamiento (85°).

| Método | Velocidad máx. interior (°/s) | Aceleración máx. interior (°/s²) | Comportamiento en los extremos |
|---|---:|---:|---|
| Lineal | 14,17 | 0,00 | La velocidad salta al pasar de reposo a movimiento y al detenerse. |
| Cúbico | 21,25 | 14,17 | Velocidad nula en los extremos. |
| Quíntico | 26,56 | 13,63 | Velocidad y aceleración nulas en los extremos. |

La gráfica usa diferencias finitas y puede dar valores ligeramente distintos de los máximos analíticos. Para la misma duración, el perfil quíntico suaviza los extremos y aumenta el pico de velocidad.

![Posición, velocidad y aceleración para los tres perfiles](Img/interpolacion.png)

## 10. Trayectoria sinusoidal

Se excitó la base con centro de 0°, consignas a 40 Hz y dos períodos por ensayo. El controlador publica `/joint_states` a 30 Hz nominales. Las amplitudes de 30° y 60° quedaron dentro de ±145°.

| Amplitud (°) | Frecuencia (Hz) | Duración nominal (s) | Máximo absoluto (°) | RMSE (°) | ECM aprox. (°²) |
| --- | --- | --- | --- | --- | --- |
| 30 | 0,25 | 8 | 1,208 | 0,457 | 0,209 |
| 30 | 0,50 | 4 | 2,381 | 0,846 | 0,716 |
| 60 | 0,25 | 8 | 2,416 | 0,892 | 0,796 |
| 60 | 0,50 | 4 | 4,708 | 1,759 | 3,094 |

El ECM se calculó al cuadrado desde el RMSE redondeado del programa. En esta corrida, el RMSE subió con la frecuencia y la amplitud. El error incluye la cuantización y el desfase entre consignas y estados publicados.

![Consigna y respuesta del controlador virtual](Img/sinusoidal_resultados.png)

[Resultados numéricos](resultados/sinusoidal_resultados.json).

## 11. Cinemática directa

Se usó DH estándar con $T_0^4=A_1A_2A_3A_4$, donde $A_i=R_z(\theta_i)\,T_z(d_i)\,T_x(a_i)\,R_x(\alpha_i)$. Las coordenadas XYZ salen de la última columna de $T_0^4$ y la orientación RPY se extrae con convención ZYX. La comparación traslacional usa `arm_base_link → end_effector`.

| Junta | $\theta_i$ | $d_i$ (mm) | $a_i$ (mm) | $\alpha_i$ |
|---|---|---:|---:|---:|
| Base | $q_1$ | 54,00 | 0 | −90° |
| Hombro | $q_2-90°$ | 0 | 99,50 | 0° |
| Codo | $q_3$ | 0 | 99,50 | 0° |
| Muñeca | $q_4$ | 0 | 83,50 | 0° |

| Pose | Consigna (°) | XYZ DH con consigna (mm) | RPY DH (°) | XYZ TF (mm) | Error con consigna (mm) | Error usando el estado (mm) |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | `0; 0; 0; 0` | `0,00; 0,00; 336,50` | `-90,0; -90,0; 0,0` | `0,00; 0,00; 336,50` | 0,000 | 0,0000 |
| C2 | `25; 25; 20; -20` | `133,86; 62,42; 290,21` | `-90,0; -65,0; 25,0` | `133,60; 62,09; 290,47` | 0,494 | 0,0000 |
| C3 | `-35; 35; -30; 30` | `93,09; -65,18; 303,03` | `-90,0; -55,0; -35,0` | `92,96; -64,84; 303,22` | 0,405 | 0,0000 |
| C4 | `85; -20; 55; 25` | `8,31; 94,99; 270,76` | `-90,0; -30,0; 85,0` | `8,28; 95,45; 270,45` | 0,549 | 0,0000 |
| C5 | `80; -35; 55; -45` | `-10,13; -57,44; 304,68` | `90,0; -65,0; -100,0` | `-9,89; -56,45; 304,87` | 1,032 | 0,0000 |

Al alimentar DH con el estado cuantizado en vez de la consigna, la diferencia respecto a TF disminuye. [Consignas, estados y TF](resultados/pruebas_ros.json).

## 12. Cinemática inversa

La entrada es $(x,y,z,\theta)$ respecto a `arm_base_link`, con $\theta=0°$ horizontal y $\theta=90°$ hacia arriba. Se calcula $r=\sqrt{x^2+y^2}$ y $\phi=90°-\theta$. Se descuenta el eslabón del TCP para obtener $r_w=r-L_4\sin\phi$ y $z_w=z-L_1-L_4\cos\phi$. El coseno del ángulo de codo vale $(r_w^2+z_w^2-L_2^2-L_3^2)/(2L_2L_3)$. Los signos del arcocoseno definen las dos ramas. Para cada rama se calcula el hombro con $\operatorname{atan2}(r_w,z_w)-\operatorname{atan2}(L_3\sin q_3,L_2+L_3\cos q_3)$, y la muñeca con $q_4=\phi-q_2-q_3$. La base sigue $\operatorname{atan2}(y,x)$.

Se descartaron las ramas fuera de los rangos de prueba y se eligió la solución válida más cercana al estado actual en grados. El código verificó la solución por FK y, tras publicar la pose, leyó el TCP en TF.

| Objetivo | XYZ (mm) y θ (°) | Codo arriba (°) | Codo abajo (°) | Selección / causa | Error FK (mm) | Error TF (mm) |
| --- | --- | --- | --- | --- | --- | --- |
| Frontal medio | `180; 0; 120; 0` | `0,000; 1,610; 108,041; -19,651` ✓ | `0,000; 109,651; -108,041; 88,390` descartada | codo arriba | 0,0005 | 0,833 |
| Lateral izq | `130; 90; 130; -15` | `34,695; -12,797; 102,461; 15,336` ✓ | `34,695; 89,664; -102,461; 117,797` descartada | codo arriba | 0,0008 | 0,820 |
| Lateral der | `130; -90; 140; 10` | `-34,695; -11,701; 116,808; -25,107` ✓ | `-34,695; 105,107; -116,808; 91,701` descartada | codo arriba | 0,0004 | 0,589 |
| Acercamiento bajo | `150; 30; 70; -45` | `11,310; -1,456; 105,666; 30,790` ✓ | `11,310; 104,210; -105,666; 136,456` descartada | codo arriba | 0,0005 | 0,460 |
| Vertical alto | `70; 0; 260; 45` | `0,000; -37,960; 84,448; -1,488` ✓ | `0,000; 46,488; -84,448; 82,960` ✓ | codo arriba | 0,0005 | 0,550 |
| Fuera de alcance | `400; 0; 200; 0` | — | — | Punto fuera del espacio de trabajo de la muneca: distancia=348.6 mm > alcance brazo 199.0 mm | — | — |

[Resultados por objetivo y motivos de descarte](resultados/pruebas_ros.json).

## 13. Enseñanza y repetición de poses

Se enviaron las posturas del ejemplo y se capturaron **ocho estados virtuales** de `/joint_states`. El [YAML guardado](resultados/poses_simuladas.yaml) conserva los nombres y el orden, con 3 s entre poses.

| Orden | Nombre | Estado capturado (°) | Transición guardada (s) |
| --- | --- | --- | --- |
| 1 | Home_Inicial | `0,000; 0,000; 0,000; 0,000; 0,000` | — |
| 2 | Giro_Izquierda | `44,868; 19,941; -34,897; 24,927; 0,000` | 3 |
| 3 | Alcance_Frontal | `0,000; 38,123; 31,965; 19,941; 34,897` | 3 |
| 4 | Pinza_Abierta | `-34,897; 24,927; 39,883; -14,956; 49,853` | 3 |
| 5 | Inspeccion_Alta | `19,941; -24,927; 55,132; -29,912; -24,927` | 3 |
| 6 | Giro_Derecha | `-65,103; 17,889; -29,912; 24,927; 14,956` | 3 |
| 7 | Recogida_Lateral | `75,073; 31,965; 34,897; -19,941; -44,868` | 3 |
| 8 | Retorno_Seguro | `0,000; 0,000; 0,000; 0,000; 0,000` | 3 |

Para probar el ajuste se redujo la transición a 1 s, se reprodujeron las ocho poses y se confirmó el retorno a HOME. Duración registrada con la espera final de 0,1 s: **7,101 s**. En otra corrida la reproducción se interrumpió por programa al llegar a 1,5 s. El estado al detenerse fue `23,754; 28,446; -3,519; 22,581; 16,422` ° y luego se ordenó HOME.

[Registro de reproducción y parada](resultados/pruebas_ros.json).

## 14. Trazado de una figura

Se generó un triángulo equilátero de lado **60 mm** en el plano YZ, con X fijo en **165 mm** y el centro a **140 mm** de altura desde `arm_base_link`. Se validaron los **76 puntos** por IK, usando como referencia la solución anterior. El error máximo calculado por FK sobre los objetivos fue **0,0031 mm**.

[CSV de coordenadas y soluciones IK](resultados/puntos_trazado.csv). La figura superpone las coordenadas deseadas y la reconstrucción FK. Se ejecutó también `tracing --execute` con el controlador virtual. El programa publica la marca y envía una consigna de retorno a HOME. [Salida de ejecución](resultados/trazado_ros.txt).

![Comparación entre el triángulo deseado y FK de las soluciones IK](Img/trazado.png)

## 15. Coreografía robótica

Se adaptaron los 22 cuadros clave de la opción 2, **Pedro**, al fragmento de **42,444 a 93,324 s** del MP3 proporcionado. El tempo nominal estimado para la sección de referencia fue de **151 BPM**. Se usaron los transitorios de baja frecuencia para alinear las llegadas de las poses con los pulsos cercanos. Por ejemplo, el cuadro del segundo bloque llega al acento de **55,154 s** del MP3, a **12,710 s** del inicio de la rutina. Entre poses se usa interpolación quíntica.

La secuencia dura **50,88 s** de movimiento. Se comprobó el rango para las **1.506 muestras** del interpolador y el comienzo y cierre en HOME. El video se grabó en RViz con el controlador en modo sin hardware y la música se añadió alineada con la marca temporal del lanzamiento de la trayectoria. El fragmento musical empieza en **7,311 s** del MP4, después de la introducción y la preparación en HOME.

[Video de la coreografía](Videos/15_coreografia_pedro.mp4) · [YAML sincronizado](resultados/coreografia_sincronizada.yaml) · [Cuadros y pulsos del MP3](resultados/marcas_musicales.csv) · [Validación de la rutina](resultados/validacion_coreografia.json) · [Tiempos de edición verificados](resultados/edicion_videos.json)

| Tiempo en la rutina (s) | Tiempo en el MP3 (s) | Cuadro clave | Pose objetivo (°) |
|---:|---:|---|---|
| 0,000 | 42,444 | Inicio seguro (HOME) | `0; 0; 0; 0; 0` |
| 2,020 | 44,464 | Intro vocal — Saludo | `0; -18; 35; -18; 35` |
| 4,400 | 46,844 | Intro — Mirada izquierda | `40; 12; 20; -25; -30` |
| 7,180 | 49,624 | Intro — Mirada derecha | `-40; 12; 20; -25; 35` |
| 9,570 | 52,014 | Build-up — Tension arriba | `0; -35; 65; -30; 50` |
| 12,710 | 55,154 | Acento grave del segundo bloque | `55; 22; -30; 25; -45` |
| 13,540 | 55,984 | Drop: Pedro! | `-55; 22; -30; 25; 45` |
| 15,530 | 57,974 | Drop: Pedro, Pe-! | `0; -25; 50; -25; -45` |
| 17,510 | 59,954 | Giro Mapache 1 (Izq) | `85; -20; 55; 25; 40` |
| 19,900 | 62,344 | Giro Mapache 2 (Der) | `-85; -20; 55; 25; -40` |
| 22,690 | 65,134 | Ola de brazo — Subida | `0; -32; 60; -30; 45` |
| 25,000 | 67,444 | Ola de brazo — Bajada | `0; 32; -42; 28; -45` |
| 27,450 | 69,894 | Estribillo — Paso 1 | `45; 25; 20; -20; 35` |
| 29,420 | 71,864 | Estribillo — Paso 2 | `-45; 25; 20; -20; -35` |
| 31,420 | 73,864 | Estribillo — Snap centro | `0; -22; 45; -20; 50` |
| 34,220 | 76,664 | Drop 2: Pedro (Izq) | `70; 15; -35; 35; -45` |
| 36,610 | 79,054 | Drop 2: Pedro (Der) | `-70; 15; -35; 35; 45` |
| 38,990 | 81,434 | Drop 2: Pe-! (Elevacion) | `0; -30; 55; -25; -40` |
| 41,350 | 83,794 | Secuencia rapida — Izquierda | `100; 10; 30; -35; 40` |
| 44,450 | 86,894 | Secuencia rapida — Derecha | `-100; 10; 30; -35; -40` |
| 47,690 | 90,134 | Cierre — Reverencia | `0; 30; 25; -35; 30` |
| 50,880 | 93,324 | Final seguro (HOME) | `0; 0; 0; 0; 0` |

## Videos

Los seis MP4 se grabaron en RViz sin hardware e incluyen al comienzo la [introducción oficial de LabSIR](https://drive.google.com/file/d/1wSxw7m7n5hXOtkc8C0H0lLAxTx3BqQSe/view?usp=sharing). Las duraciones incluyen la introducción. El audio del MP3 proporcionado se usa en el video de la coreografía.

| Actividad | Evidencia | Duración total (s) | Enlace |
|---|---|---:|---|
| 4 | Movimiento individual de las cinco articulaciones | 24,50 | [Ver MP4](Videos/04_movimiento_individual.mp4) |
| 7 | Cinco configuraciones simultáneas | 20,50 | [Ver MP4](Videos/07_movimiento_simultaneo.mp4) |
| 8 | Movimiento secuencial hasta C2 | 20,50 | [Ver MP4](Videos/08_movimiento_secuencial.mp4) |
| 13 | Ocho poses, reproducción y parada | 29,50 | [Ver MP4](Videos/13_ensenanza_repeticion.mp4) |
| 14 | Trazado del triángulo en RViz | 19,50 | [Ver MP4](Videos/14_trazado_triangulo.mp4) |
| 15 | Coreografía sincronizada con Pedro | 59,54 | [Ver MP4](Videos/15_coreografia_pedro.mp4) |

## Conclusiones individuales

### Leonardo Acevedo Monroy

**Borrador para revisar.** La comparación entre DH y TF mostró una diferencia máxima de 1,032 mm al usar las consignas. Al usar los estados publicados por el controlador, los resultados coincidieron al redondear a cuatro decimales. La prueba permitió separar la cuantización del perfil AX-12A de la consistencia geométrica entre el modelo DH y el URDF.

### Jose Manuel Rodríguez Sandoval

**Borrador para revisar.** El triángulo se resolvió en sus 76 puntos con un error máximo de reconstrucción FK de 0,0031 mm. En la prueba sinusoidal, el RMSE del estado virtual aumentó de 0,457° a 1,759° entre los ensayos de menor y mayor amplitud y frecuencia. Medir la respuesta del brazo y la precisión de un trazo físico requeriría instrumentación sobre el robot.

## Referencias

- LabSIR, *Laboratorio No. 05 · Phantom X Pincher X100, ROS 2 Lyrical Luth y RViz*. Enunciado del curso de Robótica 2026-II.
- [Modelo y control del Phantom X Pincher en ROS 2 Lyrical](https://github.com/labsir-un/Robotica_2026-II_PhantomX_Pincher_X100_ROS2_Lyrical).
- [Modelos tridimensionales del KIT](https://github.com/labsir-un/3DModels_KIT_Phantom_Pincher_X100).

## Antes de entregar

- [x] El informe incluye código fuente, descripción de la solución, diagrama de flujo y plano de planta.
- [x] Se incluyen los desarrollos de cinemática directa e inversa, las cotas del modelo y las gráficas virtuales de calibración, interpolación y sinusoide.
- [x] Las tablas y figuras indican el origen de sus datos y las actividades físicas pendientes están identificadas.
- [x] Los seis videos enlazados incluyen la introducción oficial de LabSIR.
- [ ] Los dos integrantes revisaron sus conclusiones individuales.
- [ ] Las carpetas `build/`, `install/`, `log/` y el espacio compilado `.ws/` quedan fuera del commit.
- [ ] Los dos integrantes entregan la misma URL en Moodle.
