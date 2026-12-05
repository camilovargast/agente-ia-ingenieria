# Integración

## Purpose

Especificación derivada del levantamiento v2 del equipo 6.

## Requirements

### Requirement: RF-INT-01
**SHALL** El sistema se podrá ejecutar como agente en la plataforma Hermes.

#### Scenario: Verificación de RF-INT-01
- **WHEN** se aplica el caso de aceptación de RF-INT-01
- **THEN** Hermes descubre la skill y devuelve los indicadores de Invernadero UC3M.

### Requirement: RF-INT-02
**SHALL** Se exportarán los artefactos aprobados a un Markdown por tipo.

#### Scenario: Verificación de RF-INT-02
- **WHEN** se aplica el caso de aceptación de RF-INT-02
- **THEN** El paquete contiene cuatro Markdown con solo los aprobados.

### Requirement: RF-INT-03
**SHALL** Se exportará la matriz de trazabilidad a CSV.

#### Scenario: Verificación de RF-INT-03
- **WHEN** se aplica el caso de aceptación de RF-INT-03
- **THEN** El CSV tiene una fila por requisito aprobado con necesidades, arquitecturas y pruebas.
