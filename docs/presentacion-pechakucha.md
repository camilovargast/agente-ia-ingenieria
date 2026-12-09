# Presentación PechaKucha · 10 de diciembre de 2026

Presentación del Proyecto 6 en formato PechaKucha: [20 diapositivas](presentacion-proyecto-6.pptx) de 20 segundos, 6 minutos y 40 segundos en total. Cubre las necesidades de negocio, la arquitectura y la solución, la demostración y las respuestas a las tres preguntas de la asignatura. El [guion de defensa](defensa.md) sigue sirviendo para una demostración en directo fuera de ese tiempo.

## Formato

- Cada diapositiva dura 20 segundos: una transición de fundido de 0,5 s y 19,5 s en pantalla (**Transiciones → Después de: 00:19,50**). La primera diapositiva no tiene transición de entrada y permanece 20 s. En total, 6 minutos y 40 segundos.
- Cada diapositiva lleva una sola idea. El texto que se dice está en las notas del orador y en la tabla de este documento, con unas 40 a 50 palabras por diapositiva.
- La demostración se presenta con capturas del caso Invernadero UC3M, porque una demo en directo no se ajusta a los 20 segundos. Las capturas se tomaron con datos nuevos de la demo y siguen los pasos del [guion de defensa](defensa.md). La diapositiva 12 muestra el selector del motor con Copilot; para generar con Copilot en directo hay que arrancar con `COPILOT_GITHUB_TOKEN`, como explica la [guía de arranque](guia-arranque-equipo.md).
- Conviene ensayar con cronómetro y repartir las diapositivas por bloques entre quienes presenten: contexto (1–5), solución (6–9), demostración (10–16) y preguntas y cierre (17–20).

## Guion

| Diapositiva | Tiempo | Tema | Qué se dice |
| --- | --- | --- | --- |
| 1 | 0:00–0:20 | Portada | Buenas tardes. Somos el grupo 6 y presentamos el asistente de ingeniería para el ciclo de vida del sistema. Su objetivo es pasar de fuentes dispersas a un proyecto base trazable. Veremos el problema, las necesidades, la arquitectura, la demo y nuestra respuesta a las tres preguntas. |
| 2 | 0:20–0:40 | El problema | Al arrancar un proyecto, el ingeniero dedica días a convertir actas, correos, PDF y normativa en los primeros artefactos. Si usa un chat genérico, cada conversación empieza de cero, las respuestas se contradicen entre fases y nadie sabe de dónde salió cada decisión. |
| 3 | 0:40–1:00 | Necesidades del negocio | La propuesta 6 pide cuatro cosas: un contexto persistente por proyecto; soporte en varias fases, desde necesidades hasta verificación y validación; generación de artefactos que el ingeniero revisa y aprueba; y trazabilidad, con exportación hacia las herramientas de desarrollo. |
| 4 | 1:00–1:20 | Hipótesis y metas | Nuestra hipótesis: si el proyecto base sale de un contexto persistente validado con reglas deterministas, lograremos al menos un noventa por ciento de cadenas completas, cuarenta por ciento menos defectos por requisito y la mitad del tiempo, frente a un chat aislado y al trabajo manual. |
| 5 | 1:20–1:40 | La solución: del acta al proyecto base | La solución sigue el ciclo de vida: fuentes, necesidades, requisitos, diseño con verificación y validación, y exportación. En cada paso el asistente propone y el ingeniero decide. Solo lo aprobado alimenta la fase siguiente, y cada artefacto conserva su fuente. |
| 6 | 1:40–2:00 | Arquitectura | La arquitectura tiene un único núcleo de ingeniería. Lo usan la web, la línea de comandos, la API REST documentada con OpenAPI y la skill de Hermes. El núcleo gestiona ingesta, propuestas, validación y trazabilidad sobre un contexto guardado por proyecto, y exporta a formatos estándar. |
| 7 | 2:00–2:20 | Cómo se genera una propuesta | Las propuestas las genera el SDK de GitHub Copilot, que recibe solo las entradas seleccionadas del proyecto activo. Sin conexión, las plantillas locales producen borradores repetibles. En ambos casos se validan el esquema y los identificadores, y decide una persona. |
| 8 | 2:20–2:40 | Estándares que sostienen la calidad | La calidad se apoya en estándares: reglas de redacción de INCOSE, estructura y enlaces con RDF y SHACL, arquitectura y diseño en SysML v2, escenarios Gherkin para verificación y validación, una API descrita con OpenAPI y las especificaciones del propio sistema con OpenSpec. |
| 9 | 2:40–3:00 | Proceso de desarrollo y calidad | Trabajamos con Scrum en cuatro sprints, ramas de funcionalidad y pull requests que enlazan requisito y prueba. Un solo comando, pipeline, verifica, documenta, empaqueta, instala y arranca. Hoy: treinta pruebas, noventa y tres por ciento de cobertura y ocho especificaciones validadas. |
| 10 | 3:00–3:20 | Demo · Invernadero UC3M | Pasamos a la demo con un caso ficticio: el invernadero UC3M. Parte de un acta y diecisiete artefactos. Al abrirlo, tres de cuatro cadenas están completas: setenta y cinco por ciento. Vamos a ver cómo se trabaja con él y cómo cerrar la cadena que falta. |
| 11 | 3:20–3:40 | Demo · Cada artefacto sabe de dónde viene | Cada artefacto guarda su origen. La ficha de REQ-004 muestra la cita del acta de la que procede, su estado de revisión y sus enlaces directos con la necesidad, la arquitectura y la prueba. Así respondemos a la pregunta de dónde salió cada decisión. |
| 12 | 3:40–4:00 | Demo · El asistente acompaña cada fase | En el asistente se elige la fase, las entradas y el motor: aquí, Copilot para detallar el diseño de los requisitos aprobados. La propuesta en SysML v2 queda enlazada con su requisito y pendiente de revisión. Si se vuelve a generar lo mismo, el sistema avisa en lugar de duplicar. |
| 13 | 4:00–4:20 | Demo · La validación encuentra lo que falla | La validación revisa todo el proyecto. En el caso precargado, la regla R7 de INCOSE detecta el término vago «rápido» en el borrador REQ-005 y pide sustituirlo por un valor medible. También se comprueban duplicados, contradicciones, la estructura SHACL y la sintaxis de modelos y escenarios. |
| 14 | 4:20–4:40 | Demo · De 75 % a 100 % de cadenas completas | En trazabilidad, REQ-004 tenía arquitectura y prueba propuestas, pero no aprobadas. Al aprobar ARQ-004 y PRU-004, la cadena se completa y el indicador pasa del setenta y cinco al cien por ciento. Solo cuenta lo que el ingeniero aprobó. |
| 15 | 4:40–5:00 | Demo · Cambio, impacto y entrega | Si cambiamos REQ-004, se guarda la versión anterior y su necesidad, arquitectura y prueba quedan pendientes de revisión: el impacto del cambio es visible. Al final exportamos lo aprobado en un ZIP con Markdown, modelos SysML v2, escenarios Gherkin y la matriz CSV. |
| 16 | 5:00–5:20 | Cómo cubre las necesidades | Así cubrimos las cuatro necesidades: contexto con fuente y versiones, seis fases con propuestas revisables, validación por estándares y trazabilidad medible. Hermes ya se validó con un modelo real. Queda pendiente el experimento comparativo que confirmará las metas de defectos y tiempo. |
| 17 | 5:20–5:40 | Pregunta 1 | Primera pregunta: el rol de los agentes. Serán copilotos en todo el ciclo: extraen necesidades, proponen requisitos, arquitectura y pruebas, y mantienen la trazabilidad. Pero no sustituyen al ingeniero: necesitan contexto persistente, reglas deterministas y aprobación humana. En nuestro asistente, el agente propone y el ingeniero decide. |
| 18 | 5:40–6:00 | Pregunta 2 | Segunda pregunta: Scrum. Si codificar es fácil, el cuello de botella es decidir qué construir y demostrar que es correcto. Scrum prioriza valor con el cliente y coordina personas y agentes: la definición de hecho exige pruebas y trazas, y la revisión valida con los interesados. Estimamos especificar, verificar y validar. |
| 19 | 6:00–6:20 | Pregunta 3 | Tercera pregunta: tres elementos. Contexto trazable, medido con el porcentaje de cadenas completas. Verificación con estándares, medida con defectos por requisito. Y supervisión humana, medida con la tasa de aceptación y el tiempo total con revisión. Siempre comparando con un chat aislado y con el trabajo manual. |
| 20 | 6:20–6:40 | Cierre y preguntas | Gracias por su atención. El código, la documentación y esta presentación están en el repositorio del equipo. Quedamos atentos a sus preguntas. |

## Respuestas a las preguntas de la asignatura

**1. ¿Qué rol tendrán los agentes de IA en el ciclo de vida de la ingeniería de software y sistemas?**

Los agentes serán copilotos del ingeniero en todo el ciclo: extraen necesidades, proponen requisitos, arquitectura y pruebas, y mantienen la trazabilidad. No sustituyen su responsabilidad: su valor depende de trabajar sobre un contexto persistente, con salidas comprobadas por reglas deterministas (INCOSE, SHACL, SysML v2) y aprobadas por una persona. En nuestro asistente, el agente propone y el ingeniero decide.

**2. Si la codificación ya está resuelta, ¿por qué y para qué usar una metodología como Scrum?**

Porque el cuello de botella pasa de escribir código a decidir qué construir y demostrar que es correcto. Scrum sirve para priorizar valor con el cliente, acortar la retroalimentación y coordinar personas y agentes: el sprint acota qué se revisa, la definición de hecho exige pruebas y trazas, y la revisión valida con los interesados. La estimación pasa del esfuerzo de codificar al de especificar, verificar y validar.

**3. ¿Qué tres elementos debe tener un proceso de ingeniería con IA y agentes, y cómo se miden?**

Un proceso de ingeniería con IA y agentes necesita, primero, un contexto persistente y trazable, que se mide con el porcentaje de cadenas necesidad → prueba completas (objetivo de al menos el 90 %); segundo, verificación con estándares, medida con los defectos por requisito según INCOSE y SHACL frente a una referencia; y tercero, supervisión humana, medida con la proporción de propuestas aceptadas, editadas o rechazadas y con el tiempo total, incluida la revisión. Las tres se miden con las mismas fuentes frente a un chat aislado y al trabajo manual, como describe la [evaluación comparativa](evaluacion.md).

## Origen de las cifras

| Cifra | Fuente |
| --- | --- |
| 1 acta, 17 artefactos y 75 % → 100 % de cadenas completas | Caso precargado y [guion de defensa](defensa.md) |
| ≥ 90 %, −40 % y −50 % | Hipótesis 2 del [levantamiento](levantamiento-original.md) y [evaluación comparativa](evaluacion.md) |
| 30 pruebas, 93 % de cobertura y 8 especificaciones OpenSpec | `./pipeline` del 9 de diciembre de 2026, con los PR #7, #8, #11 y #12 integrados |
| Pendientes: carga de la skill de Hermes con `-s` (error `unknown_skill`) y experimento comparativo | Validación de Hermes del 9 de diciembre de 2026 (rama `docs/validacion-hermes`) y [evaluación comparativa](evaluacion.md) |
