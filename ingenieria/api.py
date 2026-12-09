from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, Query, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from . import artifacts, assistant, sources, trace, validation
from .demo import seed
from .domain import (
    ArtifactContent,
    ArtifactInput,
    Decision,
    GenerateInput,
    Kind,
    LinkInput,
    Problem,
    ProjectInput,
    ReviewInput,
)
from .store import local_store, metadata

STATIC = Path(__file__).parent / "static"


def create_app(store=None, with_demo=False):
    store = store or local_store()

    @asynccontextmanager
    async def lifespan(_app):
        if with_demo:
            seed(store)
        yield

    app = FastAPI(title="Asistente de ingeniería", version="1.0.0", lifespan=lifespan)
    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    @app.exception_handler(Problem)
    async def problem(_request, error):
        return JSONResponse({"detail": str(error)}, status_code=error.status)

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(STATIC / "index.html")

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    @app.get("/api/config")
    def config():
        return {"copilot": assistant.copilot_ready()}

    @app.get("/api/projects")
    def projects():
        return store.projects()

    @app.post("/api/projects", status_code=201)
    def create(data: ProjectInput):
        return store.create(data)

    @app.get("/api/projects/{project_id}")
    def project(project_id: str):
        context = store.read(project_id)
        return {
            **metadata(context),
            "sources": [sources.summary(row) for row in context["sources"].values()],
            "artifacts": list(context["artifacts"].values()),
            "locations": sources.locations(context),
            "links": context["links"],
            "trace": trace.trace(context),
            "last_review": next(reversed(context["reviews"]), None),
        }

    @app.post("/api/projects/{project_id}/sources", status_code=201)
    def upload(project_id: str, file: UploadFile = File(...)):
        data = file.file.read(sources.MAX_BYTES + 1)
        return sources.extract(store, project_id, file.filename or "", data)

    @app.get("/api/projects/{project_id}/sources/{source_id}")
    def get_source(project_id: str, source_id: str):
        row = store.read(project_id)["sources"].get(source_id)
        if not row:
            raise Problem("La fuente no existe en el proyecto activo.", 404)
        return row

    @app.get("/api/projects/{project_id}/artifacts")
    def list_artifacts(project_id: str, kind: Kind | None = Query(default=None)):
        return [
            row
            for row in store.read(project_id)["artifacts"].values()
            if kind is None or row["kind"] == kind
        ]

    @app.post("/api/projects/{project_id}/artifacts", status_code=201)
    def add(project_id: str, data: ArtifactInput):
        with store.write(project_id) as context:
            return artifacts.add(context, data)

    @app.patch("/api/projects/{project_id}/artifacts/{artifact_id}")
    def change(project_id: str, artifact_id: str, data: ArtifactContent):
        with store.write(project_id) as context:
            return artifacts.change(context, artifact_id, data)

    @app.post("/api/projects/{project_id}/artifacts/{artifact_id}/decision")
    def decide(project_id: str, artifact_id: str, data: Decision):
        with store.write(project_id) as context:
            return artifacts.decide(context, artifact_id, data)

    @app.post("/api/projects/{project_id}/artifacts/{artifact_id}/acknowledge")
    def acknowledge(project_id: str, artifact_id: str):
        with store.write(project_id) as context:
            return artifacts.acknowledge(context, artifact_id)

    @app.post("/api/projects/{project_id}/links", status_code=201)
    def link(project_id: str, data: LinkInput):
        with store.write(project_id) as context:
            return artifacts.link(context, data.origin, data.target)

    @app.get("/api/projects/{project_id}/trace")
    def indicators(project_id: str):
        return trace.trace(store.read(project_id))

    @app.post("/api/projects/{project_id}/generate", status_code=201)
    def generate(project_id: str, data: GenerateInput):
        return assistant.generate(store, project_id, data)

    @app.get("/api/projects/{project_id}/validate")
    def validate(project_id: str):
        return validation.report(store.read(project_id))

    @app.post("/api/projects/{project_id}/review")
    def review(project_id: str, data: ReviewInput):
        return assistant.review(store, project_id, data)

    @app.get("/api/projects/{project_id}/export")
    def export(project_id: str):
        return Response(
            trace.zip_export(store.read(project_id)),
            media_type="application/zip",
            headers={"Content-Disposition": f'attachment; filename="{project_id}.zip"'},
        )

    @app.get("/api/projects/{project_id}/matrix.csv")
    def matrix(project_id: str):
        return Response(
            trace.matrix_csv(store.read(project_id)),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="trazabilidad.csv"'},
        )

    return app
