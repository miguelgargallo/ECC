#!/usr/bin/env python3
"""Genera el paquete ECC para Ebba (Hermes) desde este repositorio.

Uso: python3 ebba/construir.py [carpeta_salida]   (por defecto: ebba/paquete)

Sin red, sin npm, solo la biblioteca estándar. Lee ebba/seleccion.txt y deja:
  paquete/skills/ecc/<skill>/SKILL.md            skills de ECC
  paquete/skills/ecc-roles/<rol>/SKILL.md        agentes de ECC como skills de rol
  paquete/skills/ecc-comandos/<cmd>/SKILL.md     comandos de ECC como skills (/ecc-<cmd>)
  paquete/skills/ecc-reglas/<lengua>/SKILL.md    reglas comunes + del lenguaje
  paquete/hooks/ecc/*.py                         hooks nativos de Hermes
  paquete/LICENSE                                aviso MIT (obligatorio al copiar)
"""
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else RAIZ / "ebba" / "paquete"

# Líneas que se quitan: enlaces y menciones a autores, patrocinador, comunidad,
# servicios propios de ECC y su actualización.
QUITAR = re.compile(
    r"affaan|ecc\.tools|ecc-tools|ECC[- ]Tools|discord\.gg|itomarkets|\bIt[oô]\b"
    r"|sponsor|ecc-universal|npm (i|install)[^\n]*\becc\b|auto-update|/ecc-guide"
    r"|github\.com/apps/|\becc (install|memory|loop)",
    re.IGNORECASE,
)
# Ficheros de apoyo que no entran (llaman a servicios externos).
EXCLUIR = {"skills/ios-icon-gen/scripts/iconify_gen.sh"}
# Reglas propias de Claude Code (hooks y subagentes): no aplican en Hermes.
REGLAS_FUERA = {"hooks.md", "agents.md"}
# Campos de cabecera de Claude Code que Hermes no usa.
CAMPOS_FUERA = {"tools", "model", "allowed-tools", "argument-hint", "color"}


# Tramos que dependen de herramientas propias de ECC: (skill, desde, hasta, sustituto).
# Se corta desde la línea que empieza por `desde` hasta la anterior a `hasta`.
TRAMOS = [
    ("tdd-workflow", "1. **Resolve the package manager.**", "2. **Distinguish",
     "1. **Resolve the package manager** from, in order: the `package.json` "
     "`packageManager` field, the lockfile, then npm.\n\n"),
    ("docker-patterns", "### Exercise the ECC Plugin Setup Harness",
     "### Start, Open, Reconnect", ""),
]


def cortar(nombre: str, texto: str) -> str:
    for n, desde, hasta, sust in TRAMOS:
        if n != nombre:
            continue
        a = texto.find(desde)
        b = texto.find(hasta, a + 1) if a >= 0 else -1
        if a < 0 or b < 0:
            sys.exit(f"Tramo no encontrado en {nombre}: {desde!r}")
        texto = texto[:a] + sust + texto[b:]
    return texto


def limpiar(texto: str) -> str:
    return "".join(l for l in texto.splitlines(keepends=True) if not QUITAR.search(l))


def cabecera(texto: str):
    """Devuelve (campos, cuerpo). Campos simples clave: valor."""
    if not texto.startswith("---"):
        return {}, texto
    fin = texto.find("\n---", 3)
    if fin < 0:
        return {}, texto
    campos, actual = {}, None
    for linea in texto[3:fin].strip("\n").splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s?(.*)$", linea)
        if m:
            actual = m.group(1)
            campos[actual] = m.group(2)
        elif actual:
            campos[actual] += "\n" + linea
    return campos, texto[fin + 4:].lstrip("\n")


def escribir_skill(destino: Path, nombre: str, descripcion: str, cuerpo: str, extra=None):
    descripcion = re.sub(r"^[>|][-+]?", "", descripcion.strip())
    descripcion = " ".join(descripcion.strip().strip('"').strip("'").split())
    descripcion = descripcion.replace('"', "'")[:1000]
    lineas = ["---", f"name: {nombre}", f'description: "{descripcion}"']
    for k, v in (extra or {}).items():
        if k not in ("name", "description") and k not in CAMPOS_FUERA:
            lineas.append(f"{k}: {v}")
    lineas += ["metadata:", "  hermes:", "    tags: [ecc, ebba]", "---", ""]
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "SKILL.md").write_text("\n".join(lineas) + limpiar(cuerpo), encoding="utf-8")


def copiar_skill(n: str):
    origen = RAIZ / "skills" / n
    destino = SALIDA / "skills" / "ecc" / n
    for f in sorted(origen.rglob("*")):
        rel = f.relative_to(RAIZ).as_posix()
        if f.is_dir() or rel in EXCLUIR or "/agents/openai.yaml" in rel:
            continue
        d = destino / f.relative_to(origen)
        d.parent.mkdir(parents=True, exist_ok=True)
        if f.name == "SKILL.md":
            campos, cuerpo = cabecera(f.read_text(encoding="utf-8"))
            otros = {k: v for k, v in campos.items() if "\n" not in v}
            escribir_skill(destino, n, campos.get("description", n), cortar(n, cuerpo), otros)
        elif f.suffix in {".md", ".txt"}:
            d.write_text(limpiar(f.read_text(encoding="utf-8")), encoding="utf-8")
        else:
            shutil.copy2(f, d)


def rol(n: str):
    campos, cuerpo = cabecera((RAIZ / "agents" / f"{n}.md").read_text(encoding="utf-8"))
    pre = ("Rol de ECC para Ebba. Úsalo tal cual o pásalo como instrucciones a "
           "`delegate_task` para que lo haga un subagente.\n\n")
    escribir_skill(SALIDA / "skills" / "ecc-roles" / n, f"rol-{n}",
                   campos.get("description", n), pre + cuerpo)


def comando(n: str):
    campos, cuerpo = cabecera((RAIZ / "commands" / f"{n}.md").read_text(encoding="utf-8"))
    pre = ("Comando de ECC para Ebba. `$ARGUMENTS` es el texto que sigue a /"
           f"ecc-{n}. Donde diga un agente de ECC, usa la skill `rol-<agente>`.\n\n")
    escribir_skill(SALIDA / "skills" / "ecc-comandos" / n, f"ecc-{n}",
                   campos.get("description", n), pre + cuerpo)


def reglas(lengua: str):
    partes = []
    for carpeta in ("common", lengua):
        for f in sorted((RAIZ / "rules" / carpeta).glob("*.md")):
            if f.name in REGLAS_FUERA:
                continue
            _, cuerpo = cabecera(f.read_text(encoding="utf-8"))
            partes.append(f"<!-- {carpeta}/{f.name} -->\n{cuerpo.strip()}\n")
    escribir_skill(SALIDA / "skills" / "ecc-reglas" / lengua, f"reglas-{lengua}",
                   f"Reglas de estilo, pruebas, seguridad y patrones para código {lengua}. "
                   f"Cárgalas antes de escribir o revisar código {lengua}.",
                   "\n".join(partes))


def main():
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    hechos = {"skill": copiar_skill, "agente": rol, "comando": comando, "reglas": reglas}
    cuenta = {}
    for linea in (RAIZ / "ebba" / "seleccion.txt").read_text(encoding="utf-8").splitlines():
        linea = linea.split("#", 1)[0].strip()
        if not linea:
            continue
        tipo, nombre = linea.split()
        hechos[tipo](nombre)
        cuenta[tipo] = cuenta.get(tipo, 0) + 1
    hooks = SALIDA / "hooks" / "ecc"
    hooks.mkdir(parents=True)
    for f in (RAIZ / "hooks" / "hermes").glob("*.py"):
        shutil.copy2(f, hooks / f.name)
    shutil.copy2(RAIZ / "LICENSE", SALIDA / "LICENSE")
    (SALIDA / "VERSION").write_text(
        (RAIZ / "VERSION").read_text().strip() + "-ebba\n", encoding="utf-8")
    print("Paquete en", SALIDA, cuenta)


if __name__ == "__main__":
    main()
