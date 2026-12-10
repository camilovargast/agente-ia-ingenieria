# Operación y calidad

## Purpose

Especificación derivada del levantamiento v2 del equipo 6.

## Requirements

### Requirement: RNF-PRI-01
**SHALL** El contexto se almacenará solo en el directorio local del proyecto.

#### Scenario: Verificación de RNF-PRI-01
- **WHEN** se aplica el caso de aceptación de RNF-PRI-01
- **THEN** Se verifica la separación de instantáneas y de datos temporales del adaptador.

### Requirement: RNF-PRI-02
**SHALL** El modelo recibirá únicamente contexto del proyecto activo.

#### Scenario: Verificación de RNF-PRI-02
- **WHEN** se aplica el caso de aceptación de RNF-PRI-02
- **THEN** La captura del intercambio excluye el nombre y texto del otro proyecto.

### Requirement: RNF-REN-01
**SHALL** La carga y extracción de una fuente de hasta 10 MB terminará en un máximo de 30 s.

#### Scenario: Verificación de RNF-REN-01
- **WHEN** se aplica el caso de aceptación de RNF-REN-01
- **THEN** Un TXT de 10 MiB queda registrado en menos de 30 s.

### Requirement: RNF-REN-02
**SHALL** Los indicadores de 1000 elementos se calcularán en un máximo de 2 s.

#### Scenario: Verificación de RNF-REN-02
- **WHEN** se aplica el caso de aceptación de RNF-REN-02
- **THEN** El cálculo del caso sintético termina en menos de 2 s.

### Requirement: RNF-USA-01
**SHALL** Cada operación de cargar, consultar, enlazar, validar y exportar se podrá ejecutar con un comando.

#### Scenario: Verificación de RNF-USA-01
- **WHEN** se aplica el caso de aceptación de RNF-USA-01
- **THEN** Las cinco operaciones se ejecutan mediante la CLI.

### Requirement: RNF-CAL-01
**SHALL** Los requisitos generados tendrán al menos un 40 % menos de defectos que con el mismo modelo en chat aislado.

#### Scenario: Verificación de RNF-CAL-01
- **WHEN** se aplica el caso de aceptación de RNF-CAL-01
- **THEN** El experimento compara defectos medios por requisito con las mismas fuentes y mismo modelo.

### Requirement: RNF-CAL-02
**SHALL** El proyecto base generado alcanzará al menos un 90 % de cadenas completas.

#### Scenario: Verificación de RNF-CAL-02
- **WHEN** se aplica el caso de aceptación de RNF-CAL-02
- **THEN** Se genera, revisa y aprueba un proyecto de referencia y se calcula su cobertura.

### Requirement: RNF-MNT-01
**SHALL** Las pruebas automatizadas cubrirán al menos un 80 % de sentencias.

#### Scenario: Verificación de RNF-MNT-01
- **WHEN** se aplica el caso de aceptación de RNF-MNT-01
- **THEN** El informe de pytest-cov supera el umbral en la pipeline.
