# Trazabilidad

## Purpose

Especificación derivada del levantamiento v2 del equipo 6.

## Requirements

### Requirement: RF-TRZ-01
**SHALL** Se podrán crear enlaces Necesidad→Requisito, Requisito→Arquitectura y Requisito→Prueba.

#### Scenario: Verificación de RF-TRZ-01
- **WHEN** se aplica el caso de aceptación de RF-TRZ-01
- **THEN** Se crean los tres tipos permitidos entre artefactos existentes.

### Requirement: RF-TRZ-02
**SHALL** Se rechazarán los enlaces fuera de los tipos autorizados, con extremos inexistentes o que partan de un actor.

#### Scenario: Verificación de RF-TRZ-02
- **WHEN** se aplica el caso de aceptación de RF-TRZ-02
- **THEN** Prueba→Necesidad, un destino inexistente y Actor→Requisito se rechazan.

### Requirement: RF-TRZ-03
**SHALL** Se medirán necesidades con requisito, requisitos con arquitectura, requisitos con prueba y cadenas completas.

#### Scenario: Verificación de RF-TRZ-03
- **WHEN** se aplica el caso de aceptación de RF-TRZ-03
- **THEN** El caso de referencia da 100 %, 75 %, 75 % y 75 % al inicio.

### Requirement: RF-TRZ-04
**SHALL** Editar un elemento marcará «Pendiente de revisión» a sus vecinos directos.

#### Scenario: Verificación de RF-TRZ-04
- **WHEN** se aplica el caso de aceptación de RF-TRZ-04
- **THEN** Editar un requisito marca su necesidad, su arquitectura y su prueba.
