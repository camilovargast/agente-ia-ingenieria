import argparse
import json
from pathlib import Path

from pydantic import ValidationError
from uvicorn import run

from . import artifacts, assistant, sources, trace, validation
from .api import create_app
from .demo import seed
from .domain import (
    KINDS,
    ArtifactContent,
    ArtifactInput,
    Decision,
    GenerateInput,
    Problem,
    ProjectInput,
    ReviewInput,
)
from .store import local_store, metadata


def parser():
    cli = argparse.ArgumentParser(
        prog="ingenieria", description="Asistente de ingeniería para el ciclo de vida"
    )
    actions = cli.add_subparsers(dest="action", required=True)

    def project_command(name, help_text):
        command = actions.add_parser(name, help=help_text)
        command.add_argument("proyecto")
        return command

    serve = actions.add_parser("servir", help="Arranca la interfaz web")
    serve.add_argument("--port", type=int, default=8000)
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--sin-demo", action="store_true")
    actions.add_parser("demo", help="Carga Invernadero UC3M")
    actions.add_parser("proyectos", help="Lista proyectos e identificadores")
    create = actions.add_parser("crear", help="Crea un proyecto")
    create.add_argument("nombre")
    create.add_argument("--descripcion", default="")
    create.add_argument("--ingeniero", default="Equipo 6")
    detail = project_command("consultar", "Consulta el contexto con un filtro opcional")
    detail.add_argument("--tipo", choices=KINDS)
    detail.add_argument("--fuente")
    load = project_command("cargar", "Registra una fuente")
    load.add_argument("archivo", type=Path)
    add = project_command("artefacto", "Crea un artefacto propuesto")
    add.add_argument("tipo", choices=KINDS)
    add.add_argument("titulo")
    add.add_argument("texto")
    add.add_argument("--fuente")
    edit = project_command("editar", "Edita un artefacto y guarda su versión anterior")
    edit.add_argument("id")
    edit.add_argument("titulo")
    edit.add_argument("texto")
    decide = project_command("decidir", "Aprueba o rechaza una propuesta")
    decide.add_argument("id")
    decide.add_argument("estado", choices=["Aprobado", "Rechazado"])
    link = project_command("enlazar", "Crea un enlace entre dos artefactos")
    link.add_argument("origen")
    link.add_argument("destino")
    gen = project_command("generar", "Genera propuestas por fase")
    gen.add_argument("fase", choices=assistant.STAGES)
    gen.add_argument("--id", action="append", default=[])
    review = project_command("revisar", "Revisa contradicciones")
    for subparser in (gen, review):
        subparser.add_argument("--proveedor", choices=["demo", "copilot"], default="demo")
    export = project_command("exportar", "Exporta los aprobados y la matriz")
    export.add_argument("directorio", type=Path, nargs="?")
    project_command("validar", "Ejecuta SHACL, INCOSE, consistencia y sintaxis")
    project_command("indicadores", "Calcula los indicadores de trazabilidad")
    return cli


def consult(context, args):
    if args.fuente:
        if args.fuente not in context["sources"]:
            raise Problem("La fuente no existe en el proyecto activo.", 404)
        return context["sources"][args.fuente]
    return {
        **metadata(context),
        "sources": [sources.summary(s) for s in context["sources"].values()],
        "artifacts": [
            a for a in context["artifacts"].values() if not args.tipo or a["kind"] == args.tipo
        ],
        "links": context["links"],
    }


def write_artifact(context, args):
    if args.action == "artefacto":
        return artifacts.add(
            context,
            ArtifactInput(kind=args.tipo, title=args.titulo, text=args.texto, source_id=args.fuente),
        )
    if args.action == "editar":
        return artifacts.change(context, args.id, ArtifactContent(title=args.titulo, text=args.texto))
    if args.action == "decidir":
        return artifacts.decide(context, args.id, Decision(status=args.estado))
    return artifacts.link(context, args.origen, args.destino)


def export_to(store, context, args):
    directory = args.directorio or (store.path(args.proyecto) / "exportacion")
    for name, content in trace.export(context).items():
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return {"directorio": str(directory)}


def execute(store, args):
    action = args.action
    if action == "servir":
        run(create_app(store, with_demo=not args.sin_demo), host=args.host, port=args.port)
        return None
    if action == "demo":
        return seed(store)
    if action == "proyectos":
        return store.projects()
    if action == "crear":
        return store.create(
            ProjectInput(name=args.nombre, description=args.descripcion, engineer=args.ingeniero)
        )
    if action == "cargar":
        with args.archivo.open("rb") as handle:
            return sources.extract(
                store, args.proyecto, args.archivo.name, handle.read(sources.MAX_BYTES + 1)
            )
    if action in {"artefacto", "editar", "decidir", "enlazar"}:
        with store.write(args.proyecto) as context:
            return write_artifact(context, args)
    if action == "generar":
        return assistant.generate(
            store, args.proyecto, GenerateInput(phase=args.fase, ids=args.id, provider=args.proveedor)
        )
    if action == "revisar":
        return assistant.review(store, args.proyecto, ReviewInput(provider=args.proveedor))
    context = store.read(args.proyecto)
    return {
        "consultar": lambda: consult(context, args),
        "indicadores": lambda: trace.trace(context),
        "validar": lambda: validation.report(context),
        "exportar": lambda: export_to(store, context, args),
    }[action]()


def main(argv=None):
    cli = parser()
    args = cli.parse_args(argv)
    try:
        result = execute(local_store(), args)
    except (Problem, OSError, ValidationError) as error:
        cli.exit(1, f"Error: {error}\n")
    if result is not None:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
