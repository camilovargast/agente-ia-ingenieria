# ADR-04 · Construcción y evidencia reproducibles

**Decisión.** `uv.lock` fija dependencias. La pipeline valida el código y las especificaciones, ejecuta las pruebas, mide cobertura y complejidad, construye un wheel y lo instala en un entorno limpio. Se generan HTML de requisitos y OpenAPI desde fuentes versionadas. GitHub Actions empaqueta y verifica el despliegue. Los resultados de la hipótesis se calculan a partir de mediciones y revisión experta registradas.

**Motivo.** La consigna pide un proceso repetible y evidencia que permita comparar el resultado con criterios explícitos. Las demostraciones y los resultados experimentales tienen protocolos de verificación diferenciados en la matriz.

**Consecuencias.** Un evaluador puede repetir el arranque y las pruebas sin credenciales del modelo. Las mediciones comparativas necesitan una ejecución real de cada brazo con su revisión humana. El repositorio conserva el guion, los requisitos, las pruebas y la configuración de CI/CD.

**Trazabilidad.** RNF-MNT-01 y RNF-CAL-01. Implementación en `pipeline`, `scripts/generar_docs.py`, `scripts/evaluar.py` y `.github/workflows/ci.yml`. Protocolo en `docs/evaluacion.md`.
