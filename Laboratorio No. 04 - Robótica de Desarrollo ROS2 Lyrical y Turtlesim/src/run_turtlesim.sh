#!/usr/bin/env bash
set -euo pipefail

if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    echo "[ERROR] No ejecutes run_turtlesim.sh como root (sudo)."
    exit 1
fi

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ ! -f "$REPO_DIR/.ws/install/setup.bash" ]]; then
    echo "[ERROR] Falta compilar el entorno aislado. Ejecuta primero: ./setup_lab4.sh"
    exit 1
fi

# shellcheck disable=SC1091
source "$REPO_DIR/env_lab4.sh"

if [[ -z "${DISPLAY:-}" && -z "${WAYLAND_DISPLAY:-}" ]]; then
    echo "[ERROR] No se detecto pantalla grafica (DISPLAY/WAYLAND_DISPLAY vacios)."
    echo "        turtlesim_node requiere interfaz grafica (WSLg en Windows, X11 o Wayland)."
    exit 1
fi

echo "[INFO] Iniciando simulador Turtlesim (/turtlesim)..."
exec ros2 run turtlesim turtlesim_node "$@"
