# ADR-01 · Aplicación local con contexto por proyecto

**Decisión.** Un solo núcleo Python sirve la API FastAPI, la interfaz web y la CLI. El contexto se guarda como una instantánea JSON en `data/<proyecto>/context.json`, con identificadores de artefacto locales y un único escritor por proyecto. Los ficheros de entrada se transforman en texto, fecha, huella y metadatos. La instantánea se confirma por reemplazo atómico. La portada arranca con un caso ficticio.

**Motivo.** La evaluación debe poder repetir el flujo en un portátil, observar el contexto entre sesiones y trabajar con proyectos aislados. JSON permite inspeccionar y conservar una instantánea del caso sin arrancar una base de datos. El evaluador puede usar comandos o navegador.

**Consecuencias.** El prototipo se ejecuta en macOS y Linux con un proceso local. Conserva versiones textuales y el estado de revisión. La estructura encaja con un único ingeniero activo por proyecto. Las sesiones simultáneas del mismo usuario comparten los cambios desde la misma raíz de datos.

**Trazabilidad.** RF-ING-01–05, RF-CTX-01–05, RF-GEN-04, RF-APR-01, RNF-PRI-01, RNF-REN-01 y RNF-USA-01. Implementación en `ingenieria/store.py`, `ingenieria/sources.py`, `ingenieria/artifacts.py`, `ingenieria/api.py` y `ingenieria/cli.py`. Pruebas en `tests/test_functional.py` y `tests/test_operations.py`.
