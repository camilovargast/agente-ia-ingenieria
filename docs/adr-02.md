# ADR-02 · Generación, revisión y ejecución desde Hermes

**Decisión.** Las fases comparten un servicio de generación que selecciona la evidencia del proyecto activo y guarda propuestas únicamente después de validar la respuesta. El adaptador de IA usa el SDK de GitHub Copilot, que conserva la API `copilot` en su distribución actual. El modo de plantillas locales ejecuta el mismo flujo de datos. La plataforma Hermes se interpreta como Nous Hermes Agent y descubre la skill local del repositorio.

**Motivo.** Copilot y OpenSpec son herramientas de referencia de la asignatura. Los dos motores permiten demostrar operaciones con y sin una cuenta externa. Hermes entra por comandos del núcleo, que también están disponibles para la demostración reproducible.

**Consecuencias.** El proveedor externo recibe texto de las entradas seleccionadas, su evidencia y extractos de sus fuentes en una sesión nueva sin herramientas. El contexto indexado sigue local. La sesión Hermes requiere su runtime y un modelo configurado; se validó con un modelo real el 09/12/2026. El equipo conserva el control de las aprobaciones.

**Trazabilidad.** RF-ING-06, RF-GEN-01–03, RF-INT-01 y RNF-PRI-02. Implementación en `ingenieria/assistant.py`, `.hermes/skills/ingenieria-ciclo/SKILL.md` y `scripts/hermes-puente`. Pruebas en `tests/test_functional.py` y `tests/test_operations.py`.
