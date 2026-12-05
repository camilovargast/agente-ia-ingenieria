import argparse
import ast
import csv
import html
import json
from collections import defaultdict
from pathlib import Path

from ingenieria.api import create_app

ROOT = Path(__file__).resolve().parents[1]
CAPACITIES = {
    "ingesta": "Ingesta de fuentes",
    "contexto": "Contexto persistente",
    "generacion": "Generación de artefactos",
    "aprobacion": "Aprobación humana",
    "validacion": "Validación",
    "trazabilidad": "Trazabilidad",
    "integracion": "Integración",
    "operacion": "Operación y calidad",
}


def load_requirements():
    tests = {
        node.name: path.relative_to(ROOT).as_posix()
        for path in sorted((ROOT / "tests").glob("test_*.py"))
        for node in ast.parse(path.read_text(encoding="utf-8")).body
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    }
    with (ROOT / "docs/requisitos_v2.csv").open(encoding="utf-8", newline="") as handle:
        requirements = list(csv.DictReader(handle, delimiter="|"))
    assert len(requirements) == len({row["id"] for row in requirements}) == 38
    for row in requirements:
        assert (ROOT / row["componente"]).is_file(), row["id"]
        assert (ROOT / f"docs/adr-{row['adr']}.md").is_file(), row["id"]
        row["enlaces_verificacion"] = []
        for name in row["verificacion"].split(", "):
            if name.startswith("test_"):
                assert name in tests, name
                path = tests[name]
            else:
                assert (ROOT / name).is_file(), name
                path = name
            row["enlaces_verificacion"].append(f"[{name}](../{path})")
    return requirements


def spec_files(requirements):
    grouped = defaultdict(list)
    for row in requirements:
        grouped[row["capacidad"]].append(row)
    for name, rows in grouped.items():
        lines = [
            f"# {CAPACITIES[name]}",
            "",
            "## Purpose",
            "",
            "Especificación derivada del levantamiento v2 del equipo 6.",
            "",
            "## Requirements",
            "",
        ]
        for row in rows:
            lines.extend(
                [
                    f"### Requirement: {row['id']}",
                    f"**SHALL** {row['requisito']}",
                    "",
                    f"#### Scenario: Verificación de {row['id']}",
                    f"- **WHEN** se aplica el caso de aceptación de {row['id']}",
                    f"- **THEN** {row['aceptacion']}",
                    "",
                ]
            )
        yield ROOT / f"openspec/specs/{name}/spec.md", "\n".join(lines)


def markdown(requirements):
    lines = [
        "# Matriz de requisitos del asistente",
        "",
        "La matriz se genera desde `requisitos_v2.csv`, que recoge la sección 3.6 de `PRACTICA_T1_CONSOLIDADO_GRUPO_6-35-58.pdf`.",
        "",
        "| ID | Requisito | Verificación | Componente | Decisión | Evidencia | Página |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in requirements:
        spec = f"../openspec/specs/{row['capacidad']}/spec.md#requirement-{row['id'].lower()}"
        verification = ", ".join(row["enlaces_verificacion"])
        component = row["componente"]
        adr = row["adr"]
        lines.append(
            f"| [{row['id']}]({spec}) | {row['requisito']} | {verification} | "
            f"[{component}](../{component}) | [ADR-{adr}](adr-{adr}.md) | {row['evidencia']} | {row['pagina']} |"
        )
    return "\n".join(lines) + "\n"


def html_report(requirements):
    headings = ["ID", "Requisito", "Criterio", "Componente", "Prueba", "Evidencia"]
    links = "".join(f"<th>{heading}</th>" for heading in headings)
    rows = "".join(
        "<tr>"
        + "".join(
            f"<td>{html.escape(row[key])}</td>"
            for key in ("id", "requisito", "aceptacion", "componente", "verificacion", "evidencia")
        )
        + "</tr>"
        for row in requirements
    )
    return f"""<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Matriz de requisitos · Equipo 6</title>
<style>body{{font:15px system-ui;margin:2rem;color:#17292c}}table{{border-collapse:collapse}}th,td{{padding:.5rem;border:1px solid #d5e0dc;text-align:left}}th{{background:#e5f2eb}}h1{{line-height:1.2}}</style>
<h1>Matriz de requisitos · Equipo 6</h1><p>Levantamiento v2, sección 3.6. {len(requirements)} requisitos.</p>
<table><thead><tr>{links}</tr></thead><tbody>{rows}</tbody></table></html>"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Verifica los documentos versionados")
    args = parser.parse_args()
    requirements = load_requirements()
    files = list(spec_files(requirements)) + [(ROOT / "docs/trazabilidad.md", markdown(requirements))]
    for path, body in files:
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != body:
                raise SystemExit(f"Documento desactualizado: {path.relative_to(ROOT)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
    build = ROOT / "build/docs"
    build.mkdir(parents=True, exist_ok=True)
    (build / "requisitos.html").write_text(html_report(requirements), encoding="utf-8")
    schema = create_app().openapi()
    (build / "openapi.json").write_text(
        json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
