"""Genera figuras y métricas geométricas del informe del Phantom X.

Ejecutar desde la carpeta que contiene packages/ y choreography/, con
los paquetes de la práctica disponibles en el entorno Python de ROS 2.
Uso: python3 ruta/analisis_offline.py directorio_de_salida
"""

import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

from lab05_code.choreography import load_choreography_yaml, sample_choreography, validate_choreography
from lab05_code.interpolation import CONFIG_A, CONFIG_B, plot_comparison
from lab05_code.kinematics import (
    ACT7_CONFIGS, JOINT_NAMES, L2, L3, L4, check_joint_limits, fk_dh, interpolate_segment,
)
from lab05_code.measure_stl import generate_dh_diagram, read_stl_bbox_mm
from lab05_code.tracing import solve_tracing_trajectory


def tcp_path(angles):
    return np.array([[pose[axis] for axis in ('x_mm', 'y_mm', 'z_mm')]
                     for pose in map(fk_dh, angles)])


def compare_motion(images):
    # Mismo objetivo y mismo período de muestreo para ambos métodos.
    start = np.zeros(5)
    target = np.asarray(ACT7_CONFIGS[1]['deg'])
    simultaneous = interpolate_segment(start, target, 6 * 40 + 1, 'quintic')
    parts = [start[None, :]]
    current = start.copy()
    for i, angle in enumerate(target):
        next_pose = current.copy()
        next_pose[i] = angle
        parts.append(interpolate_segment(current, next_pose, 2 * 40 + 1, 'quintic')[1:])
        current = next_pose
    sequential = np.vstack(parts)
    fig = plt.figure(figsize=(7, 6))
    ax = fig.add_subplot(projection='3d')
    metrics = {}
    for label, trajectory in [('Simultáneo', simultaneous), ('Secuencial', sequential)]:
        tcp = tcp_path(trajectory)
        speeds = np.linalg.norm(np.diff(tcp, axis=0), axis=1) * 40
        metrics[label] = {
            'duracion_s': (len(trajectory) - 1) / 40,
            'longitud_tcp_mm': float(np.linalg.norm(np.diff(tcp, axis=0), axis=1).sum()),
            'vel_max_tcp_mm_s': float(speeds.max()),
        }
        ax.plot(*tcp.T, label=label)
    ax.set(xlabel='X (mm)', ylabel='Y (mm)', zlabel='Z (mm)', title='TCP desde HOME hasta C2')
    ax.legend()
    fig.savefig(images / 'comparacion_tcp.png', dpi=160, bbox_inches='tight', pad_inches=0.42)
    plt.close(fig)
    return metrics


def plot_plant(images, desired):
    # Cotas en planta del box de colisión de baseFija_link en kit.xacro.
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.add_patch(Rectangle((-122, -180), 554, 360, facecolor='#eff4ff',
                           edgecolor='#465d8f', label='Placa del KIT · 554 × 360 mm'))
    ax.scatter(0, 0, color='#253350', label='Eje de base del brazo')
    ax.annotate('X', (80, 0), (0, 0), arrowprops={'arrowstyle': '->'})
    ax.annotate('Y', (0, 80), (0, 0), arrowprops={'arrowstyle': '->'})
    ax.add_patch(plt.Circle((0, 0), (L2 + L3 + L4) * 1000, fill=False, linestyle='--',
                            color='#68778d', label='Cota radial geométrica'))
    trace_x, trace_y = np.asarray(desired)[:, :2].T * 1000
    ax.plot(trace_x, trace_y, color='#bb4c1e', linewidth=3, label='Proyección XY del trazado vertical')
    ax.set(xlabel='X (mm)', ylabel='Y (mm)', title='Vista en planta del modelo Bioloid con KIT',
           xlim=(-310, 455), ylim=(-305, 310), aspect='equal')
    ax.grid(alpha=0.25)
    ax.legend(loc='upper right', fontsize=8)
    fig.savefig(images / 'plano_planta.png', dpi=170, bbox_inches='tight')
    plt.close(fig)


def main():
    output = Path(sys.argv[1]).resolve()
    images = output / 'Img'
    results = output / 'resultados'
    images.mkdir(parents=True, exist_ok=True)
    results.mkdir(parents=True, exist_ok=True)
    generate_dh_diagram(images / 'diagrama_geometrico.png')
    dimensions = {}
    meshes = Path('packages/pincher_description/meshes')
    for relative in ('STL/baseElementosFijos.stl', 'STL/caseBaseRobot.stl',
                     'px100_3_upper_arm.stl', 'px100_4_forearm.stl',
                     'px100_5_gripper.stl', 'px100_8_gripper_finger.stl'):
        minimum, maximum, count = read_stl_bbox_mm(meshes / relative)
        dimensions[relative] = {'envolvente_mm': (np.asarray(maximum) - minimum).tolist(), 'triangulos': count}

    time = np.linspace(0.0, 6.0, 241)
    curves = [interpolate_segment(CONFIG_A, CONFIG_B, len(time), method)
              for method in ('linear', 'cubic', 'quintic')]
    plot_comparison(time, *curves, 0.025, images / 'interpolacion.png')

    desired, joints, calculated = solve_tracing_trajectory('triangle', size=0.06)
    assert len(desired) == len(joints) == len(calculated)
    plot_plant(images, desired)
    trace_error = np.linalg.norm(np.asarray(desired) - calculated, axis=1) * 1000
    with (results / 'puntos_trazado.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['x_m', 'y_m', 'z_m', *JOINT_NAMES, 'error_mm'])
        writer.writerows([*point, *angles, error] for point, angles, error in zip(desired, joints, trace_error))

    example_path = Path('choreography/ejemplo_pedro.yaml')
    example = load_choreography_yaml(example_path)
    times, rows, _ = sample_choreography(example)
    assert not any(check_joint_limits(row) for row in rows)
    report = {
        'geometria_stl': dimensions, 'comparacion_c2': compare_motion(images),
        'trazado': {'muestras': len(desired), 'error_max_mm': float(trace_error.max())},
        'coreografia': {**validate_choreography(example), 'muestras': len(times),
                        'rate_hz': example['rate_hz']},
    }
    (results / 'analisis_offline.json').write_text(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
