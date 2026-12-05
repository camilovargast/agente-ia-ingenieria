import csv
from collections import defaultdict
from io import BytesIO, StringIO
from zipfile import ZIP_DEFLATED, ZipFile

FILENAMES = {
    "Necesidad": "necesidades.md",
    "Requisito": "requisitos.md",
    "Arquitectura": "arquitectura.md",
    "Prueba": "pruebas.md",
}


def approved(context):
    return {key: row for key, row in context["artifacts"].items() if row["status"] == "Aprobado"}


def trace(context):
    elements = approved(context)
    incoming, outgoing = defaultdict(list), defaultdict(list)
    edges = [
        edge for edge in context["links"] if edge["origin"] in elements and edge["target"] in elements
    ]
    for edge in edges:
        outgoing[edge["origin"]].append(edge["target"])
        incoming[edge["target"]].append(edge["origin"])
    needs = [
        key
        for key, row in elements.items()
        if row["kind"] == "Necesidad" and row["category"] == "Necesidad"
    ]
    requirements = [key for key, row in elements.items() if row["kind"] == "Requisito"]
    matrix = []
    complete = set()
    for key in requirements:
        architectures = [ref for ref in outgoing[key] if elements[ref]["kind"] == "Arquitectura"]
        tests = [ref for ref in outgoing[key] if elements[ref]["kind"] == "Prueba"]
        needs_for_row = incoming[key]
        if architectures and tests:
            complete.update(needs_for_row)
        matrix.append(
            {
                "requirement": key,
                "title": elements[key]["title"],
                "needs": needs_for_row,
                "architectures": architectures,
                "tests": tests,
            }
        )

    def metric(count, total):
        return {"count": count, "total": total, "percent": round(100 * count / total, 1) if total else 0}

    return {
        "needs_requirements": metric(sum(bool(outgoing[key]) for key in needs), len(needs)),
        "requirements_architecture": metric(
            sum(bool(row["architectures"]) for row in matrix), len(requirements)
        ),
        "requirements_tests": metric(sum(bool(row["tests"]) for row in matrix), len(requirements)),
        "complete": metric(sum(key in complete for key in needs), len(needs)),
        "matrix": matrix,
    }


def csv_safe(value):
    # Protect spreadsheet clients when a user has supplied the title.
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def matrix_csv(context):
    stream = StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(["Requisito", "Título", "Necesidades", "Arquitecturas", "Pruebas"])
    for row in trace(context)["matrix"]:
        writer.writerow(
            [
                row["requirement"],
                csv_safe(row["title"]),
                " | ".join(row["needs"]),
                " | ".join(row["architectures"]),
                " | ".join(row["tests"]),
            ]
        )
    return stream.getvalue()


def fenced(text, language):
    fence = "```"
    while fence in text:
        fence += "`"
    return f"{fence}{language}\n{text}\n{fence}"


def export(context):
    result = {}
    elements = approved(context)
    for kind, filename in FILENAMES.items():
        rows = [f"# {filename[:-3].capitalize()}\n\nProyecto {context['name']}\n"]
        for artifact in elements.values():
            if artifact["kind"] != kind:
                continue
            origin = artifact["origin"]
            title = artifact["title"].replace("\n", " ")
            body = artifact["text"]
            if kind in {"Arquitectura", "Prueba"}:
                body = fenced(body, "sysml" if kind == "Arquitectura" else "gherkin")
            rows.append(
                f"## {artifact['id']} · {title}\n\nOrigen {origin['type']} `{origin['ref']}`\n\n{body}\n"
            )
            if artifact["evidence"]:
                rows.append(f"Evidencia: {artifact['evidence']}\n")
            if kind == "Arquitectura":
                result[f"modelos/{artifact['id']}.sysml"] = artifact["text"] + "\n"
            if kind == "Prueba":
                result[f"escenarios/{artifact['id']}.feature"] = artifact["text"] + "\n"
        result[filename] = "\n".join(rows)
    result["trazabilidad.csv"] = matrix_csv(context)
    return result


def zip_export(context):
    buffer = BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
        for name, content in export(context).items():
            archive.writestr(name, content)
    return buffer.getvalue()
