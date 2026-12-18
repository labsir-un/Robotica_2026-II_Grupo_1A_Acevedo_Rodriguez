#!/usr/bin/env bash
set -euo pipefail

if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    echo "[ERROR] No ejecutes run_controller.sh como root (sudo)."
    exit 1
fi

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ ! -f "$REPO_DIR/.ws/install/setup.bash" ]]; then
    echo "[ERROR] Falta compilar el entorno aislado. Ejecuta primero: ./setup_lab4.sh"
    exit 1
fi

# shellcheck disable=SC1091
source "$REPO_DIR/env_lab4.sh"

echo "[INFO] Iniciando controlador interactivo (/turtle_controller)..."
echo "       Teclas: Flechas (mover) | s (cuadrado) | t (triangulo) | a (auto) | p (lapiz) | r (reset) | q (parar)"
echo "       Letras: L A M (Leonardo) | J M R S (José Manuel) | Salir: x o Ctrl+C"
exec ros2 run my_turtle_controller move_turtle "$@"
