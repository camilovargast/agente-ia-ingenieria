# Validación

## Purpose

Especificación derivada del levantamiento v2 del equipo 6.

## Requirements

### Requirement: RF-VAL-01
**SHALL** Se evaluará el texto de cada requisito mediante R7, R9, R16, R19 y R26 de INCOSE GtWR v4 y el patrón de la guía de estilo.

#### Scenario: Verificación de RF-VAL-01
- **WHEN** se aplica el caso de aceptación de RF-VAL-01
- **THEN** Diez textos con clasificación conocida producen los resultados esperados y un requisito sin «el sistema deberá» se señala.

### Requirement: RF-VAL-02
**SHALL** Cada incumplimiento léxico mostrará la regla y el fragmento correspondiente.

#### Scenario: Verificación de RF-VAL-02
- **WHEN** se aplica el caso de aceptación de RF-VAL-02
- **THEN** «El sistema debe responder rápido» produce R7 y el fragmento «rápido».

### Requirement: RF-VAL-03
**SHALL** Se validará la estructura del contexto mediante formas SHACL.

#### Scenario: Verificación de RF-VAL-03
- **WHEN** se aplica el caso de aceptación de RF-VAL-03
- **THEN** Un requisito sin texto o sin origen produce una violación SHACL.

### Requirement: RF-VAL-04
**SHALL** Cada violación SHACL mostrará el elemento y la restricción incumplida.

#### Scenario: Verificación de RF-VAL-04
- **WHEN** se aplica el caso de aceptación de RF-VAL-04
- **THEN** El informe identifica el artefacto y la propiedad afectada.

### Requirement: RF-VAL-05
**SHALL** Se marcarán como duplicados los artefactos del mismo tipo con igual texto normalizado y no se volverán a proponer.

#### Scenario: Verificación de RF-VAL-05
- **WHEN** se aplica el caso de aceptación de RF-VAL-05
- **THEN** Variaciones de mayúsculas y puntuación se agrupan como duplicados; una segunda generación sobre la misma entrada no crea copias.

### Requirement: RF-VAL-06
**SHALL** Se señalarán pares contradictorios de artefactos aprobados con su motivo.

#### Scenario: Verificación de RF-VAL-06
- **WHEN** se aplica el caso de aceptación de RF-VAL-06
- **THEN** Se detectan al menos cuatro de cinco contradicciones sembradas.
