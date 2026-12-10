# Aprobación humana

## Purpose

Especificación derivada del levantamiento v2 del equipo 6.

## Requirements

### Requirement: RF-APR-01
**SHALL** Se podrá cambiar un artefacto propuesto a «Aprobado» o «Rechazado».

#### Scenario: Verificación de RF-APR-01
- **WHEN** se aplica el caso de aceptación de RF-APR-01
- **THEN** Se verifican ambos cambios y se rechaza cualquier otro estado de destino.

### Requirement: RF-APR-02
**SHALL** Indicadores y exportaciones incluirán únicamente artefactos aprobados.

#### Scenario: Verificación de RF-APR-02
- **WHEN** se aplica el caso de aceptación de RF-APR-02
- **THEN** El borrador REQ-005 queda fuera de las exportaciones y del denominador.
