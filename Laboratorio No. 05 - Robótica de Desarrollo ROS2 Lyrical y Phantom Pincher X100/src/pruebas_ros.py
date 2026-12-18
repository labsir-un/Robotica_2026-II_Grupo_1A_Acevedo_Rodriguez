"""Pruebas de integración del Phantom X en un dominio ROS 2 local y sin hardware.

Ejecutar tras source ./env_lab5.sh y con un controlador use_hardware:=false.
El único argumento es el directorio de salida.
"""

import json
import math
import sys
from pathlib import Path
from time import monotonic

import numpy as np
import rclpy
from lab05_code.ik import TEST_POSES_MM
from lab05_code.kinematics import (
    ACT7_CONFIGS, JOINT_NAMES, check_joint_limits, ik_solve,
)
from lab05_code.choreography import load_choreography_yaml, sample_choreography
from rcl_interfaces.srv import GetParameters
from rclpy.node import Node
from rclpy.time import Time
from sensor_msgs.msg import JointState
from std_msgs.msg import Header
from tf2_ros import Buffer, TransformException, TransformListener
import yaml


class VirtualTrial(Node):
    def __init__(self):
        super().__init__('lab05_prueba_virtual')
        self.state = None
        self.tf = Buffer()
        self.listener = TransformListener(self.tf, self)
        self.pub = self.create_publisher(JointState, '/pincher/command', 10)
        self.sub = self.create_subscription(JointState, '/joint_states', self.receive, 10)

    def receive(self, message):
        values = dict(zip(message.name, message.position))
        if all(name in values for name in JOINT_NAMES):
            self.state = np.degrees([values[name] for name in JOINT_NAMES])

    def wait_for(self, predicate, timeout=10):
        end = monotonic() + timeout
        while monotonic() < end:
            if predicate():
                return
            rclpy.spin_once(self, timeout_sec=0.03)
        raise RuntimeError('Tiempo de espera agotado')

    def verify_no_hardware(self):
        self.wait_for(lambda: self.state is not None and self.pub.get_subscription_count() == 1)
        client = self.create_client(GetParameters, '/pincher_controller/get_parameters')
        if not client.wait_for_service(timeout_sec=4):
            raise RuntimeError('No se encontró el servicio de parámetros')
        future = client.call_async(GetParameters.Request(names=['use_hardware']))
        self.wait_for(future.done)
        value, = future.result().values
        if value.type != 1 or value.bool_value:
            raise RuntimeError('La prueba requiere un controlador sin hardware')

    def publish(self, angles):
        self.pub.publish(JointState(
            header=Header(stamp=self.get_clock().now().to_msg()),
            name=JOINT_NAMES, position=np.radians(angles).tolist()
        ))

    def move(self, angles):
        if not np.isfinite(angles).all() or check_joint_limits(angles):
            raise ValueError(f'Consigna fuera de rango: {angles}')
        self.state = None
        self.publish(angles)
        self.wait_for(lambda: self.state is not None and np.max(np.abs(self.state - angles)) < 0.17)
        return self.state.round(6).tolist()

    def settle(self, duration):
        end = monotonic() + duration
        while monotonic() < end:
            rclpy.spin_once(self, timeout_sec=min(0.02, max(0, end - monotonic())))

    def pose_tf(self):
        self.settle(0.12)
        try:
            tf = self.tf.lookup_transform('arm_base_link', 'end_effector', Time())
        except TransformException as error:
            raise RuntimeError('No se obtuvo TF del TCP') from error
        return [1000 * coord for coord in (tf.transform.translation.x, tf.transform.translation.y,
                                           tf.transform.translation.z)]

    def play(self, times, rows, stop_at=None):
        start = monotonic()
        for time, row in zip(times, rows):
            if stop_at is not None and time >= stop_at:
                break
            self.settle(max(0, start + time - monotonic()))
            self.publish(row)
        self.settle(0.1)
        return {'tiempo_s': round(monotonic() - start, 3), 'estado_final_deg': self.state.round(6).tolist()}


def main():
    output = Path(sys.argv[1]).resolve()
    output.mkdir(parents=True, exist_ok=True)
    rclpy.init(args=[])
    node = VirtualTrial()
    try:
        node.verify_no_hardware()
        zero = [0.0] * 5
        results = {'home': node.move(zero), 'individual': {}, 'act7': [], 'ik': [], 'poses': []}
        for index, name in enumerate(JOINT_NAMES):
            axis_states = []
            for position in (-5., 5., 10., 0.):
                target = zero.copy()
                target[index] = position
                axis_states.append(node.move(target))
            results['individual'][name] = axis_states
        try:
            node.move([999, 0, 0, 0, 0])
        except ValueError as error:
            node.settle(0.15)
            results['rechazo'] = {'mensaje': str(error), 'estado': node.state.tolist()}
        else:
            raise AssertionError('El validador admitió la consigna de 999 grados')

        for config in ACT7_CONFIGS:
            state = node.move(config['deg'])
            results['act7'].append({'id': config['id'], 'consigna': config['deg'],
                                    'estado': state, 'tf': node.pose_tf()})
        node.move(zero)
        for name, x, y, z, theta in TEST_POSES_MM:
            result = ik_solve(x / 1000, y / 1000, z / 1000, theta, node.state[:4])
            result['objetivo'] = [x, y, z, theta]
            result['nombre'] = name
            if result['selected']:
                result['estado'] = node.move(result['selected']['q_deg'] + [0.0])
                result['tf'] = node.pose_tf()
            results['ik'].append(result)
        node.move(zero)

        with Path('poses/teach_repeat_poses.yaml').open() as stream:
            example = yaml.safe_load(stream)
        keyframes = []
        for index, pose in enumerate(example):
            state = node.move([pose['positions'][joint] for joint in JOINT_NAMES])
            keyframes.append({'t': 3 * index, 'section': pose['name'], 'interp': 'quintic',
                              'joints': dict(zip(JOINT_NAMES, state))})
        data = {'title': 'Ocho poses capturadas de /joint_states', 'rate_hz': 30, 'keyframes': keyframes}
        (output / 'poses_simuladas.yaml').write_text(yaml.safe_dump(data, sort_keys=False))
        results['poses'] = keyframes
        # Prueba de cambio de tiempo y cancelación usando una transición más corta.
        for index, keyframe in enumerate(keyframes):
            keyframe['t'] = index * 1.0
        times, rows, _ = sample_choreography(data)
        results['repeticion'] = node.play(times, rows)
        results['repeticion_cancelada'] = node.play(times, rows, stop_at=1.5)
        results['home_final'] = node.move(zero)
        (output / 'pruebas_ros.json').write_text(json.dumps(results, indent=2, ensure_ascii=False))
        print('Pruebas ROS sin hardware terminadas')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
