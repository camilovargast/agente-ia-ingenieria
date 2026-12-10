import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter

import pytest
from fastapi.testclient import TestClient

from ingenieria import artifacts, assistant, sources, trace
from ingenieria.api import create_app
from ingenieria.cli import main
from ingenieria.domain import ArtifactInput, GenerateInput, Problem, ProjectInput


def test_five_cli_operations(store, demo, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("INGENIERIA_DATA", str(store.root))
    file = tmp_path / "notas.txt"
    file.write_text("Necesidad: Registrar la humedad cada 60 s.")
    destination = tmp_path / "exportar"
    commands = [
        ["proyectos"],
        ["demo"],
        ["crear", "Otro"],
        ["cargar", demo, str(file)],
        ["consultar", demo, "--tipo", "Necesidad"],
        ["artefacto", demo, "Necesidad", "Ejemplo", "Texto"],
        ["enlazar", demo, "NEC-005", "REQ-001"],
        ["validar", demo],
        ["exportar", demo, str(destination)],
        ["revisar", demo],
        ["editar", demo, "NEC-005", "Ejemplo redactado", "Otro texto"],
        ["decidir", demo, "NEC-005", "Aprobado"],
        ["generar", demo, "verificacion"],
        ["indicadores", demo],
    ]
    for command in commands:
        main(command)
        assert json.loads(capsys.readouterr().out) is not None
    assert (destination / "trazabilidad.csv").is_file()
    assert (destination / "modelos" / "ARQ-001.sysml").is_file()
    with pytest.raises(SystemExit) as error:
        main(["consultar", "proyecto-inexistente"])
    assert error.value.code == 1
    assert "no existe" in capsys.readouterr().err


def test_startup_creates_demo(store):
    with TestClient(create_app(store, with_demo=True)) as app:
        assert app.get("/api/projects/invernadero").json()["name"] == "Invernadero UC3M"


def test_privacy_and_copilot_model_contract(client, store, pid, monkeypatch):
    other = store.create(ProjectInput(name="NOMBRE OTRO PROYECTO"))["id"]
    sources.extract(store, other, "privado.txt", b"Contenido ajeno confidencial")
    source = sources.extract(
        store, pid, "acta.txt", "Necesidad: Registrar la humedad cada 60 s.".encode()
    )
    monkeypatch.setenv("COPILOT_GITHUB_TOKEN", "test-token")

    async def fake_copilot(path, prompt, schema):
        assert path == store.path(pid)
        assert "NOMBRE OTRO PROYECTO" not in prompt and "Contenido ajeno" not in prompt
        if schema is assistant.Conflicts:
            assert all(row["id"] in prompt for row in trace.approved(store.read(pid)).values())
            return schema(
                conflicts=[
                    assistant.Conflict(left="NEC-001", right="REQ-001", reason="Conflicto simulado")
                ]
            )
        assert source["id"] in prompt and "Registrar la humedad" in prompt
        if "Extrae candidatos" in prompt:
            proposal = assistant.Proposal(
                ref=source["id"],
                title="Registro de humedad",
                text="Registrar la humedad cada 60 s.",
                category="Necesidad",
                evidence="Necesidad: Registrar la humedad cada 60 s.",
            )
        else:
            proposal = assistant.Proposal(
                ref="NEC-001",
                title="Registro de humedad",
                text="El sistema deberá registrar la humedad cada 60 s.",
                category=None,
                evidence=None,
            )
        return schema(proposals=[proposal])

    monkeypatch.setattr(assistant, "_copilot_call", fake_copilot)
    base = f"/api/projects/{pid}"
    assert client.get("/api/config").json()["copilot"]
    for phase in ("fuentes", "requisitos"):
        response = client.post(base + "/generate", json={"phase": phase, "provider": "copilot"})
        assert response.status_code == 201, response.text
        row = response.json()[0]
        assert row["provider"] == "copilot" and row["status"] == "Propuesto"
        client.post(f"{base}/artifacts/{row['id']}/decision", json={"status": "Aprobado"})
    response = client.post(base + "/review", json={"provider": "copilot"})
    assert (
        response.status_code == 200
        and response.json()["findings"][0]["rule"] == "Contradicción sugerida"
    )
    assert {path.name for path in store.root.iterdir()} == {pid, other}
    assert not list(store.path(pid).glob(".copilot-*"))
    monkeypatch.delenv("COPILOT_GITHUB_TOKEN")
    response = client.post(base + "/generate", json={"phase": "fuentes", "provider": "copilot"})
    assert response.status_code == 503


@pytest.mark.parametrize("schema", [assistant.Proposals, assistant.Conflicts])
def test_copilot_schemas_are_strict(schema):
    definition = schema.model_json_schema()
    objects = [definition, *definition.get("$defs", {}).values()]
    for node in objects:
        assert node["additionalProperties"] is False, node["title"]
        assert sorted(node["required"]) == sorted(node["properties"]), node["title"]


def test_generation_rejects_untrusted_model_output(store, pid, monkeypatch):
    source = sources.extract(store, pid, "acta.md", b"Necesidad: Registrar la humedad cada 60 s.")
    params = GenerateInput(phase="fuentes", ids=[source["id"]], provider="copilot")
    monkeypatch.setattr(
        assistant,
        "model_proposals",
        lambda *_: [
            assistant.Proposal(
                ref=source["id"],
                title="Sin prueba",
                text="Afirmación",
                category="Necesidad",
                evidence="Cita inexistente",
            )
        ],
    )
    with pytest.raises(Problem, match="cita literal"):
        assistant.generate(store, pid, params)
    assert not store.read(pid)["artifacts"]


def test_parallel_artifact_writes_are_serialized(store, pid):
    def write(index):
        with store.write(pid) as context:
            row = artifacts.add(
                context,
                ArtifactInput(kind="Necesidad", title=f"Elemento {index}", text="Una necesidad."),
            )
            return row["id"]

    with ThreadPoolExecutor(max_workers=8) as pool:
        ids = list(pool.map(write, range(24)))
    assert len(set(ids)) == len(store.read(pid)["artifacts"]) == 24


def test_performance_thresholds(store, pid):
    start = perf_counter()
    data = b"A" * sources.MAX_BYTES
    source = sources.extract(store, pid, "diez-megabytes.txt", data)
    ingestion_seconds = perf_counter() - start
    assert source["characters"] == sources.MAX_BYTES
    assert ingestion_seconds <= 30
    context = {"artifacts": {}, "links": []}
    for index in range(250):
        keys = [f"{kind}-{index}" for kind in ("NEC", "REQ", "ARQ", "PRU")]
        for key, kind in zip(keys, ("Necesidad", "Requisito", "Arquitectura", "Prueba")):
            context["artifacts"][key] = {
                "kind": kind,
                "category": kind,
                "status": "Aprobado",
                "title": key,
            }
        for start, end in [(0, 1), (1, 2), (1, 3)]:
            context["links"].append({"origin": keys[start], "target": keys[end]})
    start = perf_counter()
    indicator = trace.trace(context)["complete"]
    trace_seconds = perf_counter() - start
    print(f"10 MiB TXT: {ingestion_seconds:.3f} s, trazabilidad 1.000 elementos: {trace_seconds:.4f} s")
    assert indicator == {"count": 250, "total": 250, "percent": 100}
    assert trace_seconds <= 2


def test_hermes_bridge(store, demo, monkeypatch):
    monkeypatch.setenv("INGENIERIA_DATA", str(store.root))
    project = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        ["./scripts/hermes-puente", "indicadores", demo],
        cwd=project,
        check=True,
        text=True,
        capture_output=True,
    )
    assert json.loads(result.stdout)["complete"]["percent"] == 75
    forbidden = subprocess.run(
        ["./scripts/hermes-puente", "decidir", demo], cwd=project, capture_output=True
    )
    assert forbidden.returncode == 2
