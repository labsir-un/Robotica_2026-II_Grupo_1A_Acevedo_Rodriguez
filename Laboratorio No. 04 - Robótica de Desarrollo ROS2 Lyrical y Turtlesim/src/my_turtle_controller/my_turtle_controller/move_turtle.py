"""Nodo principal de control para Turtlesim — Laboratorio No. 04 (ROS 2 Lyrical).

Implementa sin utilizar `turtle_teleop_key` y sin bloquear el ciclo de ROS 2:
  1. Control manual por teclado con las flechas (↑, ↓, ←, →).
  2. Acciones complementarias y trayectorias automáticas (minúsculas):
       - s : dibujar un cuadrado.
       - t : dibujar un triángulo equilátero.
       - r : reiniciar la posición de turtle1 al centro y limpiar el lienzo.
       - p : activar / desactivar el lápiz de dibujo (/turtle1/set_pen).
       - a : trayectoria automática evitando salir de los límites de la ventana.
       - q : detener completamente el movimiento de la tortuga.
  3. Dibujo automático de letras personalizadas del Grupo 1A (MAYÚSCULAS):
       - L, A, M    : Leonardo Acevedo Monroy
       - J, M, R, S : José Manuel Rodriguez Sandoval
  4. Finalización segura con Ctrl+C o tecla 'x', restaurando la terminal.
"""

from collections import deque
import math
import os
import select
import sys
import termios
import time
import tty
from typing import Deque, Optional, Tuple

from geometry_msgs.msg import Twist
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Empty
from turtlesim_msgs.msg import Pose
from turtlesim_msgs.srv import SetPen, TeleportAbsolute

from my_turtle_controller.letters import LETTER_BUILDERS, get_letter_strokes

# Límites seguros del lienzo de turtlesim (0.0 .. 11.08)
MIN_BOUND = 1.2
MAX_BOUND = 9.8
CENTER_X = 5.544445
CENTER_Y = 5.544445


def normalize_angle(angle: float) -> float:
    """Normaliza un ángulo en radianes al intervalo [-pi, pi]."""
    return math.atan2(math.sin(angle), math.cos(angle))


class TurtleController(Node):
    """Controlador modular y no bloqueante para turtle1 en Turtlesim."""

    def __init__(self) -> None:
        super().__init__('turtle_controller')

        # Publicador de velocidades y suscriptor a la pose de turtle1
        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose_sub = self.create_subscription(
            Pose, '/turtle1/pose', self._pose_callback, 10
        )

        # Clientes de servicios de turtlesim
        self.set_pen_client = self.create_client(SetPen, '/turtle1/set_pen')
        self.teleport_client = self.create_client(
            TeleportAbsolute, '/turtle1/teleport_absolute'
        )
        self.clear_client = self.create_client(Empty, '/clear')

        # Estado de pose y lápiz
        self.current_pose: Optional[Pose] = None
        self.pen_enabled: bool = True
        self.pen_color: Tuple[int, int, int] = (255, 255, 255)
        self.pen_width: int = 3

        # Estado de ejecución no bloqueante
        # Modos: 'IDLE', 'MANUAL', 'TIMED_SEQ', 'WAYPOINTS', 'AUTO_BOUNCE'
        self.mode: str = 'IDLE'
        self.manual_twist = Twist()
        self.manual_until: float = 0.0

        # Cola de pasos temporizados: (linear_x, angular_z, duration_sec)
        self.timed_queue: Deque[Tuple[float, float, float]] = deque()
        self.current_step: Optional[Tuple[float, float, float]] = None
        self.step_end_time: float = 0.0

        # Cola de waypoints para letras: ('pen', bool) | ('goto', x, y)
        self.waypoint_queue: Deque[Tuple] = deque()
        self.active_waypoint: Optional[Tuple[float, float]] = None

        # Estado de evasión de bordes (modo 'AUTO_BOUNCE')
        self.auto_turning: bool = False
        self.auto_target_angle: float = 0.0

        # Bandera de salida solicitada por teclado
        self.shutdown_requested: bool = False

        # Configuración de terminal en modo cbreak para lectura no bloqueante
        self._stdin_is_tty = sys.stdin.isatty()
        self._old_term_settings = None
        if self._stdin_is_tty:
            self._old_term_settings = termios.tcgetattr(sys.stdin)
            tty.setcbreak(sys.stdin.fileno())

        # Temporizador principal a 50 Hz (0.02 s) para control y lectura de teclado
        self.control_timer = self.create_timer(0.02, self._control_loop)

        self._print_menu()

    # ------------------------------------------------------------------
    # Utilidades de terminal y visualización
    # ------------------------------------------------------------------
    def _print_menu(self) -> None:
        """Muestra el mapa de teclas disponibles al iniciar el nodo."""
        menu = (
            '\n==============================================================\n'
            '  CONTROLADOR TURTLESIM — LAB 04 (Leonardo Acevedo Monroy y José Manuel Rodriguez Sandoval)\n'
            '==============================================================\n'
            '  Control manual (flechas):\n'
            '    ↑ / ↓ : Avanzar / Retroceder\n'
            '    ← / → : Girar izquierda / Girar derecha\n'
            '  Acciones y figuras (minúsculas):\n'
            '    s : Dibujar cuadrado\n'
            '    t : Dibujar triángulo equilátero\n'
            '    r : Reiniciar posición de turtle1 y limpiar lienzo\n'
            '    p : Activar / desactivar lápiz\n'
            '    a : Trayectoria automática con evasión de bordes\n'
            '    q : Detener movimiento inmediatamente\n'
            '  Letras personalizadas — iniciales del equipo (MAYÚSCULAS):\n'
            '    L, A, M    : Leonardo Acevedo Monroy\n'
            '    J, M, R, S : José Manuel Rodriguez Sandoval\n'
            '  Salida segura:\n'
            '    x o Ctrl+C : Finalizar nodo\n'
            '==============================================================\n'
        )
        self.get_logger().info(menu)

    def restore_terminal(self) -> None:
        """Restaura la configuración original de la terminal."""
        if self._stdin_is_tty and self._old_term_settings is not None:
            termios.tcsetattr(
                sys.stdin, termios.TCSADRAIN, self._old_term_settings
            )
            self._old_term_settings = None

    def _read_key_non_blocking(self) -> Optional[str]:
        """Lee una tecla (o secuencia de flecha) sin bloquear ni usar buffer."""
        if not self._stdin_is_tty:
            return None
        try:
            fd = sys.stdin.fileno()
            ready, _, _ = select.select([fd], [], [], 0.0)
            if not ready:
                return None
            raw = os.read(fd, 1)
            if not raw:
                return None
            ch = raw.decode('utf-8', errors='ignore')
            if ch == '\x1b':
                # Posible secuencia de flecha: ESC [ A/B/C/D
                ready2, _, _ = select.select([fd], [], [], 0.01)
                if ready2:
                    ch2 = os.read(fd, 1).decode('utf-8', errors='ignore')
                    if ch2 == '[':
                        ready3, _, _ = select.select([fd], [], [], 0.01)
                        if ready3:
                            ch3 = os.read(fd, 1).decode('utf-8', errors='ignore')
                            return f'ESC[{ch3}'
                return 'ESC'
            return ch
        except (OSError, ValueError) as exc:
            self.get_logger().warning(f'Error leyendo teclado: {exc}')
            return None

    # ------------------------------------------------------------------
    # Callbacks de ROS 2
    # ------------------------------------------------------------------
    def _pose_callback(self, msg: Pose) -> None:
        """Actualiza la pose más reciente de turtle1."""
        self.current_pose = msg

    def _publish_velocity(self, linear: float, angular: float) -> None:
        """Publica un comando Twist en /turtle1/cmd_vel."""
        msg = Twist()
        msg.linear.x = float(linear)
        msg.angular.z = float(angular)
        self.cmd_pub.publish(msg)

    def _call_set_pen(self, off: bool) -> None:
        """Llama de forma asíncrona al servicio /turtle1/set_pen."""
        if not self.set_pen_client.service_is_ready():
            self.get_logger().warning('Servicio /turtle1/set_pen no disponible.')
            return
        req = SetPen.Request()
        req.r, req.g, req.b = self.pen_color
        req.width = self.pen_width
        req.off = 1 if off else 0
        self.set_pen_client.call_async(req)

    # ------------------------------------------------------------------
    # Métodos modulares de control manual y acciones (Requisitos 1, 2 y 3)
    # ------------------------------------------------------------------
    def move_manual(self, linear: float, angular: float, duration: float = 0.25) -> None:
        """Ejecuta un pulso corto de control manual cancelando modos automáticos."""
        self._clear_queues()
        self.mode = 'MANUAL'
        self.manual_twist = Twist()
        self.manual_twist.linear.x = linear
        self.manual_twist.angular.z = angular
        self.manual_until = time.monotonic() + duration
        self.cmd_pub.publish(self.manual_twist)

    def stop_turtle(self) -> None:
        """Tecla q: detiene completamente el movimiento y limpia cualquier trayectoria."""
        self._clear_queues()
        self.mode = 'IDLE'
        self._publish_velocity(0.0, 0.0)
        self.get_logger().info('Tortuga detenida (q).')

    def toggle_pen(self) -> None:
        """Tecla p: alterna entre lápiz activado y desactivado."""
        self.pen_enabled = not self.pen_enabled
        self._call_set_pen(off=not self.pen_enabled)
        estado = 'ACTIVADO' if self.pen_enabled else 'DESACTIVADO'
        self.get_logger().info(f'Lápiz {estado} (p).')

    def reset_turtle(self) -> None:
        """Tecla r: reinicia turtle1 al centro y limpia los trazos sin eliminar turtle2."""
        self.stop_turtle()
        if not self.teleport_client.service_is_ready():
            self.get_logger().warning(
                'Servicio /turtle1/teleport_absolute no disponible.'
            )
            return

        # Levantar lápiz brevemente para no rayar al teletransportar
        self._call_set_pen(off=True)
        tp_req = TeleportAbsolute.Request()
        tp_req.x = CENTER_X
        tp_req.y = CENTER_Y
        tp_req.theta = 0.0
        future = self.teleport_client.call_async(tp_req)
        future.add_done_callback(self._after_reset_teleport)
        self.get_logger().info('Reiniciando posición de turtle1 al centro (r).')

    def _after_reset_teleport(self, _future) -> None:
        """Limpia el lienzo y restaura el estado del lápiz tras teletransportar."""
        if self.clear_client.service_is_ready():
            self.clear_client.call_async(Empty.Request())
        self._call_set_pen(off=not self.pen_enabled)

    def draw_square(self, side_length: float = 2.0) -> None:
        """Tecla s: dibuja un cuadrado mediante velocidades y tiempos definidos."""
        self._clear_queues()
        linear_speed = 2.0
        angular_speed = math.pi / 2.0  # 90 grados/s
        move_time = side_length / linear_speed
        turn_time = (math.pi / 2.0) / angular_speed  # 1.0 s

        for _ in range(4):
            self.timed_queue.append((linear_speed, 0.0, move_time))
            self.timed_queue.append((0.0, 0.0, 0.1))
            self.timed_queue.append((0.0, angular_speed, turn_time))
            self.timed_queue.append((0.0, 0.0, 0.1))

        self.mode = 'TIMED_SEQ'
        self.get_logger().info('Iniciando dibujo de cuadrado (s).')

    def draw_triangle(self, side_length: float = 2.2) -> None:
        """Tecla t: dibuja un triángulo equilátero (giros exteriores de 120°)."""
        self._clear_queues()
        linear_speed = 2.0
        angular_speed = (2.0 * math.pi) / 3.0  # 120 grados/s
        move_time = side_length / linear_speed
        turn_time = ((2.0 * math.pi) / 3.0) / angular_speed  # 1.0 s

        for _ in range(3):
            self.timed_queue.append((linear_speed, 0.0, move_time))
            self.timed_queue.append((0.0, 0.0, 0.1))
            self.timed_queue.append((0.0, angular_speed, turn_time))
            self.timed_queue.append((0.0, 0.0, 0.1))

        self.mode = 'TIMED_SEQ'
        self.get_logger().info('Iniciando dibujo de triángulo equilátero (t).')

    def start_auto_trajectory(self) -> None:
        """Tecla a: inicia trayectoria automática evitando los límites de la ventana."""
        self._clear_queues()
        self.auto_turning = False
        self.mode = 'AUTO_BOUNCE'
        self.get_logger().info(
            'Trayectoria automática con evasión de bordes activada (a). '
            'Presiona "q" para detener.'
        )

    def draw_letter(self, letter: str) -> None:
        """Dibuja una letra personalizada del Grupo 1A usando trazos en lazo cerrado."""
        if self.current_pose is None:
            self.get_logger().warning(
                'Esperando /turtle1/pose antes de dibujar la letra.'
            )
            return

        self._clear_queues()
        try:
            strokes = get_letter_strokes(
                letter,
                origin_x=self.current_pose.x - 0.8,
                origin_y=self.current_pose.y - 1.2,
            )
        except ValueError as exc:
            self.get_logger().error(str(exc))
            return

        for stroke in strokes:
            if not stroke:
                continue
            # Moverse sin dibujar al punto inicial del trazo
            self.waypoint_queue.append(('pen', True))
            self.waypoint_queue.append(('goto', stroke[0][0], stroke[0][1]))
            # Bajar lápiz (respetando si el usuario lo tiene habilitado)
            self.waypoint_queue.append(('pen', not self.pen_enabled))
            for (wx, wy) in stroke[1:]:
                self.waypoint_queue.append(('goto', wx, wy))

        # Restaurar estado del lápiz al finalizar
        self.waypoint_queue.append(('pen', not self.pen_enabled))
        self.mode = 'WAYPOINTS'
        self.get_logger().info(f'Dibujando letra personalizada "{letter}".')

    # ------------------------------------------------------------------
    # Ciclo principal de control (50 Hz, no bloqueante)
    # ------------------------------------------------------------------
    def _clear_queues(self) -> None:
        """Limpia colas de trayectorias activas."""
        self.timed_queue.clear()
        self.current_step = None
        self.waypoint_queue.clear()
        self.active_waypoint = None

    def _dispatch_key(self, key: str) -> None:
        """Asocia cada tecla leída con su método modular correspondiente."""
        if key == 'ESC[A':  # Flecha ↑
            self.move_manual(linear=2.0, angular=0.0)
        elif key == 'ESC[B':  # Flecha ↓
            self.move_manual(linear=-2.0, angular=0.0)
        elif key == 'ESC[D':  # Flecha ←
            self.move_manual(linear=0.0, angular=2.0)
        elif key == 'ESC[C':  # Flecha →
            self.move_manual(linear=0.0, angular=-2.0)
        elif key == 's':
            self.draw_square()
        elif key == 't':
            self.draw_triangle()
        elif key == 'r':
            self.reset_turtle()
        elif key == 'p':
            self.toggle_pen()
        elif key == 'a':
            self.start_auto_trajectory()
        elif key == 'q':
            self.stop_turtle()
        elif key in LETTER_BUILDERS:
            self.draw_letter(key)
        elif key == 'x':
            self.get_logger().info('Finalización segura solicitada (x).')
            self.stop_turtle()
            self.shutdown_requested = True

    def _step_timed_sequence(self, now: float) -> None:
        """Avanza un paso de la cola de comandos temporizados (cuadrado/triángulo)."""
        if self.current_step is None or now >= self.step_end_time:
            if not self.timed_queue:
                self.current_step = None
                self.mode = 'IDLE'
                self._publish_velocity(0.0, 0.0)
                self.get_logger().info('Figura completada.')
                return
            self.current_step = self.timed_queue.popleft()
            self.step_end_time = now + self.current_step[2]

        lin, ang, _ = self.current_step
        self._publish_velocity(lin, ang)

    def _step_waypoints(self) -> None:
        """Ejecuta el seguimiento proporcional de waypoints para las letras."""
        if self.current_pose is None:
            return

        while self.active_waypoint is None:
            if not self.waypoint_queue:
                self.mode = 'IDLE'
                self._publish_velocity(0.0, 0.0)
                self.get_logger().info('Letra completada.')
                return
            action = self.waypoint_queue.popleft()
            if action[0] == 'pen':
                self._call_set_pen(off=action[1])
            elif action[0] == 'goto':
                self.active_waypoint = (action[1], action[2])

        tx, ty = self.active_waypoint
        dx = tx - self.current_pose.x
        dy = ty - self.current_pose.y
        dist = math.hypot(dx, dy)

        if dist < 0.08:
            self.active_waypoint = None
            self._publish_velocity(0.0, 0.0)
            return

        target_theta = math.atan2(dy, dx)
        angle_err = normalize_angle(target_theta - self.current_pose.theta)

        # Girar en el sitio si el error angular es alto para lograr esquinas limpias
        if abs(angle_err) > 0.12:
            ang_vel = max(-4.0, min(4.0, 5.0 * angle_err))
            self._publish_velocity(0.0, ang_vel)
        else:
            lin_vel = max(0.4, min(2.5, 2.5 * dist))
            ang_vel = max(-3.0, min(3.0, 4.0 * angle_err))
            self._publish_velocity(lin_vel, ang_vel)

    def _step_auto_bounce(self) -> None:
        """Trayectoria automática que gira hacia el centro al acercarse a un borde."""
        if self.current_pose is None:
            self._publish_velocity(1.5, 0.0)
            return

        x = self.current_pose.x
        y = self.current_pose.y
        near_border = (
            x <= MIN_BOUND or x >= MAX_BOUND or y <= MIN_BOUND or y >= MAX_BOUND
        )

        if near_border and not self.auto_turning:
            # Apuntar hacia el centro con una ligera desviación para cubrir más área
            angle_to_center = math.atan2(CENTER_Y - y, CENTER_X - x)
            self.auto_target_angle = normalize_angle(angle_to_center + 0.35)
            self.auto_turning = True

        if self.auto_turning:
            err = normalize_angle(
                self.auto_target_angle - self.current_pose.theta
            )
            if abs(err) < 0.12:
                self.auto_turning = False
                self._publish_velocity(2.0, 0.0)
            else:
                ang_vel = max(-3.5, min(3.5, 4.0 * err))
                self._publish_velocity(0.0, ang_vel)
        else:
            self._publish_velocity(2.2, 0.25)

    def _control_loop(self) -> None:
        """Bucle principal no bloqueante ejecutado a 50 Hz."""
        key = self._read_key_non_blocking()
        if key is not None:
            self._dispatch_key(key)

        if self.shutdown_requested:
            return

        now = time.monotonic()
        if self.mode == 'MANUAL':
            if now >= self.manual_until:
                self.mode = 'IDLE'
                self._publish_velocity(0.0, 0.0)
            else:
                self.cmd_pub.publish(self.manual_twist)
        elif self.mode == 'TIMED_SEQ':
            self._step_timed_sequence(now)
        elif self.mode == 'WAYPOINTS':
            self._step_waypoints()
        elif self.mode == 'AUTO_BOUNCE':
            self._step_auto_bounce()


def main(args=None) -> None:
    """Punto de entrada del nodo move_turtle."""
    rclpy.init(args=args)
    node = TurtleController()
    try:
        while rclpy.ok() and not node.shutdown_requested:
            rclpy.spin_once(node, timeout_sec=0.05)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if rclpy.ok():
            node.stop_turtle()
        node.restore_terminal()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
