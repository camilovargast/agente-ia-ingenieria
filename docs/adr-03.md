# ADR-03 · Validación y trazabilidad separadas de generación

**Decisión.** Se proyecta el contexto a RDF y se ejecutan formas SHACL versionadas. El análisis léxico aplica cinco reglas de la práctica INCOSE, el comparador normalizado agrupa requisitos repetidos y el analizador determinista propone contradicciones de polaridad o límites. El proveedor de IA puede sugerir contradicciones semánticas. `sysmlpy` analiza la arquitectura textual y el parser oficial de Gherkin analiza los escenarios en español.

**Motivo.** La evidencia de validación debe ser verificable e independiente de la redacción del modelo. Los enlaces explícitos sirven tanto a la matriz como al marcado de vecinos ante cambios.

**Consecuencias.** El informe devuelve regla, elemento y fragmento cuando existe. El análisis léxico es un subconjunto de INCOSE y la validación de SysML v2 comprueba sintaxis. Los casos Gherkin describen el comportamiento esperado del sistema modelado. Su verificación aquí comprueba su sintaxis, contenido y enlace. Una cadena completa parte de una necesidad aprobada y pasa por un mismo requisito aprobado con al menos una arquitectura y una prueba aprobadas.

**Trazabilidad.** RF-APR-02, RF-VAL-01–06, RF-TRZ-01–04, RF-INT-02–03, RNF-REN-02 y RNF-CAL-02. Implementación en `ingenieria/validation.py`, `ingenieria/standards/context.ttl`, `ingenieria/trace.py` y `ingenieria/artifacts.py`. Pruebas en `tests/test_validation.py`, `tests/test_functional.py` y `tests/test_operations.py`.
