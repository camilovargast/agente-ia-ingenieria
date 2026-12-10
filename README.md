# Asistente de ingeniería para el ciclo de vida del sistema

Proyecto 6 del Máster en Ciencia y Tecnología Informática, Digitalización de Ingeniería de Sistemas Complejos, UC3M. El asistente transforma fuentes en un contexto persistente y permite generar, revisar, trazar y exportar artefactos de ingeniería.

El [planteamiento original](docs/levantamiento-original.md) recoge las hipótesis y los objetivos iniciales del equipo.

## Arranque rápido

Para compartir el proyecto con el equipo, consulta la [guía de instalación, uso y configuración de Copilot](docs/guia-arranque-equipo.md).

Desde el directorio del repositorio, con [uv](https://docs.astral.sh/uv/getting-started/installation/) instalado:

```sh
./arrancar
```

Abre [http://127.0.0.1:8000](http://127.0.0.1:8000). El caso ficticio **Invernadero UC3M** se crea la primera vez. Las plantillas locales funcionan sin cuenta ni clave. El primer arranque descarga las dependencias. Los datos se guardan en `data/<proyecto>/`. Para iniciar sin precargar el caso usa `./arrancar --sin-demo`. Para usar otro puerto, ejecuta `PORT=8080 ./arrancar`.

Con Docker Compose instalado también se puede ejecutar `docker compose up --build --wait`.

## Qué se puede demostrar

- Cargar PDF con texto, TXT, Markdown y DOCX. La ingesta registra procedencia y huella. Los PDF sin capa de texto se identifican como tales.
- Generar candidatos a necesidades, restricciones y actores. Continuar con requisitos, arquitectura y diseño en SysML v2, y verificación y validación en Gherkin.
- Aprobar, rechazar, editar y consultar versiones. Revisar reglas INCOSE, validación estructural SHACL, duplicados, contradicciones y sintaxis.
- Navegar por la matriz necesidad → requisito → arquitectura y prueba. Ver el impacto directo de cambios y exportar Markdown, CSV, modelos y escenarios.

Consulta la [presentación PechaKucha de 20 diapositivas](docs/presentacion-proyecto-6.pptx), con su [guion y las respuestas a las preguntas de la asignatura](docs/presentacion-pechakucha.md), y el [guion de defensa](docs/defensa.md) para la demostración en directo. La prueba corta consiste en aprobar `ARQ-004` y `PRU-004`, lo que lleva el indicador inicial de cadenas completas del 75 % al 100 %.

## Generación con IA y Hermes

El motor de IA usa el SDK de GitHub Copilot. La dependencia actual se distribuye como `microsoft-copilot-sdk` y se importa como `copilot`. En una terminal donde `COPILOT_GITHUB_TOKEN` contenga una credencial autorizada de Copilot, ejecuta `./arrancar` y selecciona **Copilot · IA generativa** en el Asistente o al revisar contradicciones. `COPILOT_MODEL` permite fijar un modelo ofrecido por la cuenta. Usa fuentes de prueba cuando el proveedor sea externo. Cada propuesta se valida y queda pendiente de una decisión humana. La primera llamada puede descargar el runtime oficial.

La integración local de [Hermes Agent](docs/hermes.md) incluye una skill y un puente que consulta y genera artefactos desde la CLI del repositorio. La sesión Hermes requiere su runtime y un modelo configurado, y se validó con un modelo real el 09/12/2026 (ver la [validación](docs/hermes.md#validación-de-la-integración-real)). [SDK de GitHub Copilot](https://github.com/github/copilot-sdk)

## CLI y API

```sh
uv run --locked ingenieria demo
uv run --locked ingenieria cargar invernadero ./ingenieria/fixtures/acta.md
uv run --locked ingenieria consultar invernadero --tipo Requisito
uv run --locked ingenieria enlazar invernadero NEC-001 REQ-002
uv run --locked ingenieria validar invernadero
uv run --locked ingenieria exportar invernadero
```

El acta incluida ya forma parte del caso precargado. El comando de carga sobre ese caso muestra el rechazo de duplicados. Para probar una carga nueva utiliza un archivo propio o crea otro proyecto con `ingenieria crear "Mi proyecto"` y usa el ID devuelto. Las rutas `/docs` y `/openapi.json` describen la API.

## Verificación y entrega

Con `uv`, Node.js 22+ y npm, un comando comprueba especificaciones OpenSpec, formato, pruebas y cobertura, genera documentación, construye el paquete, lo instala y verifica el despliegue local. No requiere Hermes ni Copilot: las pruebas y la prueba de humo usan el motor `demo`, local y determinista, sin credenciales.

```sh
./pipeline
```

`./pipeline --servir` deja en ejecución la instalación construida. Los informes aparecen en `build/`, y el wheel y código fuente en `dist/`. `./entrega GRUPO_6-35-58` genera `dist/GRUPO_6-35-58.tgz` desde un repositorio limpio, con todo el historial local. El flujo de GitHub Actions está configurado para repetir la verificación y comprobar el contenedor. Consulta la [auditoría de la consigna](docs/auditoria-proyecto-final.md) para ver la evidencia disponible y los pasos de validación remota.

| Documento | Contenido |
| --- | --- |
| [Matriz de requisitos](docs/trazabilidad.md) | 38 requisitos v2 con componentes, decisiones, criterios de verificación y evidencia |
| [Arquitectura y diseño](docs/diseno.md) | Componentes, modelo del contexto, estándares y ADR |
| [Proceso](docs/proceso.md) | Sprints, backlog, ramas y CI/CD |
| [Evaluación](docs/evaluacion.md) | Protocolo para medir la mejora de calidad y tiempo, y evidencia reproducida |
| [Auditoría de la consigna](docs/auditoria-proyecto-final.md) | Resultado criterio por criterio y evidencia pendiente |

La hipótesis del 40 % de reducción de defectos y la comparación de tiempos se verifican con el experimento descrito en la evaluación. La cobertura de trazabilidad y los umbrales de rendimiento tienen casos automáticos. La consigna y el levantamiento corresponden a `PROYECTO_FINAL.pdf` (§4–9 y propuesta 6) y `PRACTICA_T1_CONSOLIDADO_GRUPO_6-35-58.pdf` (§3.6).
