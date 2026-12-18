#!/usr/bin/env bash
set -euo pipefail

if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    echo "[ERROR] No ejecutes run_inspect.sh como root (sudo)."
    exit 1
fi

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ ! -f "$REPO_DIR/.ws/install/setup.bash" ]]; then
    echo "[ERROR] Falta compilar el entorno aislado. Ejecuta primero: ./setup_lab4.sh"
    exit 1
fi

# shellcheck disable=SC1091
source "$REPO_DIR/env_lab4.sh"

if [[ "${1:-}" == "graph" || "${1:-}" == "--graph" ]]; then
    if [[ -z "${DISPLAY:-}" && -z "${WAYLAND_DISPLAY:-}" ]]; then
        echo "[ERROR] No se detecto pantalla grafica (DISPLAY/WAYLAND_DISPLAY vacios)."
        echo "        rqt_graph requiere interfaz grafica (WSLg en Windows, X11 o Wayland)."
        exit 1
    fi
    echo "[INFO] Abriendo rqt_graph..."
    exec ros2 run rqt_graph rqt_graph
fi

echo "============================================================"
echo " Inspeccion CLI de ROS 2 - Laboratorio 04"
echo "============================================================"

echo "--- ros2 node list ---"
ros2 node list --no-daemon || true

echo ""
echo "--- ros2 topic list ---"
ros2 topic list --no-daemon || true

echo ""
echo "--- ros2 topic info /turtle1/cmd_vel ---"
ros2 topic info /turtle1/cmd_vel --no-daemon || true

echo ""
echo "--- ros2 topic echo /turtle1/pose --once ---"
if ! timeout 4 ros2 topic echo /turtle1/pose --once --no-daemon; then
    echo "[AVISO] No se recibio /turtle1/pose (verifica que ./run_turtlesim.sh este activo)."
fi

echo ""
echo "--- ros2 service list ---"
ros2 service list --no-daemon || true

echo ""
echo "[TIP] Para ver el grafo de nodos y topicos visualmente, ejecuta: ./run_inspect.sh graph"
