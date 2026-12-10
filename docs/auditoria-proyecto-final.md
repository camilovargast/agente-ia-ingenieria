# Auditoría frente a PROYECTO_FINAL

Revisión del 5 de diciembre de 2026 del Proyecto 6, **Asistente de ingeniería para el ciclo de vida del sistema**. La consigna se comprobó contra el código y una ejecución en una copia limpia del repositorio. La [matriz de los 38 requisitos v2](trazabilidad.md) recoge además los compromisos de la práctica del equipo.

## Resultado

El asistente es funcional en modo local con plantillas. Se verificaron la ingesta, el contexto persistente, las seis fases de generación, la revisión, la trazabilidad, las exportaciones y el arranque desde el paquete construido. El cierre completo de la consigna requiere evidencia del modelo real, del contenedor y del trabajo gestionado en una plataforma como GitHub. La práctica añade la sesión Hermes, ya validada, y el experimento comparativo, pendiente.

| Origen en la consigna | Criterio | Resultado | Evidencia y alcance |
| --- | --- | --- | --- |
| §4, p. 4 | Ingeniería de sistemas, arquitectura, V&V y ciclo de vida | Verificado localmente | [Arquitectura, artefactos, estándares y ADR](diseno.md). [Casos funcionales](../tests/test_functional.py) y [verificación de artefactos](../tests/test_validation.py). |
| §4, p. 4 y propuesta 6, p. 6 | IA generativa y herramientas de referencia | Integración implementada, inferencia pendiente | [Adaptador Copilot](../ingenieria/assistant.py), SDK instalado sobre el paquete limpio y [contrato simulado que comprueba el aislamiento](../tests/test_operations.py). [Ocho especificaciones OpenSpec](../openspec/specs) verificadas con el CLI oficial. Queda una llamada con una credencial autorizada y evaluación de la respuesta generada. |
| Propuesta 6, p. 6 | Contexto persistente del proyecto | Verificado localmente | [Almacenamiento por proyecto](../ingenieria/store.py). Una nueva instancia recupera las fuentes, versiones y enlaces. El contexto del proyecto activo alimenta la generación. |
| Propuesta 6, p. 6 | Necesidades, requisitos, arquitectura, diseño, verificación y validación | Verificado con plantillas locales | El [flujo funcional](../tests/test_functional.py) recorre las seis fases desde una fuente. Los modelos y escenarios se analizan con parsers. La inferencia autenticada se verifica por separado. |
| Propuesta 6, p. 6 | Generación y revisión de artefactos | Verificado localmente | Propuestas, decisiones humanas, hallazgos INCOSE, validación RDF/SHACL, contradicciones, duplicados y sintaxis. En Chrome, R7 identifica «rápido» en REQ-005. La revisión semántica con Copilot comparte el pendiente de inferencia real. |
| Propuesta 6, p. 6 | Trazabilidad entre artefactos | Verificado localmente | [Enlaces y cobertura](../ingenieria/trace.py). Al aprobar ARQ-004 y PRU-004, el caso nuevo pasa de 3/4 a 4/4 cadenas. El cambio de un requisito conserva su historial y marca los vecinos para revisar. |
| Propuesta 6, p. 6 | Integración con herramientas de desarrollo | Verificado localmente | API REST, CLI y exportación Markdown, CSV, SysML v2 y Gherkin para revisión y control de versiones. Se comprobó el ZIP que genera el flujo de navegador y el vínculo de REQ-004 en la matriz. |
| §6, p. 8 | Sistema definido mediante estándares | Verificado localmente | Notación SysML v2 y Gherkin, [formas SHACL sobre RDF](../ingenieria/standards/context.ttl), OpenAPI generado y reglas léxicas INCOSE de la práctica. La prueba de modelos y escenarios comprueba sintaxis. |
| §7, pp. 8–9 | Pruebas automáticas e integración continua | Verificado localmente, ejecución remota pendiente | 25 pruebas aprobadas. Pruebas unitarias y funcionales ejecutadas localmente por `./pipeline`. El [workflow de CI](../.github/workflows/ci.yml) utiliza el mismo comando. Queda comprobar la ejecución del workflow en el repositorio del equipo. |
| §7, p. 8 | Scrum, sprints, issues, etiquetas y ramas en una plataforma | Parcial | Ramas locales `main` y `develop`, [backlog de cuatro sprints](backlog.csv), plantillas y [workflow para materializar issues e hitos](../.github/workflows/backlog.yml). Quedan publicar en la plataforma del equipo y documentar las revisiones de los sprints, issues y reglas de rama que realmente se usaron. |
| §7, pp. 8–9 | Configuración, construcción y despliegue automatizados | Verificado localmente, Docker pendiente | `./pipeline --servir` instala el wheel en un entorno limpio y arranca la app. Se comprobaron los modos de instalación local con y sin configuración de Copilot. El [contenedor](../Dockerfile) y [Compose](../compose.yaml) están preparados para la verificación en GitHub Actions. |
| §7, p. 9 | Métricas de calidad del código | Verificado localmente | **92,98 %** de cobertura de sentencias, por encima del 80 % de la práctica. Radon genera complejidad ciclomática e índice de mantenibilidad bajo `build/`. Las funciones con mayor complejidad observada son `generate` y `trace`. |
| §7, p. 9 | Empaquetado y distribución | Verificado localmente, distribución remota pendiente | El pipeline genera wheel y paquete fuente. Se instaló el wheel y arrancó por HTTP desde su directorio de despliegue. El workflow de distribución conserva `dist/` y `build/` como artefactos. |
| §9, pp. 9–10 | `.tgz` con repositorio, un comando y documentación trazable | Verificado localmente | `./entrega` empaqueta un checkout con historial. `./pipeline --servir` verifica, genera documentación, construye y ejecuta la aplicación. La matriz enlaza cada requisito con OpenSpec, ADR, código y prueba. La presentación y esta auditoría van en el mismo repositorio. |

## Comprobaciones al volver a ejecutar el proyecto

- **Fuentes reales.** Los dos PDF de la práctica se cargaron por la API en un proyecto temporal. Se extrajeron 20.148 caracteres de `PROYECTO_FINAL.pdf` y 55.446 del levantamiento. El sistema detectó la segunda carga con otro nombre como duplicada. Las pruebas incluyen además TXT, Markdown, DOCX y PDF sin capa de texto.
- **Demostración en Chrome.** Se comprobó la vista inicial al 75 %, el hallazgo R7, la ficha con su fuente, la aprobación de los dos artefactos, el 100 % en la matriz y la descarga de aprobados. Se generó también un diseño y se comprobó el ancho de la pantalla en vista móvil.
- **Rendimiento.** En esta máquina, la carga de 10 MiB de TXT tardó aproximadamente 0,048 s y el cálculo de indicadores para 1.000 artefactos aproximadamente 0,0005 s. La comparación completa del 40 % de defectos y del 50 % de tiempo sigue prevista en el [protocolo de evaluación](evaluacion.md).
- **Aislamiento y Copilot.** El contrato simulado verificó que el proveedor recibe entradas del proyecto activo, con exclusión de datos de otro proyecto. Se verificó el arranque del SDK y su instalación en el despliegue limpio con el modo Copilot configurado. No se envió ninguna fuente a un proveedor externo durante esta auditoría.
- **Hermes.** El comando del [puente de Hermes](hermes.md) devolvió la cobertura esperada. La sesión Hermes con modelo real cargó la skill, ejecutó el puente y devolvió los mismos indicadores el 09/12/2026 ([validación](hermes.md#validación-de-la-integración-real)).

## Correcciones aplicadas

1. La instalación limpia selecciona el extra de Copilot cuando se configura su credencial. Docker también instala el extra y Compose transmite la configuración opcional. Se comprobó la rama del pipeline local hasta el arranque y la importación del SDK.
2. La pipeline instala el wheel recién construido mediante una ruta temporal, y la prueba HTTP arranca desde el directorio de despliegue. La selección del wheel se mantiene al cambiar la versión del proyecto.
3. La validación de Gherkin acepta escenarios dentro de una `Regla` en español. Se añadió una prueba de regresión.
4. La matriz generada enlaza con las especificaciones OpenSpec y los archivos de pruebas. El guion indica cómo arrancar con datos de demo nuevos sin modificar los datos existentes.

## Actualización del 9 de diciembre de 2026

Tres ajustes complementan la revisión de artefactos. Las demás comprobaciones de este documento siguen vigentes.

1. **RF-VAL-05.** Al volver a generar no se crean propuestas con el mismo tipo, categoría y texto normalizado que un artefacto existente no rechazado. La validación detecta duplicados en todos los tipos de artefacto.
2. **RF-TRZ-02.** Un actor no origina requisitos. Se comprueba al enlazar y en la forma SHACL de enlaces.
3. **RF-VAL-01.** El patrón «[Cuando/Mientras …,] el sistema deberá <verbo> <objeto>», que ya se exigía a las propuestas generadas, se comprueba también en los requisitos escritos o editados a mano.

`./pipeline` en verde tras el cambio: 30 pruebas aprobadas, 93,37 % de cobertura de sentencias y 8 especificaciones OpenSpec validadas. La demostración del caso Invernadero UC3M no cambia: el informe inicial sigue mostrando solo R7 en REQ-005 y la cobertura pasa del 75 % al 100 % al aprobar ARQ-004 y PRU-004.

## Evidencia para el cierre académico

1. Configurar el acceso a Copilot para el equipo y guardar el resultado de una generación real a partir de una fuente de prueba, desde la propuesta hasta la aprobación y la exportación.
2. Publicar en el repositorio GitHub del equipo, ejecutar el workflow de backlog, registrar los sprints y sus issues, aplicar las reglas de rama acordadas y conservar una ejecución verde de CI con Docker y el artefacto de distribución.
3. Ejecutar el experimento con los tres enfoques y revisión humana para medir defectos y tiempos. Los resultados del caso ficticio aportan evidencia de funcionamiento y trazabilidad para la defensa.

[Presentación PechaKucha de 20 diapositivas](presentacion-proyecto-6.pptx) · [Guion de la presentación](presentacion-pechakucha.md) · [Guion de defensa](defensa.md) · [Proceso de desarrollo](proceso.md)
