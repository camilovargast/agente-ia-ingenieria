# Arquitectura y diseño

```mermaid
flowchart LR
  WEB[Interfaz web] --> API[FastAPI / OpenAPI]
  CLI[CLI ingeniería] --> N[Núcleo de ingeniería]
  HE[Hermes Agent] --> CLI
  API --> N
  N --> F[Ingesta y contexto]
  N --> P[Propuestas y aprobación]
  N --> V[Validación y revisión]
  N --> T[Trazabilidad y exportación]
  F --> J[(Contexto del proyecto)]
  P --> J
  V --> J
  T --> J
  P -. peticiones seleccionadas .-> CO[SDK GitHub Copilot]
  V --> SH[RDF y SHACL]
  V --> PA[Analizadores SysML v2 y Gherkin]
  T --> G[Markdown, CSV, SysML v2, Gherkin]
```

| Componente | Responsabilidad | Decisión |
| --- | --- | --- |
| `sources.py`, `store.py` | Ingesta, aislamiento y persistencia local | [ADR-01](adr-01.md) |
| `artifacts.py` | Origen, versiones, estados, revisión de vecinos y enlaces | [ADR-01](adr-01.md), [ADR-03](adr-03.md) |
| `assistant.py` | Selección de entradas, propuestas por fase y proveedor de texto estructurado | [ADR-02](adr-02.md) |
| `validation.py` | INCOSE, duplicados, contradicciones, SHACL y analizadores de estándares | [ADR-03](adr-03.md) |
| `trace.py` | Cobertura y exportación de los aprobados | [ADR-03](adr-03.md) |
| `api.py`, `static/`, `cli.py` | Operaciones HTTP, navegador y terminal | [ADR-01](adr-01.md) |
| `pipeline`, `scripts/`, workflows | Verificación, construcción y empaquetado | [ADR-04](adr-04.md) |

## Modelo del contexto

Un proyecto tiene fuentes, artefactos, enlaces y revisiones. Una fuente conserva texto, estado, nombre, fecha y SHA-256. Un artefacto tiene ID, tipo, categoría, texto, origen, estado de aprobación, bandera de revisión e historial. El origen puede señalar una fuente o un ingeniero. Las citas de extracción se comprueban antes de persistir la propuesta.

Necesidad, Requisito, Arquitectura y Prueba son los tipos de traza de la práctica. Las categorías Actor y Restricción se guardan en la familia Necesidad como contexto. Un actor no origina requisitos: el enlace hacia un requisito parte de la necesidad o la restricción que lo involucra. Al generar, no se crean propuestas con el mismo tipo, categoría y texto normalizado que un artefacto existente no rechazado. Diseño se representa como subtipo de Arquitectura. Verificación y Validación se representan como subtipos de Prueba. El objetivo de cobertura usa la categoría Necesidad y cuenta una cadena por necesidad.

## Estándares aplicados

La arquitectura utiliza notación textual SysML v2. Las pruebas usan Gherkin en español. SHACL opera sobre una proyección RDF del contexto. Las reglas léxicas siguen los fragmentos de la guía INCOSE GtWR v4 seleccionados por el equipo. La aplicación expone REST con OpenAPI y usa OpenSpec para mantener las especificaciones derivadas de la matriz.

- [OMG SysML v2](https://www.omg.org/spec/SysML/2.0)
- [W3C SHACL](https://www.w3.org/TR/shacl/)
- [Referencia Gherkin](https://cucumber.io/docs/gherkin/reference/)
- [OpenSpec](https://github.com/Fission-AI/OpenSpec)
