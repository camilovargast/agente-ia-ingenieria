import re
import unicodedata
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import sysmlpy
from gherkin.errors import CompositeParserException
from gherkin.parser import Parser
from pyshacl import validate
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, SH
from sysmlpy.dfa_cache import set_dfa_cache

from .trace import approved

set_dfa_cache(enabled=False)
EX = Namespace("urn:ingenieria:")
SHAPES = Path(__file__).parent / "standards" / "context.ttl"
RULES = {
    "R7": (
        r"\b(?:rápid[oa]s?|fácil(?:es)?|adecuad[oa]s?|buen[oa]s?|alt[oa]s?|"
        r"relacionad[oa]s?|eficiente[s]?|suficiente[s]?|oportun[oa]s?|intuitiv[oa]s?)\b",
        "Sustituye el término vago por un valor o un criterio observable.",
    ),
    "R9": (
        r"\b(?:etc\.?|entre otr[oa]s|como por ejemplo|y similares)(?!\w)",
        "Cierra la enumeración con los valores que se deben verificar.",
    ),
    "R16": (r"\b(?:no|sin|ni)\b", "Formula la capacidad esperada en positivo."),
    "R19": (
        r"\b(?:y/o|y|o)\s+(?:(?:el sistema\s+)?(?:deberá|debe)\b|"
        r"[a-záéíóúñ]{3,}(?:ar|er|ir)(?:lo|la|los|las|se)?\b)",
        "Comprueba si el combinador une capacidades que se pueden verificar por separado.",
    ),
    "R26": (
        r"\b(?:siempre|nunca|todos|todas|100\s*%)(?!\w)",
        "Delimita el absoluto con las condiciones en que aplica.",
    ),
}
REQUIREMENT = re.compile(r"^(?:(?:Cuando|Mientras) .+?,\s*)?el sistema deberá \S+ \S+", re.I)
GIVEN, WHEN, THEN = "Dado", "Cuando", "Entonces"


def normalize(text):
    text = unicodedata.normalize("NFC", text).casefold()
    return " ".join("".join(c for c in text if not unicodedata.category(c).startswith("P")).split())


def incose(artifact):
    for rule, (pattern, reason) in RULES.items():
        for hit in re.finditer(pattern, artifact["text"], re.I):
            yield issue("INCOSE", rule, [artifact["id"]], reason, hit[0])


def issue(group, rule, ids, message, fragment=""):
    return {"group": group, "rule": rule, "ids": ids, "message": message, "fragment": fragment}


def shacl(context):
    graph = Graph()
    for source_id in context["sources"]:
        graph.add((EX[source_id], RDF.type, EX.Source))
        graph.add((EX[source_id], EX.id, Literal(source_id)))
    for artifact in context["artifacts"].values():
        node = EX[artifact["id"]]
        graph.add((node, RDF.type, EX.Artifact))
        origin = artifact.get("origin") or {}
        values = {**artifact, "originType": origin.get("type"), "originRef": origin.get("ref")}
        for key in ("text", "title", "kind", "category", "status", "originType", "originRef"):
            if values.get(key) is not None:
                graph.add((node, EX[key], Literal(values[key])))
    for edge in context["links"]:
        graph.add((EX[edge["origin"]], EX.traces, EX[edge["target"]]))
    conforms, report, _ = validate(graph, shacl_graph=str(SHAPES))
    if not conforms:
        for result in report.subjects(RDF.type, SH.ValidationResult):
            node = str(report.value(result, SH.focusNode)).removeprefix(str(EX))
            prop = str(report.value(result, SH.resultPath) or "contexto").removeprefix(str(EX))
            yield issue("SHACL", prop, [node], str(report.value(result, SH.resultMessage)))


def syntax_errors(kind, text):
    if kind == "Arquitectura":
        _, errors = sysmlpy.parse(text)
        return errors
    if kind == "Prueba":
        try:
            feature = Parser().parse(text).get("feature") or {}
        except CompositeParserException as error:
            return [str(error)]
        for child in feature.get("children", []):
            for entry in child.get("rule", {}).get("children", [child]):
                steps = (entry.get("scenario") or {}).get("steps", [])
                keywords = {step["keyword"].strip() for step in steps}
                if {GIVEN, WHEN, THEN} <= keywords:
                    return []
        return ["Incluye al menos un escenario con Dado, Cuando y Entonces."]
    return []


PLURAL = {
    "Necesidad": "Las necesidades",
    "Requisito": "Los requisitos",
    "Arquitectura": "Las arquitecturas",
    "Prueba": "Las pruebas",
}


def duplicate_key(artifact):
    """Clave de comparación: mismo tipo, misma categoría y mismo texto normalizado."""
    return artifact["kind"], artifact.get("category"), normalize(artifact["text"])


def duplicates(elements):
    grouped = defaultdict(list)
    for artifact in elements:
        if artifact.get("status") == "Rechazado":
            continue
        key = duplicate_key(artifact)
        if key[2]:
            grouped[key].append(artifact["id"])
    for (kind, _, text), ids in grouped.items():
        if len(ids) > 1:
            yield issue(
                "Consistencia",
                "Duplicado",
                ids,
                f"{PLURAL.get(kind, 'Los artefactos')} tienen el mismo texto normalizado.",
                text,
            )


POLARITY = re.compile(r"^(.*?)\b(?:el sistema\s+)?(no\s+)?(?:deberá|debe)\s+(no\s+)?(.+)$", re.I)
BOUND = re.compile(r"^(.+?)\s+(?:en\s+)?(?:un\s+)?(mínimo|máximo)\s+de\s+(\d+(?:[.,]\d+)?)\s*(\w+)$")


def contradictions(context):
    polarity, bounds = defaultdict(list), defaultdict(list)
    for artifact in approved(context).values():
        match = POLARITY.fullmatch(artifact["text"].strip().rstrip("."))
        if not match:
            continue
        condition, before, after, action = match.groups()
        polarity[(normalize(condition), normalize(action))].append(
            (artifact["id"], bool(before or after))
        )
        bound = BOUND.fullmatch(action.casefold())
        if bound and not (before or after):
            action, direction, number, unit = bound.groups()
            key = (normalize(condition), normalize(action), unit)
            bounds[key].append((artifact["id"], direction, float(number.replace(",", "."))))
    for items in polarity.values():
        for (left, first), (right, second) in combinations(items, 2):
            if first != second:
                yield issue(
                    "Consistencia",
                    "Contradicción",
                    [left, right],
                    "La misma acción se exige y se prohíbe bajo la misma condición.",
                )
    for items in bounds.values():
        minimums = [(key, value) for key, direction, value in items if direction == "mínimo"]
        maximums = [(key, value) for key, direction, value in items if direction == "máximo"]
        for left, minimum in minimums:
            for right, maximum in maximums:
                if minimum > maximum:
                    yield issue(
                        "Consistencia",
                        "Contradicción",
                        [left, right],
                        f"El mínimo {minimum:g} supera el máximo {maximum:g} para la misma magnitud y unidad.",
                    )


def pattern(artifact):
    """El requisito debe expresar una obligación del sistema con el patrón de la guía de estilo."""
    if not REQUIREMENT.match(artifact["text"].strip()):
        yield issue(
            "INCOSE",
            "Patrón",
            [artifact["id"]],
            "Redacta el requisito con el patrón «[Cuando/Mientras <condición>,] el sistema deberá "
            "<verbo> <objeto>».",
            artifact["text"].strip()[:60],
        )


def report(context):
    artifacts = context["artifacts"].values()
    requirements = [artifact for artifact in artifacts if artifact["kind"] == "Requisito"]
    findings = [finding for artifact in requirements for finding in incose(artifact)]
    findings.extend(finding for artifact in requirements for finding in pattern(artifact))
    findings.extend(shacl(context))
    findings.extend(duplicates(artifacts))
    findings.extend(contradictions(context))
    for artifact in artifacts:
        for error in syntax_errors(artifact["kind"], artifact["text"]):
            kind = "SysML v2" if artifact["kind"] == "Arquitectura" else "Gherkin"
            findings.append(issue("Sintaxis", kind, [artifact["id"]], error))
    return {
        "findings": findings,
        "artifacts": len(context["artifacts"]),
        "requirements": len(requirements),
    }
