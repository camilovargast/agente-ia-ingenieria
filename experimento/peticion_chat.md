# Petición equivalente para el brazo de chat aislado

Usar una sesión nueva y vacía del mismo modelo y versión que el asistente, adjuntando exactamente los mismos archivos de fuentes. Pegar este texto sin cambios y registrar el modelo con `--modelo`.

> Actúa como ingeniero de sistemas. A partir únicamente de los documentos adjuntos, elabora el proyecto base de este sistema:
>
> 1. Necesidades de las partes interesadas, cada una con su origen en las fuentes.
> 2. Requisitos con el patrón «El sistema deberá …», verificables, singulares y sin ambigüedades.
> 3. Elementos de arquitectura en SysML v2 que satisfagan los requisitos.
> 4. Pruebas de verificación en Gherkin para cada requisito.
> 5. Una matriz de trazabilidad necesidad → requisito → arquitectura → prueba.
>
> No inventes información que no esté en las fuentes; si falta algo, indícalo.

Las correcciones posteriores se hacen en la misma conversación y su tiempo se cronometra en las fases `revision` y `correccion`. Al terminar, copiar los requisitos finales a un archivo de texto, uno por línea, para `scripts/experimento.py requisitos chat`.
