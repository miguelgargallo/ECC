#!/usr/bin/env python3
"""Comprueba el paquete de Ebba. Sale con 1 si algo no cumple.

Uso: python3 ebba/comprobar.py [carpeta_paquete]
- Ninguna mención a autores, patrocinador, comunidad o servicios de ECC.
- Ningún fichero ejecutable con llamadas de red (sin telemetría posible).
- Cada skill con nombre válido, único y descripción.
"""
import re
import sys
from collections import Counter
from pathlib import Path

P = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "paquete")
VETADO = re.compile(r"affaan|ecc\.tools|ecc-tools|discord\.gg|itomarkets|\bIt[oô]\b"
                    r"|sponsor|ecc-universal|agentshield|\becc (install|memory|loop)|CLAUDE_PLUGIN_ROOT", re.I)
RED = re.compile(r"\bcurl\b|\bwget\b|fetch\(|require\(['\"]node:(https?|net|dgram)|"
                 r"require\(['\"](https?|net|dgram)['\"]|URLSession|\brequests\.|urllib|"
                 r"socket\.|http\.client|Invoke-WebRequest|\bnc\b")
fallos, nombres, hosts = [], Counter(), Counter()
for f in sorted(P.rglob("*")):
    if f.is_dir():
        continue
    rel = f.relative_to(P).as_posix()
    if rel == "LICENSE":
        continue  # el aviso MIT es obligatorio y no es un enlace
    t = f.read_text(encoding="utf-8", errors="replace")
    for i, l in enumerate(t.splitlines(), 1):
        if VETADO.search(l):
            fallos.append(f"{rel}:{i}: mención vetada: {l.strip()[:90]}")
    if f.suffix not in {".md", ".txt", ".sql", ".json", ".yaml", ".yml"} and RED.search(t):
        fallos.append(f"{rel}: código con llamadas de red")
    hosts.update(re.findall(r"https?://([^/\s)\"'`>]+)", t))
    if f.name == "SKILL.md":
        m = re.search(r"^name: (.+)$", t, re.M)
        n = m.group(1).strip() if m else ""
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", n):
            fallos.append(f"{rel}: nombre no válido '{n}'")
        nombres[n] += 1
        if not re.search(r"^description: \S", t, re.M):
            fallos.append(f"{rel}: sin descripción")
fallos += [f"nombre repetido: {n}" for n, c in nombres.items() if c > 1]
print(f"{sum(nombres.values())} skills, {len(fallos)} fallos")
print("Enlaces de consulta (solo texto, no se llaman):", ", ".join(h for h, _ in hosts.most_common()))
for x in fallos:
    print("FALLO", x)
sys.exit(1 if fallos else 0)
