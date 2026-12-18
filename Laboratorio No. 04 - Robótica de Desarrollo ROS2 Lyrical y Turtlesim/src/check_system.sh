#!/usr/bin/env bash
set -euo pipefail

# Diagnostico de solo lectura: nunca modifica archivos ni ejecuta sudo.
STRICT=0
if [[ "${1:-}" == "--strict" ]]; then
    STRICT=1
fi

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MISSING_REQ=0

echo "============================================================"
echo " Diagnostico del sistema - Laboratorio 04 (solo lectura)"
echo "============================================================"

if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    echo "[ERROR] No ejecutes este proyecto como root (sudo)."
    MISSING_REQ=1
else
    echo "[OK] Usuario normal (UID ${EUID:-$(id -u)})."
fi

if [[ -f /opt/ros/lyrical/setup.bash ]]; then
    echo "[OK] ROS 2 Lyrical Luth encontrado en /opt/ros/lyrical."
else
    echo "[FALTA] No existe /opt/ros/lyrical/setup.bash."
    echo "        Instala ROS 2 Lyrical Luth (Ubuntu 26.04 LTS) antes de continuar."
    MISSING_REQ=1
fi

# Cargar ROS 2 temporalmente en este subshell para verificar herramientas ROS
if [[ -f /opt/ros/lyrical/setup.bash ]]; then
    set +u
    # shellcheck disable=SC1091
    source /opt/ros/lyrical/setup.bash
    set -u
fi

for cmd in python3 colcon ros2; do
    if command -v "$cmd" >/dev/null 2>&1; then
        echo "[OK] Comando obligatorio disponible: $cmd"
    else
        echo "[FALTA] Comando obligatorio no encontrado: $cmd"
        MISSING_REQ=1
    fi
done

echo "--- Paquetes ROS 2 obligatorios ---"
if command -v ros2 >/dev/null 2>&1; then
    for pkg in rclpy turtlesim turtlesim_msgs geometry_msgs std_srvs; do
        if ros2 pkg prefix "$pkg" >/dev/null 2>&1; then
            echo "[OK] Paquete ROS 2 disponible: $pkg"
        else
            echo "[FALTA] Paquete ROS 2 no encontrado: $pkg"
            case "$pkg" in
                turtlesim|turtlesim_msgs)
                    echo "        Sugerencia: sudo apt update && sudo apt install -y ros-lyrical-turtlesim"
                    ;;
                *)
                    echo "        Sugerencia: instala ros-lyrical-${pkg//_/-}"
                    ;;
            esac
            MISSING_REQ=1
        fi
    done
else
    echo "[FALTA] No se pueden verificar paquetes ROS 2 porque ros2 no esta disponible."
    MISSING_REQ=1
fi

echo "--- Middleware y herramientas opcionales ---"
if compgen -G "/opt/ros/lyrical/lib*/librmw_cyclonedds_cpp.so" >/dev/null || \
   compgen -G "/opt/ros/lyrical/lib/*/librmw_cyclonedds_cpp.so" >/dev/null; then
    echo "[OK] rmw_cyclonedds_cpp disponible (recomendado en WSL2/red local)."
else
    echo "[AVISO] rmw_cyclonedds_cpp no encontrado; se usara el RMW por defecto."
    echo "        Opcional: sudo apt update && sudo apt install -y ros-lyrical-rmw-cyclonedds-cpp"
fi

if command -v rqt_graph >/dev/null 2>&1 || (command -v ros2 >/dev/null 2>&1 && ros2 pkg prefix rqt_graph >/dev/null 2>&1); then
    echo "[OK] Herramienta opcional disponible: rqt_graph"
else
    echo "[AVISO] Herramienta opcional no encontrada: rqt_graph (solo necesaria para ./run_inspect.sh graph)"
fi

echo "--- Entorno grafico y disco ---"
if [[ -n "${DISPLAY:-}" || -n "${WAYLAND_DISPLAY:-}" ]]; then
    echo "[OK] Entorno grafico detectado (DISPLAY='${DISPLAY:-}', WAYLAND_DISPLAY='${WAYLAND_DISPLAY:-}')."
else
    echo "[AVISO] Sin DISPLAY/WAYLAND_DISPLAY; turtlesim_node y rqt_graph requieren pantalla grafica (WSLg/X11/Wayland)."
fi

FREE_KB=$(df -Pk "$REPO_DIR" | awk 'NR==2 {print $4}')
FREE_MB=$((FREE_KB / 1024))
if [[ "$FREE_MB" -ge 150 ]]; then
    echo "[OK] Espacio libre en disco: ${FREE_MB} MB."
else
    echo "[AVISO] Poco espacio libre (${FREE_MB} MB; se recomiendan >= 150 MB)."
fi

echo "============================================================"
if [[ "$MISSING_REQ" -ne 0 ]]; then
    echo "[RESULTADO] Faltan requisitos obligatorios."
    if [[ "$STRICT" -eq 1 ]]; then
        exit 1
    fi
else
    echo "[RESULTADO] Sistema apto para compilar y ejecutar Laboratorio 04."
fi
