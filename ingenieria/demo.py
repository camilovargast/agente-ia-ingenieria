from pathlib import Path

from . import artifacts
from .domain import ArtifactInput, Decision, ProjectInput
from .sources import extract

PROOF = (
    (
        "Medición de humedad",
        "Registrar la humedad de cada sector del invernadero cada 60 s.",
        "Muestreo de humedad",
        "Cuando el reloj alcance el minuto de muestreo, el sistema deberá registrar la humedad de cada sector.",
        "Adquisición de sensores",
        "Adquisicion",
        "un sector con sensor activo y el reloj en 09:00",
        "avanza el reloj hasta las 09:01",
        "el historial muestra una medición del sector a las 09:01",
    ),
    (
        "Control del riego",
        "Interrumpir el riego de un sector al alcanzar el 75 % de humedad.",
        "Corte al 75 % de humedad",
        "Cuando la humedad del sector alcance el 75 %, el sistema deberá cerrar la válvula de ese sector.",
        "Control de válvulas",
        "ControlValvulas",
        "una válvula abierta en el sector norte",
        "el sensor reporta una humedad del 75 %",
        "la válvula del sector norte queda cerrada",
    ),
    (
        "Aviso de nivel bajo",
        "Avisar a la operadora cuando el depósito baje del 15 %.",
        "Alerta de reserva",
        "Cuando el depósito baje del 15 %, el sistema deberá mostrar una alerta a la operadora.",
        "Servicio de alertas",
        "Alertas",
        "que la operadora tiene abierto el panel",
        "el depósito reporta un nivel del 14 %",
        "el panel muestra la alerta de reserva",
    ),
    (
        "Historial de riego",
        "Mantener un historial de riego consultable durante 30 días.",
        "Retención del historial",
        "El sistema deberá conservar cada evento de riego durante 30 días.",
        "Persistencia de eventos",
        "Historial",
        "un evento registrado el 1 de noviembre",
        "la operadora consulta el historial el 30 de noviembre",
        "el panel muestra el evento del 1 de noviembre",
    ),
)


def seed(store):
    project = next((p for p in store.projects() if p["id"] == "invernadero"), None)
    if project:
        return project
    project = store.create(
        ProjectInput(
            name="Invernadero UC3M",
            description=("Sistema de supervisión y control de riego para un invernadero docente."),
        ),
        "invernadero",
    )
    document = Path(__file__).parent / "fixtures" / "acta.md"
    source_id = extract(store, project["id"], document.name, document.read_bytes())["id"]
    with store.write(project["id"]) as context:
        for index, (
            need,
            action,
            requirement,
            text,
            architecture,
            component,
            given,
            when,
            then,
        ) in enumerate(PROOF):
            recorded = []
            for kind, title, body in (
                ("Necesidad", need, action),
                ("Requisito", requirement, text),
                (
                    "Arquitectura",
                    architecture,
                    f"package Riego_{index + 1} {{\n  part def {component};\n}}",
                ),
                (
                    "Prueba",
                    f"Comprobar {requirement.lower()}",
                    f"# language: es\nCaracterística: {need}\n  Escenario: {requirement}\n    Dado {given}\n    Cuando {when}\n    Entonces {then}",
                ),
            ):
                artifact = artifacts.add(
                    context,
                    ArtifactInput(kind=kind, title=title, text=body, source_id=source_id),
                    evidence=f"Necesidad: {action}",
                )
                recorded.append(artifact["id"])
                if index != 3 or kind in {"Necesidad", "Requisito"}:
                    artifacts.decide(context, artifact["id"], Decision(status="Aprobado"))
            need_id, requirement_id, architecture_id, test_id = recorded
            for origin, target in [
                (need_id, requirement_id),
                (requirement_id, architecture_id),
                (requirement_id, test_id),
            ]:
                artifacts.link(context, origin, target)
        artifacts.add(
            context,
            ArtifactInput(
                kind="Requisito",
                title="Borrador de notificaciones",
                text="El sistema deberá notificar rápido a la operadora.",
                source_id=source_id,
            ),
        )
    return project
