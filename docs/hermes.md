# Integración con Hermes Agent

La práctica menciona Hermes por nombre. Esta implementación usa **Nous Hermes Agent**. La skill versionada está en `.hermes/skills/ingenieria-ciclo/SKILL.md` y ejecuta la misma CLI que utiliza la aplicación. La configuración global, autenticación y modelo pertenecen a la instalación de Hermes.

Desde el repositorio, prepara primero el caso de prueba y registra la skill local en Hermes.

```sh
uv sync --locked
uv run --no-sync ingenieria demo
hermes skills trust
hermes skills list
hermes chat -q 'Carga la skill ingenieria-ciclo del proyecto actual y consulta los indicadores de invernadero mediante scripts/hermes-puente. No modifiques ningún dato.'
```

La skill se carga con una instrucción en lenguaje natural: la opción `-s ingenieria-ciclo` devolvió `unknown_skill` en la validación (ver la observación de compatibilidad).

La respuesta esperada en una base precargada es **75 %**, tres cadenas de cuatro. Se puede probar el mismo puente con `./scripts/hermes-puente indicadores invernadero`. `test_hermes_bridge` ejecuta ese comando sobre un contexto de prueba y comprueba su JSON. La prueba interactiva con un modelo de Hermes requiere una instalación configurada.

[Documentación de skills locales de Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills#project-local-skills)

## Validación de la integración real

Fecha: 09/12/2026.

Entorno de validación:

- Sistema operativo: Ubuntu mediante WSL.
- Hermes Agent: v1.0.0.
- Modelo: GPT-6.2 Sol.
- Proveedor: Nous Research.
- Skill: ingenieria-ciclo.

### Ejecución

```sh
hermes skills trust
hermes skills list
hermes chat -q 'Carga la skill ingenieria-ciclo del proyecto actual y consulta los indicadores de invernadero mediante scripts/hermes-puente. No modifiques ningún dato.'
```

### Resultados

| Indicador | Resultado |
|---|---|
| Carga de la skill | Correcta |
| Ejecución del puente | Correcta |
| Necesidades con requisito | 4/4 (100 %) |
| Requisitos con arquitectura | 3/4 (75 %) |
| Requisitos con prueba | 3/4 (75 %) |
| Trazabilidad completa | 3/4 (75 %) |
| Requisito incompleto | REQ-004 |
| Tiempo de respuesta | 14,4 segundos |

La prueba de integración fue satisfactoria. Hermes cargó la skill del proyecto, ejecutó el puente y recuperó correctamente los indicadores del asistente de ingeniería.

### Observación de compatibilidad

Durante la validación, la carga explícita mediante `-s ingenieria-ciclo` devolvió el error `unknown_skill`. La carga de la skill mediante una instrucción en lenguaje natural funcionó correctamente.

La causa del error queda pendiente de determinar.

### Evidencia

![Validación de Hermes Agent](evidencias/hermes-validacion.png)
