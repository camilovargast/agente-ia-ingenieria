from .domain import CATEGORIES, KINDS, LINKS, Problem, now


def item(context, artifact_id):
    if artifact_id not in context["artifacts"]:
        raise Problem(f"El artefacto {artifact_id} no existe en el proyecto activo.", 404)
    return context["artifacts"][artifact_id]


def add(context, data, provider=None, evidence=None, derived_from=None):
    if data.category and data.category not in CATEGORIES[data.kind]:
        raise Problem("La categoría no corresponde al tipo de artefacto.")
    if data.source_id and data.source_id not in context["sources"]:
        raise Problem("La fuente no existe en el proyecto activo.", 404)
    serial = sum(artifact["kind"] == data.kind for artifact in context["artifacts"].values()) + 1
    artifact_id = f"{KINDS[data.kind]}-{serial:03}"
    category = data.category or CATEGORIES[data.kind][0]
    origin = (
        {"type": "fuente", "ref": data.source_id}
        if data.source_id
        else {"type": "ingeniero", "ref": data.engineer or context["engineer"]}
    )
    artifact = {
        "id": artifact_id,
        "kind": data.kind,
        "category": category,
        "title": data.title,
        "text": data.text,
        "origin": origin,
        "evidence": evidence,
        "derived_from": derived_from,
        "provider": provider,
        "status": "Propuesto",
        "pending": False,
        "created_at": now(),
        "updated_at": now(),
        "history": [],
    }
    context["artifacts"][artifact_id] = artifact
    return artifact


def change(context, artifact_id, data):
    artifact = item(context, artifact_id)
    if artifact["title"] == data.title and artifact["text"] == data.text:
        return artifact
    artifact["history"].append(
        {
            "title": artifact["title"],
            "text": artifact["text"],
            "date": artifact["updated_at"],
            "archived_at": now(),
        }
    )
    artifact.update(title=data.title, text=data.text, updated_at=now())
    for link in context["links"]:
        if artifact_id == link["origin"]:
            item(context, link["target"])["pending"] = True
        if artifact_id == link["target"]:
            item(context, link["origin"])["pending"] = True
    return artifact


def decide(context, artifact_id, data):
    artifact = item(context, artifact_id)
    if artifact["status"] != "Propuesto":
        raise Problem("La decisión requiere un artefacto propuesto.", 409)
    artifact.update(status=data.status, pending=False, decision_at=now())
    return artifact


def acknowledge(context, artifact_id):
    artifact = item(context, artifact_id)
    artifact["pending"] = False
    return artifact


def link(context, origin, target):
    left, right = item(context, origin), item(context, target)
    if (left["kind"], right["kind"]) not in LINKS:
        raise Problem(
            "Enlace inválido. Usa Necesidad → Requisito, Requisito → Arquitectura o Requisito → Prueba."
        )
    if left.get("category") == "Actor":
        raise Problem(
            "Un actor no origina requisitos. Enlaza la necesidad o la restricción que lo involucra."
        )
    edge = {"origin": origin, "target": target}
    if edge in context["links"]:
        raise Problem("El enlace ya existe.", 409)
    context["links"].append(edge)
    return edge
