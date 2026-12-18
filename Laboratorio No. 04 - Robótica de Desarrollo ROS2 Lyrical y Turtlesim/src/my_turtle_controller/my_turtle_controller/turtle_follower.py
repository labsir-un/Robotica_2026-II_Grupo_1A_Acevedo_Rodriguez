"""Nodo líder-seguidor para Turtlesim — Laboratorio No. 04 (ROS 2 Lyrical).

Crea una segunda tortuga (`turtle2`) mediante el servicio `/spawn`, lee de forma
continua las poses de `turtle1` (líder) y `turtle2` (seguidor), calcula la
distancia euclidiana y el error angular relativo, y publica comandos de
velocidad proporcionales en `/turtle2/cmd_vel` para seguir a `turtle1`.
"""

import math
from typing import Optional

from geometry_msgs.msg import Twist
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from turtlesim_msgs.msg import Pose
from turtlesim_msgs.srv import SetPen, Spawn


def normalize_angle(angle: float) -> float:
    """Normaliza un ángulo en radianes al rango [-pi, pi]."""
    return math.atan2(math.sin(angle), math.cos(angle))


class TurtleFollower(Node):
    """Nodo controlador proporcional que hace que turtle2 siga a turtle1."""

    def __init__(self) -> None:
        super().__init__('turtle_follower')

        # Parámetros de control proporcional
        self.kp_linear: float = 1.5
        self.kp_angular: float = 4.5
        self.max_linear: float = 2.5
        self.max_angular: float = 4.0
        self.stop_distance: float = 0.6

        # Poses más recientes de ambas tortugas
        self.leader_pose: Optional[Pose] = None
        self.follower_pose: Optional[Pose] = None
        self.follower_ready: bool = False

        # Cliente para crear turtle2 vía servicio /spawn
        self.spawn_client = self.create_client(Spawn, '/spawn')
        self.pen_client = self.create_client(SetPen, '/turtle2/set_pen')

        # Publicador de velocidad para turtle2
        self.cmd_pub = self.create_publisher(Twist, '/turtle2/cmd_vel', 10)

        # Suscriptores a las poses de ambas tortugas
        self.leader_sub = self.create_subscription(
            Pose, '/turtle1/pose', self._leader_pose_cb, 10
        )
        self.follower_sub = self.create_subscription(
            Pose, '/turtle2/pose', self._follower_pose_cb, 10
        )

        # Solicitar creación de turtle2 al iniciar
        self._spawn_follower_turtle()

        # Temporizador de control a 20 Hz (0.05 s)
        self.control_timer = self.create_timer(0.05, self._follow_loop)

    def _spawn_follower_turtle(self) -> None:
        """Invoca el servicio /spawn de turtlesim para crear a turtle2."""
        self.get_logger().info('Esperando servicio /spawn de turtlesim...')
        if not self.spawn_client.wait_for_service(timeout_sec=5.0):
            self.get_logger().error(
                'Servicio /spawn no disponible. Verifica que turtlesim_node '
                'esté ejecutándose.'
            )
            return

        req = Spawn.Request()
        req.x = 2.0
        req.y = 2.0
        req.theta = 0.0
        req.name = 'turtle2'

        future = self.spawn_client.call_async(req)
        future.add_done_callback(self._on_spawn_done)

    def _on_spawn_done(self, future) -> None:
        """Maneja la respuesta de /spawn y configura un color distintivo para turtle2."""
        try:
            res = future.result()
            self.get_logger().info(
                f'Tortuga seguidora creada correctamente: {res.name}'
            )
        except Exception as exc:  # noqa: BLE001
            # Si turtle2 ya existía en la simulación, continuamos usando su tópico
            self.get_logger().warning(
                f'No se pudo crear nueva turtle2 (puede que ya exista): {exc}'
            )

        self.follower_ready = True
        self._configure_follower_pen()

    def _configure_follower_pen(self) -> None:
        """Configura un trazo amarillo para diferenciar a turtle2 de turtle1."""
        if not self.pen_client.wait_for_service(timeout_sec=1.0):
            return
        req = SetPen.Request()
        req.r = 255
        req.g = 220
        req.b = 0
        req.width = 2
        req.off = 0
        self.pen_client.call_async(req)

    def _leader_pose_cb(self, msg: Pose) -> None:
        """Almacena la pose actual de turtle1."""
        self.leader_pose = msg

    def _follower_pose_cb(self, msg: Pose) -> None:
        """Almacena la pose actual de turtle2."""
        self.follower_pose = msg
        self.follower_ready = True

    def _follow_loop(self) -> None:
        """Calcula distancia y ángulo relativo y publica velocidad en /turtle2/cmd_vel."""
        if not self.follower_ready:
            return
        if self.leader_pose is None or self.follower_pose is None:
            return

        dx = self.leader_pose.x - self.follower_pose.x
        dy = self.leader_pose.y - self.follower_pose.y
        distance = math.hypot(dx, dy)

        cmd = Twist()
        if distance > self.stop_distance:
            desired_theta = math.atan2(dy, dx)
            angle_error = normalize_angle(
                desired_theta - self.follower_pose.theta
            )

            # Reducir velocidad lineal cuando el error angular es grande
            alignment_factor = max(0.0, math.cos(angle_error))
            linear_vel = min(
                self.max_linear, self.kp_linear * distance * alignment_factor
            )
            angular_vel = max(
                -self.max_angular,
                min(self.max_angular, self.kp_angular * angle_error),
            )

            cmd.linear.x = float(linear_vel)
            cmd.angular.z = float(angular_vel)
        else:
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0

        self.cmd_pub.publish(cmd)

    def stop_follower(self) -> None:
        """Detiene a turtle2 al cerrar el nodo."""
        self.cmd_pub.publish(Twist())


def main(args=None) -> None:
    """Punto de entrada del nodo turtle_follower."""
    rclpy.init(args=args)
    node = TurtleFollower()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if rclpy.ok():
            node.stop_follower()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
