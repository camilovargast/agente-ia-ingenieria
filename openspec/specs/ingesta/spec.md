# Ingesta de fuentes

## Purpose

Especificación derivada del levantamiento v2 del equipo 6.

## Requirements

### Requirement: RF-ING-01
**SHALL** Se registrará una fuente del proyecto cuando se cargue un PDF, TXT, MD o DOCX.

#### Scenario: Verificación de RF-ING-01
- **WHEN** se aplica el caso de aceptación de RF-ING-01
- **THEN** Un archivo de cada formato queda registrado con identificador, nombre y fecha.

### Requirement: RF-ING-02
**SHALL** Se rechazarán otros formatos indicando cuáles se admiten.

#### Scenario: Verificación de RF-ING-02
- **WHEN** se aplica el caso de aceptación de RF-ING-02
- **THEN** Un XLSX se rechaza con un mensaje que enumera los cuatro formatos.

### Requirement: RF-ING-03
**SHALL** El texto extraído de una fuente se almacenará en el contexto del proyecto.

#### Scenario: Verificación de RF-ING-03
- **WHEN** se aplica el caso de aceptación de RF-ING-03
- **THEN** Se recupera la frase original de cada uno de los cuatro formatos.

### Requirement: RF-ING-04
**SHALL** Una fuente de la que se extraigan cero caracteres se marcará «Sin texto extraíble».

#### Scenario: Verificación de RF-ING-04
- **WHEN** se aplica el caso de aceptación de RF-ING-04
- **THEN** Un PDF sin capa de texto conserva ese estado.

### Requirement: RF-ING-05
**SHALL** Se rechazará el contenido duplicado según la huella SHA-256.

#### Scenario: Verificación de RF-ING-05
- **WHEN** se aplica el caso de aceptación de RF-ING-05
- **THEN** La segunda carga con el mismo contenido se rechaza aunque cambie el nombre.

### Requirement: RF-ING-06
**SHALL** Se propondrán candidatos a necesidad, restricción y actor con su referencia a la fuente.

#### Scenario: Verificación de RF-ING-06
- **WHEN** se aplica el caso de aceptación de RF-ING-06
- **THEN** Cada candidato del acta de referencia cita literalmente su fuente y queda propuesto.
