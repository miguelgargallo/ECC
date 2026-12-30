#!/usr/bin/env bash
# Instala el paquete ECC de Ebba en Hermes. Sin red, sin npm, sin auto-actualización.
# Uso: ebba/instalar.sh            (destino: $HERMES_HOME o ~/.hermes)
#      ebba/instalar.sh --quitar   (borra solo lo que instaló este script)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
HH="${HERMES_HOME:-$HOME/.hermes}"
PARTES=(skills/ecc skills/ecc-roles skills/ecc-comandos skills/ecc-reglas hooks/ecc)
MARCA=".ebba-ecc"

quitar() {
  for p in "${PARTES[@]}"; do
    if [ -f "$HH/$p/$MARCA" ]; then rm -rf -- "${HH:?}/$p"; fi
  done
}

if [ "${1:-}" = "--quitar" ]; then quitar; echo "ECC quitado de $HH"; exit 0; fi

command -v python3 >/dev/null || { echo "Falta python3" >&2; exit 1; }
SAL="$(mktemp -d)"; trap 'rm -rf -- "$SAL"' EXIT
python3 "$AQUI/construir.py" "$SAL/paquete" >/dev/null
python3 "$AQUI/comprobar.py" "$SAL/paquete" >/dev/null || {
  python3 "$AQUI/comprobar.py" "$SAL/paquete" | grep FALLO >&2; echo "No se instala: el paquete no pasa la comprobación" >&2; exit 1; }

for p in "${PARTES[@]}"; do
  if [ -e "$HH/$p" ] && [ ! -f "$HH/$p/$MARCA" ]; then
    echo "$HH/$p ya existe y no es de este instalador; no lo toco" >&2; exit 1
  fi
done
quitar
for p in "${PARTES[@]}"; do
  mkdir -p "$HH/$p"
  cp -R "$SAL/paquete/$p/." "$HH/$p/"
  cat "$SAL/paquete/VERSION" > "$HH/$p/$MARCA"
done
cp "$SAL/paquete/LICENSE" "$HH/skills/ecc/LICENSE"
chmod +x "$HH"/hooks/ecc/*.py

N=$(find "$HH/skills/ecc" "$HH/skills/ecc-roles" "$HH/skills/ecc-comandos" "$HH/skills/ecc-reglas" -name SKILL.md | wc -l)
echo "ECC $(cat "$SAL/paquete/VERSION") en $HH: $N skills y 2 hooks."
if ! grep -q 'hooks/ecc/config-protection.py' "$HH/config.yaml" 2>/dev/null; then
  cat <<HOOKS

Para activar los 2 hooks, añade esto a $HH/config.yaml (dentro de "hooks:" si ya existe) y reinicia Hermes:

hooks:
  pre_tool_call:
    - matcher: "patch|write_file|edit|write|apply_patch|str_replace_editor"
      command: "python3 $HH/hooks/ecc/config-protection.py"
      timeout: 10
  post_tool_call:
    - matcher: "patch|write_file|edit|write|apply_patch|str_replace_editor"
      command: "python3 $HH/hooks/ecc/check-console-log.py"
      timeout: 10
HOOKS
fi
