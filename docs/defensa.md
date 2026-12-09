# Guion de defensa

Caso ficticio **Invernadero UC3M**. La base precargada contiene un acta y 17 artefactos, con 14 aprobados al inicio. Desde otra terminal, usa un directorio de datos temporal para ensayar el estado inicial sin tocar tus proyectos. Si el puerto 8000 está ocupado, utiliza el 8080.

```sh
INGENIERIA_DATA="$(mktemp -d)" PORT=8080 ./arrancar
```

| Paso | Operación | Resultado observable |
| --- | --- | --- |
| 1 | Abrir Resumen y Fuentes. Consultar el acta. | El contexto muestra la fuente, fecha y evidencia. El indicador inicial es 75 %. |
| 2 | Ir a Validación y ejecutar el informe. | El borrador REQ-005 contiene «rápido» e incumple R7. |
| 3 | Entrar en Trazabilidad y abrir la ficha de REQ-004. | La matriz deja vacías las columnas aún sin aprobados. En la ficha se ven los enlaces a ARQ-004 y PRU-004, ambos propuestos. |
| 4 | Aprobar ARQ-004 y PRU-004 desde Artefactos. | Se completa la última cadena y el indicador sube a 100 %. |
| 5 | Editar REQ-004 y abrir sus versiones y enlaces. | La versión se conserva. NEC-004, ARQ-004 y PRU-004 quedan pendientes de revisión. |
| 6 | En Asistente, elegir la fase «Detallar diseño» o «Preparar validación» en la columna **Fase**. En «Entradas de la fase», dejar marcado solo REQ-004 y generar. | Aparece una nueva propuesta enlazada. La ficha identifica el motor utilizado. |
| 7 | Exportar. Abrir la matriz CSV y el Markdown. | Los aprobados aparecen en el paquete. Los modelos y escenarios tienen archivos propios. |
| 8 | Reiniciar y abrir el mismo proyecto. | Se recuperan fuentes, artefactos, enlaces y versiones. |

Para ensayar la generación de extremo a extremo desde cero, crea un proyecto nuevo, carga `ingenieria/fixtures/acta.md`, analiza las fuentes, aprueba una necesidad y continúa con requisitos, arquitectura y verificación. Para demostrar la generación real, arranca con Copilot configurado y selecciona dicho motor. La prueba de Hermes está en [Integración con Hermes](hermes.md).

En la presentación PechaKucha del 10 de diciembre, la demostración va en las diapositivas 10 a 16 con capturas de estos mismos pasos. Consulta el [guion de la presentación](presentacion-pechakucha.md).
