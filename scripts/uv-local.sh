#!/bin/sh
if command -v uv >/dev/null 2>&1; then
    UV_EXE=$(command -v uv)
elif [ -x "$HOME/.local/bin/uv" ]; then
    UV_EXE="$HOME/.local/bin/uv"
else
    printf '%s\n' 'Se requiere uv: https://docs.astral.sh/uv/getting-started/installation/' >&2
    exit 1
fi


sync_runtime() {
    if [ -n "${COPILOT_GITHUB_TOKEN:-}" ]; then
        set -- --extra copilot "$@"
    fi
    "$UV_EXE" sync --locked --no-dev "$@"
}
