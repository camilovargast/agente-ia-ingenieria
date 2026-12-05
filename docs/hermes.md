# Integración con Hermes Agent

La práctica menciona Hermes por nombre. Esta implementación usa **Nous Hermes Agent**. La skill versionada está en `.hermes/skills/ingenieria-ciclo/SKILL.md` y ejecuta la misma CLI que utiliza la aplicación. La configuración global, autenticación y modelo pertenecen a la instalación de Hermes.

Desde el repositorio, prepara primero el caso de prueba y registra la skill local en Hermes.

```sh
uv sync --locked
uv run --no-sync ingenieria demo
hermes skills trust
hermes skills list
hermes chat -s ingenieria-ciclo -q 'Consulta los indicadores de invernadero con el puente del asistente y dime el porcentaje de cadenas completas.'
```

La respuesta esperada en una base precargada es **75 %**, tres cadenas de cuatro. Se puede probar el mismo puente con `./scripts/hermes-puente indicadores invernadero`. `test_hermes_bridge` ejecuta ese comando sobre un contexto de prueba y comprueba su JSON. La prueba interactiva con un modelo de Hermes requiere una instalación configurada.

[Documentación de skills locales de Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills#project-local-skills)
