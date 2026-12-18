#!/usr/bin/env bash
set -euo pipefail

if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    echo "[ERROR] No ejecutes setup_lab4.sh como root (sudo). Usa tu usuario normal."
    exit 1
fi

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "============================================================"
echo " Instalacion aislada - Laboratorio 04 (workspace local .ws/)"
echo " Nunca modifica ~/.bashrc ni usa sudo"
echo "============================================================"

"$REPO_DIR/check_system.sh" --strict

set +u
# shellcheck disable=SC1091
source /opt/ros/lyrical/setup.bash
set -u

if compgen -G "/opt/ros/lyrical/lib*/librmw_cyclonedds_cpp.so" >/dev/null || \
   compgen -G "/opt/ros/lyrical/lib/*/librmw_cyclonedds_cpp.so" >/dev/null; then
    export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
fi

mkdir -p "$REPO_DIR/.ws"

echo ""
echo "--- Compilando paquete en workspace aislado (.ws/) ---"
colcon --log-base "$REPO_DIR/.ws/log" build \
    --symlink-install \
    --base-paths "$REPO_DIR/my_turtle_controller" \
    --build-base "$REPO_DIR/.ws/build" \
    --install-base "$REPO_DIR/.ws/install" \
    --packages-select my_turtle_controller

# Cargar entorno aislado y ejecutar autoverificacion de 3 puntos
# shellcheck disable=SC1091
source "$REPO_DIR/env_lab4.sh"

echo ""
echo "--- Autoverificacion de aislamiento (3 pruebas) ---"
PKG_PREFIX="$(ros2 pkg prefix my_turtle_controller)"
case "$PKG_PREFIX" in
    "$REPO_DIR/.ws/install"*)
        echo "  [1/3 OK] my_turtle_controller -> $PKG_PREFIX"
        ;;
    *)
        echo "  [ERROR] my_turtle_controller apunta fuera de .ws/install: $PKG_PREFIX"
        exit 1
        ;;
esac

EXEC_OUT="$(ros2 pkg executables my_turtle_controller)"
if echo "$EXEC_OUT" | grep -q "my_turtle_controller move_turtle" && \
   echo "$EXEC_OUT" | grep -q "my_turtle_controller turtle_follower"; then
    echo "  [2/3 OK] Ejecutables registrados: move_turtle y turtle_follower."
else
    echo "  [ERROR] Faltan ejecutables esperados en my_turtle_controller:"
    echo "$EXEC_OUT"
    exit 1
fi

LAB4_REPO_DIR="$REPO_DIR" python3 - <<'PY'
import os
import my_turtle_controller
import my_turtle_controller.letters as letters
import my_turtle_controller.move_turtle as move_turtle
import my_turtle_controller.turtle_follower as turtle_follower

repo_dir = os.path.realpath(os.environ["LAB4_REPO_DIR"])
pkg_file = os.path.realpath(my_turtle_controller.__file__)
if not pkg_file.startswith(repo_dir + os.sep):
    raise AssertionError(f"Modulo importado fuera de Laboratorio 04: {pkg_file}")

expected = {"L", "A", "M", "J", "R", "S"}
actual = set(letters.LETTER_BUILDERS.keys())
if not expected.issubset(actual):
    raise AssertionError(f"Faltan letras esperadas: {expected - actual}")

for ch in sorted(expected):
    strokes = letters.get_letter_strokes(ch, 5.5, 5.5)
    if not strokes:
        raise AssertionError(f"Letra {ch} sin trazos")
    for stroke in strokes:
        for (x, y) in stroke:
            if not (0.5 <= x <= 10.5 and 0.5 <= y <= 10.5):
                raise AssertionError(f"Punto fuera de rango seguro en {ch}: {(x, y)}")

if not (callable(move_turtle.main) and callable(turtle_follower.main)):
    raise AssertionError("Funciones main() no invocables")

print("  [3/3 OK] Smoke test Python de modulos y letras L,A,M,J,R,S correcto.")
PY

echo ""
echo "============================================================"
echo " Instalacion completada y verificada!"
echo " Siguientes pasos (cada script carga el entorno solo):"
echo "   Terminal 1 (Simulador Turtlesim): ./run_turtlesim.sh"
echo "   Terminal 2 (Controlador teclado): ./run_controller.sh"
echo "   Terminal 3 (Seguidor turtle2):    ./run_follower.sh"
echo "   Terminal 4 (Inspeccion / grafo):  ./run_inspect.sh [graph]"
echo "============================================================"
