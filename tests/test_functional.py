from io import BytesIO
from zipfile import ZipFile

from conftest import make_docx, make_pdf
from fastapi.testclient import TestClient

from ingenieria.api import create_app
from ingenieria.store import Store


def test_source_formats_and_provenance(client, pid):
    base = f"/api/projects/{pid}"
    examples = {
        "acta.pdf": (make_pdf("Acta de referencia"), "Acta de referencia"),
        "correo.txt": ("Notas de calibración".encode(), "Notas de calibración"),
        "reglas.md": (b"# Regla de riego", "# Regla de riego"),
        "cliente.docx": (make_docx("Propuesta del cliente"), "Propuesta del cliente"),
        "sintexto.pdf": (make_pdf(), ""),
    }
    for filename, (data, expected) in examples.items():
        response = client.post(base + "/sources", files={"file": (filename, data)})
        assert response.status_code == 201, response.text
        row = response.json()
        assert row["filename"] == filename and row["date"]
        assert row["status"] == ("Disponible" if expected else "Sin texto extraíble")
        assert client.get(base + "/sources/" + row["id"]).json()["text"] == expected
    duplicate = client.post(base + "/sources", files={"file": ("otro.txt", examples["correo.txt"][0])})
    assert duplicate.status_code == 409 and "Fuente duplicada" in duplicate.text
    bad = client.post(base + "/sources", files={"file": ("hoja.xlsx", b"")})
    assert bad.status_code == 415 and "PDF, TXT, MD y DOCX" in bad.text
    assert (
        client.post(base + "/sources", files={"file": ("corrupto.docx", b"mal formato")}).status_code
        == 422
    )
    assert client.get(base + "/sources/falso").status_code == 404


def test_demo_metrics_approval_export_restart_and_history(client, store, demo):
    base = f"/api/projects/{demo}"
    snapshot = client.get(base).json()
    assert snapshot["name"] == "Invernadero UC3M"
    assert snapshot["trace"]["complete"]["percent"] == 75
    assert [
        snapshot["trace"][key]["percent"]
        for key in ("needs_requirements", "requirements_architecture", "requirements_tests")
    ] == [100, 75, 75]
    assert client.get(base + "/artifacts", params={"kind": "Requisito"}).json()[0]["kind"] == "Requisito"
    for key in ["ARQ-004", "PRU-004"]:
        assert (
            client.post(f"{base}/artifacts/{key}/decision", json={"status": "Aprobado"}).status_code
            == 200
        )
    assert (
        client.post(base + "/artifacts/REQ-005/decision", json={"status": "Rechazado"}).json()["status"]
        == "Rechazado"
    )
    assert (
        client.post(base + "/artifacts/REQ-005/decision", json={"status": "Aprobado"}).status_code == 409
    )
    assert (
        client.post(base + "/artifacts/REQ-004/decision", json={"status": "Inventado"}).status_code
        == 422
    )
    for title in ["Retención revisada", "Retención revisada v3"]:
        edit = client.patch(
            base + "/artifacts/REQ-004",
            json={"title": title, "text": "El sistema deberá guardar el historial durante 30 días."},
        )
        assert edit.status_code == 200
    assert len(edit.json()["history"]) == 2 and edit.json()["history"][0]["date"]
    unchanged = client.patch(
        base + "/artifacts/REQ-004",
        json={"title": title, "text": "El sistema deberá guardar el historial durante 30 días."},
    )
    assert len(unchanged.json()["history"]) == 2
    with TestClient(create_app(Store(store.root))) as restarted:
        snapshot = restarted.get(base).json()
        assert len(snapshot["sources"]) == 1 and len(snapshot["links"]) == 12
        assert snapshot["trace"]["complete"]["percent"] == 100
        assert {a["id"] for a in snapshot["artifacts"] if a["pending"]} == {
            "ARQ-004",
            "PRU-004",
            "NEC-004",
        }
        assert restarted.post(base + "/artifacts/PRU-004/acknowledge").json()["pending"] is False
        bundle = restarted.get(base + "/export")
        with ZipFile(BytesIO(bundle.content)) as archive:
            assert len([name for name in archive.namelist() if name.endswith(".md")]) == 4
            assert "modelos/ARQ-004.sysml" in archive.namelist()
            assert "escenarios/PRU-004.feature" in archive.namelist()
            assert "REQ-005" not in archive.read("requisitos.md").decode()
            assert "NEC-004,ARQ-004,PRU-004" in archive.read("trazabilidad.csv").decode()
        assert "REQ-005" not in restarted.get(base + "/matrix.csv").text
    validation = client.get(base + "/validate").json()
    assert [(row["rule"], row["fragment"]) for row in validation["findings"]] == [("R7", "rápido")]
    assert client.get(base + "/trace").json()["complete"]["percent"] == 100


def test_full_generation_flow(client, pid):
    base = f"/api/projects/{pid}"
    assert client.get("/").status_code == 200
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/api/health").json() == {"status": "ok"}
    assert client.get("/api/config").status_code == 200
    assert client.get("/api/projects").json()[0]["id"] == pid
    assert client.post("/api/projects", json={"name": "Otro proyecto"}).status_code == 201
    assert client.post(base + "/generate", json={"phase": "requisitos"}).status_code == 400
    source = client.post(
        base + "/sources",
        files={
            "file": (
                "acta.txt",
                "Actor: Operadora del laboratorio.\nRestricción: Uso en red local.\nNecesidad: Registrar la humedad cada 60 s.".encode(),
            )
        },
    ).json()
    proposals = client.post(base + "/generate", json={"phase": "fuentes", "ids": [source["id"]]})
    assert proposals.status_code == 201, proposals.text
    rows = proposals.json()
    assert {row["category"] for row in rows} == {"Actor", "Restricción", "Necesidad"}
    assert all(
        row["origin"]["ref"] == source["id"] and row["evidence"] and row["status"] == "Propuesto"
        for row in rows
    )
    need = next(row for row in rows if row["category"] == "Necesidad")
    client.post(f"{base}/artifacts/{need['id']}/decision", json={"status": "Aprobado"})
    requirement = client.post(base + "/generate", json={"phase": "requisitos"}).json()[0]
    assert requirement["text"] == "El sistema deberá registrar la humedad cada 60 s."
    client.post(f"{base}/artifacts/{requirement['id']}/decision", json={"status": "Aprobado"})
    for phase in ("arquitectura", "diseno", "verificacion", "validacion"):
        response = client.post(base + "/generate", json={"phase": phase})
        assert response.status_code == 201, response.text
        output = response.json()[0]
        assert output["status"] == "Propuesto" and output["derived_from"] == requirement["id"]
        client.post(f"{base}/artifacts/{output['id']}/decision", json={"status": "Aprobado"})
    assert client.get(base + "/trace").json()["complete"]["percent"] == 100
    assert client.get(base + "/validate").json()["findings"] == []
    assert client.post(base + "/review", json={}).json()["provider"] == "demo"


def test_types_links_and_project_boundaries(client, pid):
    base = f"/api/projects/{pid}"

    def add(kind, **extra):
        return client.post(
            base + "/artifacts", json={"kind": kind, "title": "Elemento", "text": "Texto", **extra}
        )

    assert add("Incógnita").status_code == 422
    assert add("Requisito", category="Actor").status_code == 400
    assert add("Requisito", source_id="FUE-noexiste").status_code == 404
    rows = [add(kind).json() for kind in ("Necesidad", "Requisito", "Arquitectura", "Prueba")]
    assert all(row["origin"] == {"ref": "Ana", "type": "ingeniero"} for row in rows)
    for left, right in [(0, 1), (1, 2), (1, 3)]:
        assert (
            client.post(
                base + "/links", json={"origin": rows[left]["id"], "target": rows[right]["id"]}
            ).status_code
            == 201
        )
    assert (
        client.post(base + "/links", json={"origin": rows[0]["id"], "target": rows[1]["id"]}).status_code
        == 409
    )
    assert (
        client.post(base + "/links", json={"origin": rows[3]["id"], "target": rows[0]["id"]}).status_code
        == 400
    )
    assert (
        client.post(base + "/links", json={"origin": rows[1]["id"], "target": "NO-999"}).status_code
        == 404
    )
    assert client.get("/api/projects/ausente").status_code == 404


def test_origin_shows_source_file_and_line(client, demo):
    base = f"/api/projects/{demo}"
    manual = client.post(
        base + "/artifacts",
        json={"kind": "Requisito", "title": "Manual", "text": "El sistema deberá registrar eventos."},
    ).json()
    locations = client.get(base).json()["locations"]
    assert locations["NEC-001"] == {"file": "acta.md", "line": 5}
    assert locations["REQ-001"] == locations["ARQ-001"] == locations["PRU-001"]
    assert locations["NEC-004"]["line"] == 8
    assert manual["id"] not in locations


def test_generation_skips_duplicates_and_actor_links(client, pid):
    base = f"/api/projects/{pid}"
    acta = "Actor: Operadora del laboratorio.\nRestricción: Uso en red local.\nNecesidad: Registrar la humedad cada 60 s."
    source = client.post(base + "/sources", files={"file": ("acta.txt", acta.encode())}).json()
    rows = client.post(base + "/generate", json={"phase": "fuentes", "ids": [source["id"]]}).json()
    again = client.post(base + "/generate", json={"phase": "fuentes", "ids": [source["id"]]})
    assert again.status_code == 409 and "ya existen" in again.text
    by_category = {row["category"]: row for row in rows}
    need = by_category["Necesidad"]["id"]
    client.post(f"{base}/artifacts/{need}/decision", json={"status": "Rechazado"})
    regenerated = client.post(
        base + "/generate", json={"phase": "fuentes", "ids": [source["id"]]}
    ).json()
    assert [row["category"] for row in regenerated] == ["Necesidad"]
    need = regenerated[0]["id"]
    client.post(f"{base}/artifacts/{need}/decision", json={"status": "Aprobado"})
    requirement = client.post(base + "/generate", json={"phase": "requisitos", "ids": [need]}).json()[0]
    repeated = client.post(base + "/generate", json={"phase": "requisitos", "ids": [need]})
    assert repeated.status_code == 409
    link = client.post(
        base + "/links", json={"origin": by_category["Actor"]["id"], "target": requirement["id"]}
    )
    assert link.status_code == 400 and "actor no origina requisitos" in link.text
