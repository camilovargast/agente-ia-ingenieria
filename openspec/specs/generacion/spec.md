# Generación de artefactos

## Purpose

Especificación derivada del levantamiento v2 del equipo 6.

## Requirements

### Requirement: RF-GEN-01
**SHALL** Se propondrán requisitos con el patrón de estilo para las necesidades aprobadas.

#### Scenario: Verificación de RF-GEN-01
- **WHEN** se aplica el caso de aceptación de RF-GEN-01
- **THEN** Cada necesidad aprobada seleccionada produce un requisito con «El sistema deberá».

### Requirement: RF-GEN-02
**SHALL** Se generará al menos un escenario de aceptación Gherkin para cada requisito aprobado.

#### Scenario: Verificación de RF-GEN-02
- **WHEN** se aplica el caso de aceptación de RF-GEN-02
- **THEN** El escenario se enlaza al requisito y contiene Dado, Cuando y Entonces en un Gherkin válido.

### Requirement: RF-GEN-03
**SHALL** Se propondrá arquitectura en notación textual SysML v2 a partir de requisitos aprobados.

#### Scenario: Verificación de RF-GEN-03
- **WHEN** se aplica el caso de aceptación de RF-GEN-03
- **THEN** El modelo generado se puede analizar sin errores sintácticos.

### Requirement: RF-GEN-04
**SHALL** Cada artefacto generado empezará en estado «Propuesto».

#### Scenario: Verificación de RF-GEN-04
- **WHEN** se aplica el caso de aceptación de RF-GEN-04
- **THEN** Las propuestas de cada fase empiezan en ese estado.
