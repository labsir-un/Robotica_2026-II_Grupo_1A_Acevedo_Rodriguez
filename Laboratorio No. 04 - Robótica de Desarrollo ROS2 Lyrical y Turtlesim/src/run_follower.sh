#!/usr/bin/env bash
set -euo pipefail

if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    echo "[ERROR] No ejecutes run_follower.sh como root (sudo)."
    exit 1
fi

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ ! -f "$REPO_DIR/.ws/install/setup.bash" ]]; then
    echo "[ERROR] Falta compilar el entorno aislado. Ejecuta primero: ./setup_lab4.sh"
    exit 1
fi

# shellcheck disable=SC1091
source "$REPO_DIR/env_lab4.sh"

echo "[INFO] Iniciando nodo seguidor (/turtle_follower): crea turtle2 en (2.0, 2.0) con lapiz amarillo y sigue a turtle1..."
exec ros2 run my_turtle_controller turtle_follower "$@"
