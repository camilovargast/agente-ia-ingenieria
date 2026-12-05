# Contexto persistente

## Purpose

Especificación derivada del levantamiento v2 del equipo 6.

## Requirements

### Requirement: RF-CTX-01
**SHALL** El contexto se conservará entre sesiones.

#### Scenario: Verificación de RF-CTX-01
- **WHEN** se aplica el caso de aceptación de RF-CTX-01
- **THEN** Al volver a abrir se recuperan fuentes, artefactos y enlaces.

### Requirement: RF-CTX-02
**SHALL** Cada artefacto tendrá tipo Necesidad, Requisito, Arquitectura o Prueba.

#### Scenario: Verificación de RF-CTX-02
- **WHEN** se aplica el caso de aceptación de RF-CTX-02
- **THEN** Se rechaza un tipo fuera del catálogo.

### Requirement: RF-CTX-03
**SHALL** Cada artefacto tendrá origen de tipo fuente o ingeniero.

#### Scenario: Verificación de RF-CTX-03
- **WHEN** se aplica el caso de aceptación de RF-CTX-03
- **THEN** Se registra el identificador de fuente o el nombre del ingeniero.

### Requirement: RF-CTX-04
**SHALL** Se conservará la versión anterior con fecha y hora al modificar un artefacto.

#### Scenario: Verificación de RF-CTX-04
- **WHEN** se aplica el caso de aceptación de RF-CTX-04
- **THEN** Dos cambios consecutivos conservan dos versiones fechadas.

### Requirement: RF-CTX-05
**SHALL** Se podrán consultar los elementos filtrados por tipo.

#### Scenario: Verificación de RF-CTX-05
- **WHEN** se aplica el caso de aceptación de RF-CTX-05
- **THEN** Un filtro por Requisito devuelve solo requisitos.
