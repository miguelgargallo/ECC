# ECC para Ebba (Hermes)

ECC convertido a formato nativo de Hermes: solo skills y 2 hooks en Python.
Sin red, sin npm, sin auto-actualización, sin enlaces a autores ni patrocinador.

## Instalar (en el equipo donde corre Hermes)

```bash
git clone -b ebba https://github.com/miguelgargallo/ECC ~/ecc-ebba
~/ecc-ebba/ebba/instalar.sh
```

Luego pega en `~/.hermes/config.yaml` el bloque `hooks:` que imprime el instalador y reinicia Hermes.
Quitar: `~/ecc-ebba/ebba/instalar.sh --quitar`. Actualizar: `git -C ~/ecc-ebba pull` y volver a instalar.

## Qué entra

- `skills/ecc/`: 61 skills (TDD, revisión, seguridad, Swift/SwiftUI, Go, Python, TS, Rust, C++, Java, Docker, red casera).
- `skills/ecc-roles/`: 26 agentes de ECC como skills `rol-*` (para `delegate_task`).
- `skills/ecc-comandos/`: 12 comandos como `/ecc-plan`, `/ecc-code-review`, etc.
- `skills/ecc-reglas/`: reglas por lenguaje, `reglas-swift`, `reglas-golang`, etc.
- `hooks/ecc/`: `config-protection.py` (bloquea aflojar linters) y `check-console-log.py` (avisa).

La lista está en `seleccion.txt`. Para añadir o quitar algo, edita esa lista y reinstala.

## Qué se ha quitado y por qué

- Runtime de hooks de Claude Code: puede mandar texto de la conversación a un LLM externo, sondear MCPs y guardar sesiones, costes y observaciones.
- Skills que registran uso (continuous-learning, skill tracker, cost-tracking) y las de servicios del autor o su patrocinador (AgentShield, Itô, x402, ECC-Tools).
- Paquete npm `ecc-universal`, `auto-update`, Discord, GitHub App y enlaces a los autores.
- `iconify_gen.sh` de ios-icon-gen (llama a una API externa).

`comprobar.py` falla si vuelve a aparecer algo de eso o código con llamadas de red. El instalador lo ejecuta siempre.

## Licencia

ECC es MIT. La licencia exige conservar el aviso de copyright: va en `LICENSE` y no crea ninguna dependencia.
