import pytest

from ingenieria import artifacts, validation
from ingenieria.domain import ArtifactInput, Decision


@pytest.mark.parametrize(
    ("text", "rules"),
    [
        ("El sistema debe responder rápido", {"R7"}),
        ("El sistema deberá registrar avisos, etc.", {"R9"}),
        ("El sistema no deberá publicar avisos.", {"R16"}),
        ("El sistema deberá registrar un evento y exportarlo.", {"R19"}),
        ("El sistema deberá indicar siempre el nivel.", {"R26"}),
        ("El sistema deberá registrar la presión y guardar el historial.", {"R19"}),
        ("El sistema deberá registrar un aviso, entre otros.", {"R9"}),
        ("El sistema deberá aceptar TXT, PDF y DOCX.", set()),
        ("El sistema deberá guardar un evento durante 30 días.", set()),
        ("Cuando cambie el sensor, el sistema deberá registrar la humedad.", set()),
    ],
)
def test_incose_ten_reference_requirements(text, rules):
    results = list(validation.incose({"id": "REQ-001", "text": text}))
    assert {row["rule"] for row in results} == rules
    assert all(row["fragment"] in text and row["ids"] == ["REQ-001"] for row in results)


def test_shacl_detects_missing_fields_links_and_sources(store, pid):
    sample = store.read(pid)
    original = artifacts.add(sample, ArtifactInput(kind="Requisito", title="Prueba", text="Requisito"))
    original.update(text="", origin={"type": "fuente", "ref": "FUE-desconocida"})
    sample["links"].append({"origin": original["id"], "target": "ARQ-X"})
    findings = list(validation.shacl(sample))
    assert {row["rule"] for row in findings} == {"text", "traces", "originRef"}
    assert all(row["ids"] == [original["id"]] for row in findings)
    del original["origin"]
    assert "originType" in {row["rule"] for row in validation.shacl(sample)}


def test_five_seeded_contradictions_and_duplicate(store, pid):
    sample = store.read(pid)
    pairs = [
        ("El sistema deberá registrar el evento.", "El sistema no deberá registrar el evento."),
        (
            "Cuando llueva, el sistema deberá activar el riego.",
            "Cuando llueva, el sistema deberá no activar el riego.",
        ),
        ("El sistema deberá habilitar el canal.", "El sistema no deberá habilitar el canal."),
        (
            "El sistema deberá almacenar registros en un mínimo de 50 GB.",
            "El sistema deberá almacenar registros en un máximo de 10 GB.",
        ),
        (
            "El sistema deberá responder en un mínimo de 5 s.",
            "El sistema deberá responder en un máximo de 2 s.",
        ),
    ]
    expected = []
    for pair in pairs:
        ids = []
        for text in pair:
            row = artifacts.add(sample, ArtifactInput(kind="Requisito", title="Ensayo", text=text))
            artifacts.decide(sample, row["id"], Decision(status="Aprobado"))
            ids.append(row["id"])
        expected.append(ids)
    draft = artifacts.add(
        sample,
        ArtifactInput(
            kind="Requisito", title="Duplicado", text="¡EL SISTEMA DEBERÁ REGISTRAR EL EVENTO!"
        ),
    )
    findings = list(validation.contradictions(sample))
    assert {tuple(row["ids"]) for row in findings} == {tuple(pair) for pair in expected}
    duplicate = next(validation.duplicates(sample["artifacts"].values()))
    assert duplicate["ids"] == [expected[0][0], draft["id"]]


def test_independent_parsers_reject_invalid_artefacts():
    assert validation.syntax_errors("Arquitectura", "package Test { part def Sensor; }") == []
    assert validation.syntax_errors("Arquitectura", "package Test { error")
    assert validation.syntax_errors("Prueba", "Escenario: incompleto")
    assert validation.syntax_errors(
        "Prueba", "# language: es\nCaracterística: Ejemplo\n  Escenario: vacío"
    )


def test_gherkin_accepts_a_scenario_within_a_rule():
    body = """# language: es
Característica: Alta de salas
  Regla: El código de la sala es único
    Escenario: Alta con un código existente
      Dado que la sala S-101 ya existe
      Cuando se solicita otra alta con el código S-101
      Entonces el sistema rechaza el alta
"""
    assert validation.syntax_errors("Prueba", body) == []


def test_pattern_duplicated_needs_and_actor_links(store, pid):
    sample = store.read(pid)
    loose = artifacts.add(sample, ArtifactInput(kind="Requisito", title="Prueba", text="Prueba_Astrid"))
    styled = artifacts.add(
        sample,
        ArtifactInput(kind="Requisito", title="Ok", text="El sistema deberá registrar la humedad."),
    )
    first, second = (
        artifacts.add(sample, ArtifactInput(kind="Necesidad", title="N", text=text))
        for text in ("Avisar al responsable.", "avisar al responsable")
    )
    actor = artifacts.add(
        sample, ArtifactInput(kind="Necesidad", category="Actor", title="A", text="La operadora.")
    )
    sample["links"].append({"origin": actor["id"], "target": styled["id"]})
    findings = validation.report(sample)["findings"]
    assert [row["ids"] for row in findings if row["rule"] == "Patrón"] == [[loose["id"]]]
    duplicated = [row for row in findings if row["rule"] == "Duplicado"]
    assert duplicated[0]["ids"] == [first["id"], second["id"]]
    assert duplicated[0]["message"].startswith("Las necesidades")
    assert any(row["group"] == "SHACL" and row["ids"] == [actor["id"]] for row in findings)
    artifacts.decide(sample, second["id"], Decision(status="Rechazado"))
    assert not list(validation.duplicates(sample["artifacts"].values()))
