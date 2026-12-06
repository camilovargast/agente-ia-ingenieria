# CLAUDE.md

Este archivo orienta a Claude Code (claude.ai/code) cuando trabaja con el código de este repositorio. Mantenlo en español.

## Proyecto

Proyecto 6 del máster de la UC3M (Grupo 6-35-58): un asistente de ingeniería de sistemas que carga fuentes (PDF/TXT/MD/DOCX) en un contexto persistente por proyecto, genera artefactos del ciclo de vida (necesidades → requisitos → arquitectura/diseño en SysML v2 → verificación/validación en Gherkin), exige aprobación humana, los valida y exporta una matriz de trazabilidad. Todo lo que ve la persona usuaria (interfaz, mensajes de error, ayuda de la CLI, documentación, mensajes de commit) está en **español**; mantenlo así.

## Comandos

Todas las herramientas pasan por `uv` (lockfile fijado; usa siempre `--locked`/`--no-sync` como hacen los scripts).

```sh
./arrancar                       # sincroniza dependencias y sirve la interfaz web en :8000 (precarga «invernadero»)
./arrancar --sin-demo            # arranca sin precargar; PORT=8080 ./arrancar para otro puerto
./pipeline                       # verificación completa de CI: ruff, formato, pytest + cobertura ≥80 %, documentación,
                                 # radon, node --check app.js, OpenSpec, construcción del wheel y prueba de humo
./pipeline --servir              # lo mismo y después sirve el wheel construido

uv run --locked pytest                                   # todas las pruebas
uv run --locked pytest tests/test_validation.py::test_x  # una sola prueba
uv run --locked ruff check ingenieria scripts tests
uv run --locked ruff format ingenieria scripts tests
uv run --locked python scripts/generar_docs.py           # regenera la documentación derivada (ver abajo)
uv run --locked ingenieria --help   # servir, demo, proyectos, crear, consultar, cargar, artefacto, editar,
                                    # decidir, enlazar, generar, revisar, exportar, validar, indicadores
./entrega GRUPO_6-35-58          # genera dist/<grupo>.tgz; se niega a correr con cambios sin versionar
```

La validación OpenSpec de `./pipeline` requiere Node 22+ y npm. La generación con Copilot requiere `COPILOT_GITHUB_TOKEN` (y opcionalmente `COPILOT_MODEL`); `scripts/uv-local.sh` agrega el extra `copilot` automáticamente cuando el token está definido.

## Arquitectura

El paquete `ingenieria/` es una aplicación FastAPI más una CLI con argparse que comparten los mismos módulos:

- `domain.py` — modelos de entrada Pydantic y el vocabulario central: tipos de artefacto (`Necesidad`/`Requisito`/`Arquitectura`/`Prueba` → IDs `NEC-/REQ-/ARQ-/PRU-NNN`), categorías permitidas por tipo, estados (`Propuesto`/`Aprobado`/`Rechazado`), fases de generación y las únicas direcciones de enlace válidas (`LINKS`). `Problem(mensaje, status)` es el único tipo de error; la API lo convierte en JSON con ese código HTTP.
- `store.py` — no hay base de datos. Cada proyecto es `$INGENIERIA_DATA/<id>/context.json` (por defecto `data/`), una única instantánea JSON con `sources`, `artifacts`, `links` y `reviews`. Toda modificación debe hacerse con `with store.write(pid) as context:`, que toma un bloqueo `fcntl`, incrementa `revision` y guarda de forma atómica.
- `artifacts.py` — funciones puras sobre el diccionario del contexto: crear, editar (archiva la versión anterior y marca como `pending` los artefactos enlazados para revisar el impacto; si título y texto no cambian, no hace nada), decidir y enlazar.
- `sources.py` — ingesta con procedencia y huella; rechaza cargas duplicadas.
- `assistant.py` — generación por fase. `STAGES` define qué artefactos aprobados de la fase anterior alimentan cada fase. Dos motores: `demo` (plantillas locales deterministas, sin credenciales) y `copilot` (SDK de GitHub Copilot, importado de forma diferida como `copilot`, sin herramientas y con salida restringida por esquema JSON). Todas las propuestas quedan en `Propuesto` y necesitan una decisión humana.
- `validation.py` — reglas tipo INCOSE, SHACL sobre una vista RDF del contexto (`standards/context.ttl`), sintaxis SysML v2 (`sysmlpy`) y Gherkin, duplicados y contradicciones.
- `trace.py` — matriz de trazabilidad e indicadores de cobertura calculados **solo con artefactos aprobados**, y exportación a Markdown/CSV/ZIP.
- `demo.py` — precarga el proyecto ficticio «Invernadero UC3M» (id `invernadero`). La demostración de la defensa depende de él: aprobar `ARQ-004` y `PRU-004` sube las cadenas completas del 75 % al 100 %; las pruebas lo comprueban, así que mantén la precarga coherente.
- `static/` — interfaz de una sola página en JavaScript sin framework ni paso de compilación.

Las pruebas (`tests/conftest.py`) usan un `Store` sobre `tmp_path`, un `TestClient(create_app(store))` y el fixture `demo` para el proyecto precargado.

## Trazabilidad de requisitos (archivos derivados)

`docs/requisitos_v2.csv` (separado por `|`, exactamente 38 filas) es la única fuente de verdad de los requisitos. Cada fila indica su archivo de componente, su ADR (`docs/adr-NN.md`) y los nombres de las funciones de prueba que lo verifican. `scripts/generar_docs.py` comprueba que todo eso exista y genera `openspec/specs/*/spec.md` y `docs/trazabilidad.md`; con `--check` (lo ejecuta `./pipeline`) falla si están desactualizados. Por lo tanto:

- Nunca edites a mano `openspec/specs/*/spec.md` ni `docs/trazabilidad.md`; edita el CSV y regenera.
- Renombrar o eliminar una prueba, un archivo de componente o un ADR citado en el CSV rompe la generación de la documentación: actualiza también el CSV.

## Flujo de trabajo

`main` es la versión entregable y `develop` integra; se trabaja en `feature/p6-XX-descripcion` o `fix/p6-XX-descripcion` creadas desde `develop`, y los PR van hacia `develop`, no hacia `main`. Los PR enlazan el issue, el ID del requisito y la prueba o el ADR, siguiendo `.github/pull_request_template.md`. La CI (`.github/workflows/ci.yml`) ejecuta `./pipeline`, una prueba de humo con Docker Compose y `./entrega`.

`.hermes/skills/ingenieria-ciclo/SKILL.md` junto con `scripts/hermes-puente` exponen a Hermes Agent un subconjunto de la CLI (consulta y generación); mantén las operaciones permitidas del puente alineadas con los nombres de los comandos de la CLI.
