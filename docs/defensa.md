# Guion de defensa

Caso ficticio **Invernadero UC3M**. La base precargada contiene un acta y 17 artefactos, con 14 aprobados al inicio.

| Paso | Operación | Resultado observable |
| --- | --- | --- |
| 1 | Abrir Resumen y Fuentes. Consultar el acta. | El contexto muestra la fuente, fecha y evidencia. El indicador inicial es 75 %. |
| 2 | Ir a Validación y ejecutar el informe. | El borrador REQ-005 contiene «rápido» e incumple R7. |
| 3 | Entrar en Trazabilidad y abrir la última fila, REQ-004. | Los enlaces a ARQ-004 y PRU-004 existen. Ambos figuran como propuestos. |
| 4 | Aprobar ARQ-004 y PRU-004 desde Artefactos. | Se completa la última cadena y el indicador sube a 100 %. |
| 5 | Editar REQ-004 y abrir sus versiones y enlaces. | La versión se conserva. NEC-004, ARQ-004 y PRU-004 quedan pendientes de revisión. |
| 6 | En Asistente, seleccionar REQ-004 para generar diseño o validación. | Aparece una nueva propuesta enlazada. La ficha identifica el motor utilizado. |
| 7 | Exportar. Abrir la matriz CSV y el Markdown. | Los aprobados aparecen en el paquete. Los modelos y escenarios tienen archivos propios. |
| 8 | Reiniciar y abrir el mismo proyecto. | Se recuperan fuentes, artefactos, enlaces y versiones. |

Para ensayar la generación de extremo a extremo desde cero, crea un proyecto nuevo, carga `ingenieria/fixtures/acta.md`, analiza las fuentes, aprueba una necesidad y continúa con requisitos, arquitectura y verificación. Para demostrar la generación real, arranca con Copilot configurado y selecciona dicho motor. La prueba de Hermes está en [Integración con Hermes](hermes.md).
