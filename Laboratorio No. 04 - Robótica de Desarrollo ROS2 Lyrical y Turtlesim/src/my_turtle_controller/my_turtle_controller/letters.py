"""Definición modular de trazos para las letras personalizadas del Grupo 1A.

Cada letra se representa como una lista de trazos (polilíneas) en coordenadas
normalizadas (u, v) dentro de [0.0, 1.0] x [0.0, 1.0], donde:
  - u avanza hacia la derecha (eje +X en turtlesim)
  - v avanza hacia arriba (eje +Y en turtlesim)

Entre trazos distintos el controlador levanta el lápiz (/turtle1/set_pen off=1),
se desplaza al inicio del siguiente trazo y vuelve a bajar el lápiz (off=0).

Iniciales del Grupo 1A (Robótica 2026-II):
  - Leonardo Acevedo Monroy -> L, A, M
  - José Manuel Rodriguez Sandoval -> J, M, R, S
"""

from typing import Dict, List, Tuple

Point2D = Tuple[float, float]
Stroke = List[Point2D]

# Tamaño por defecto de cada letra en unidades del lienzo de turtlesim (11.08 x 11.08)
DEFAULT_LETTER_WIDTH = 1.6
DEFAULT_LETTER_HEIGHT = 2.4


def _build_letter_A() -> List[Stroke]:
    """Trazo de la letra A (Acevedo): dos piernas diagonales y barra central."""
    return [
        [(0.0, 0.0), (0.5, 1.0), (1.0, 0.0)],
        [(0.22, 0.42), (0.78, 0.42)],
    ]


def _build_letter_L() -> List[Stroke]:
    """L de Leonardo. Baja por la izquierda y traza la base hacia la derecha."""
    return [[(0.0, 1.0), (0.0, 0.0), (1.0, 0.0)]]


def _build_letter_R() -> List[Stroke]:
    """R de Rodriguez. Traza el asta, cierra el arco y baja en diagonal."""
    return [
        [
            (0.0, 0.0), (0.0, 1.0), (0.75, 1.0), (1.0, 0.85),
            (1.0, 0.65), (0.75, 0.5), (0.0, 0.5),
        ],
        [(0.5, 0.5), (1.0, 0.0)],
    ]


def _build_letter_S() -> List[Stroke]:
    """Trazo de la letra S (Sandoval): doble curva estilizada."""
    return [
        [
            (0.95, 0.88),
            (0.75, 1.0),
            (0.22, 1.0),
            (0.0, 0.82),
            (0.0, 0.62),
            (0.22, 0.50),
            (0.78, 0.50),
            (1.0, 0.36),
            (1.0, 0.16),
            (0.78, 0.0),
            (0.22, 0.0),
            (0.0, 0.12),
        ]
    ]


def _build_letter_J() -> List[Stroke]:
    """Trazo de la letra J (José): barra superior y gancho inferior."""
    return [
        [(0.15, 1.0), (1.0, 1.0)],
        [(0.65, 1.0), (0.65, 0.22), (0.45, 0.0), (0.15, 0.0), (0.0, 0.22)],
    ]


def _build_letter_M() -> List[Stroke]:
    """Trazo de la letra M (Monroy / Manuel): polilínea continua de cuatro segmentos."""
    return [
        [(0.0, 0.0), (0.0, 1.0), (0.5, 0.45), (1.0, 1.0), (1.0, 0.0)],
    ]


LETTER_BUILDERS: Dict[str, List[Stroke]] = {
    'L': _build_letter_L(),
    'A': _build_letter_A(),
    'M': _build_letter_M(),
    'J': _build_letter_J(),
    'R': _build_letter_R(),
    'S': _build_letter_S(),
}


def get_letter_strokes(
    letter: str,
    origin_x: float,
    origin_y: float,
    width: float = DEFAULT_LETTER_WIDTH,
    height: float = DEFAULT_LETTER_HEIGHT,
) -> List[Stroke]:
    """Convierte los trazos normalizados de una letra a coordenadas del lienzo.

    Ajusta el origen (esquina inferior izquierda) para asegurar que la letra
    permanezca dentro de los límites seguros de la ventana de turtlesim.
    """
    if letter not in LETTER_BUILDERS:
        raise ValueError(f'Letra no soportada: {letter}')

    # Mantener margen seguro respecto a los bordes de turtlesim (0.0 a 11.08)
    safe_x = max(1.0, min(origin_x, 10.0 - width))
    safe_y = max(1.0, min(origin_y, 10.0 - height))

    world_strokes: List[Stroke] = []
    for stroke in LETTER_BUILDERS[letter]:
        world_strokes.append(
            [(safe_x + u * width, safe_y + v * height) for (u, v) in stroke]
        )
    return world_strokes
