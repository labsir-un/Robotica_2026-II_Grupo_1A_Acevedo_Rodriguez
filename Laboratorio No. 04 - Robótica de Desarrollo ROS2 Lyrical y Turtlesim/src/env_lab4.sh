#!/usr/bin/env bash
# Script seguro para hacer "source ./env_lab4.sh" en una terminal interactiva.
# No modifica ~/.bashrc, no activa set -e y usa return en lugar de exit.

_lab4_env_main() {
    local repo_dir
    repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

    if [[ ! -f /opt/ros/lyrical/setup.bash ]]; then
        echo "[ERROR] No se encontro /opt/ros/lyrical/setup.bash." >&2
        return 1
    fi

    # Evitar fallos con variables no definidas al hacer source en bash con set -u
    local had_nounset=0
    if [[ $- == *u* ]]; then
        had_nounset=1
        set +u
    fi

    # shellcheck disable=SC1091
    source /opt/ros/lyrical/setup.bash

    if compgen -G "/opt/ros/lyrical/lib*/librmw_cyclonedds_cpp.so" >/dev/null || \
       compgen -G "/opt/ros/lyrical/lib/*/librmw_cyclonedds_cpp.so" >/dev/null; then
        export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
    else
        echo "[INFO] rmw_cyclonedds_cpp no instalado; manteniendo RMW_IMPLEMENTATION='${RMW_IMPLEMENTATION:-default}'."
    fi

    export LAB4_ROOT="$repo_dir"

    if [[ -f "$repo_dir/.ws/install/setup.bash" ]]; then
        # shellcheck disable=SC1091
        source "$repo_dir/.ws/install/setup.bash"
    else
        echo "[AVISO] Aun no se ha compilado .ws/. Ejecuta primero: $repo_dir/setup_lab4.sh"
    fi

    if [[ "$had_nounset" -eq 1 ]]; then
        set -u
    fi
    return 0
}

_lab4_env_main
unset -f _lab4_env_main
