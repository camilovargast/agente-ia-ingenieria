# Proceso de desarrollo y entrega

## Flujo de trabajo

El backlog de [historias y tareas](backlog.csv) usa cuatro sprints. Cada sprint tiene un objetivo, requisitos vinculados y criterios de aceptación. Durante la revisión semanal se registra el resultado de cada criterio en el issue y se actualiza la traza a prueba o demo.

La rama `main` contiene la versión entregable y `develop` integra cambios. El equipo trabaja en ramas `feature/p6-XX-descripcion` o `fix/p6-XX-descripcion` desde `develop`. Los PR enlazan el issue, el requisito y la prueba o decisión de arquitectura. Para un repositorio remoto, el flujo propuesto exige el check `verificar` y una revisión en `main` y `develop`. GitHub Actions ejecuta CI en ambas ramas y en sus PR.

El workflow manual **Publicar backlog y sprints** materializa el CSV como issues, etiquetas e hitos en el repositorio remoto. La ejecución requiere un repositorio GitHub del equipo y su token de Actions con escritura en issues. La versión de entrega local incluye el backlog y la configuración de ambos workflows.

## Pipeline

1. Sincronizar las dependencias con `uv.lock`, correr Ruff, pruebas unitarias y de API y comprobar cobertura con el umbral del 80 %.
2. Generar documentación de requisitos y OpenAPI. Validar las especificaciones versionadas con OpenSpec. Calcular complejidad ciclomática e índice de mantenibilidad con Radon.
3. Construir un wheel y un paquete fuente, instalar el wheel en un entorno limpio y verificar la aplicación por HTTP.
4. En GitHub Actions se construye y comprueba, además, el despliegue Docker. Se conserva `dist/` y `build/` como artefacto descargable. La entrega `.tgz` contiene el árbol versionado y el historial de Git.

La calificación, defensa de la semana 14 y evaluación 360° corresponden al equipo y al profesorado. La matriz técnica documenta pruebas reproducibles para la defensa.
