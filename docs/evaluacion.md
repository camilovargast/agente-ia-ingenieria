# Evaluación comparativa

## Hipótesis y protocolo

El levantamiento propone un mínimo del 90 % de cadenas completas, un 40 % de reducción de defectos medios por requisito y un 50 % de reducción del tiempo de preparación. El RNF-CAL-01 compara con el mismo LLM en un chat aislado. La prueba experimental añade el trabajo manual como segundo referente para contrastar la hipótesis de tiempo.

1. Congelar el conjunto de fuentes del caso de referencia y su SHA-256. Entregar las mismas fuentes a los tres brazos. Registrar modelo y versión en asistente y chat. Usar una sesión vacía para el chat, con petición equivalente y los textos adjuntos.
2. Elaborar el proyecto base con el asistente y revisión humana, con el chat aislado y con elaboración manual. Cronometrar generación, revisión y corrección hasta el mismo criterio de aceptación. Contabilizar el tiempo de la persona en cada operación.
3. Conservar requisitos, modelos, pruebas, matriz, tiempos y observaciones. Aplicar las cinco reglas léxicas del prototipo a todos los requisitos. Pedir a un revisor que cuente los defectos adicionales de precisión, completitud o coherencia, con evidencia por cada observación. Deduplicar los defectos ya detectados por las reglas léxicas.
4. Ejecutar el script de evaluación. Si la referencia tiene cero defectos, la reducción relativa queda indeterminada. Se recomienda registrar los resultados por proyecto para poder repetir el experimento.

## Formato de mediciones

`mediciones.json` contiene tres claves `asistente`, `chat` y `manual`. Cada objeto tiene `sha256_fuentes` (lista de huellas), `tiempo_s` (`generacion`, `revision`, `correccion`), y `requisitos` (lista de objetos con `texto` y `defectos_experto`). Los brazos `asistente` y `chat` incluyen el mismo `modelo`. Los segundos de generación manual corresponden a la elaboración inicial.

```sh
uv run --locked python scripts/evaluar.py mediciones.json data/invernadero/context.json
```

## Evidencia reproducida en la demostración local

- Cobertura precargada del caso Invernadero UC3M. Tres de cuatro cadenas completas. Tras aprobar ARQ-004 y PRU-004, cuatro de cuatro cadenas completas y 100 % de cobertura. `test_full_generation_flow` reproduce 100 % construyendo sus artefactos desde una fuente.
- Detección determinista de cinco contradicciones de referencia entre pares aprobados. Prueba `test_five_seeded_contradictions_and_duplicate`.
- Clasificación de diez requisitos sintéticos revisados mediante R7, R9, R16, R19 y R26. Prueba `test_incose_ten_reference_requirements`.
- Carga de 10 MiB de TXT en ≤ 30 s y cálculo de indicadores para 1.000 artefactos en ≤ 2 s. En la ejecución local de referencia se midieron 0,044 s para el TXT y 0,0006 s para los indicadores. Prueba `test_performance_thresholds`.
- La mejora comparativa del 40 % en defectos y del 50 % en tiempo queda pendiente de ejecutar con las mismas fuentes, el mismo LLM y revisión humana.
