import argparse
import json
from pathlib import Path

from ingenieria.trace import trace
from ingenieria.validation import incose

ARMS = ("asistente", "chat", "manual")


def measure(arm):
    requirements = arm["requisitos"]
    if not requirements or any(not row["texto"].strip() for row in requirements):
        raise ValueError("Cada brazo requiere requisitos revisados con texto.")
    experts = [row["defectos_experto"] for row in requirements]
    seconds = arm["tiempo_s"]
    durations = [seconds[phase] for phase in ("generacion", "revision", "correccion")]
    if any(not isinstance(value, int) or value < 0 for value in experts):
        raise ValueError("Registra defectos expertos adicionales como enteros no negativos.")
    if (
        any(not isinstance(value, (int, float)) or value < 0 for value in durations)
        or sum(durations) <= 0
    ):
        raise ValueError("Registra los tiempos medidos de generación, revisión y corrección.")
    defects = sum(
        sum(1 for _ in incose({"id": str(index), "text": row["texto"]})) + expert
        for index, (row, expert) in enumerate(zip(requirements, experts))
    )
    return {
        "requisitos": len(requirements),
        "defectos": defects,
        "defectos_por_requisito": defects / len(requirements),
        "tiempo_s": sum(durations),
    }


def reduction(value, baseline):
    return round(100 * (baseline - value) / baseline, 2) if baseline else None


def evaluate(data, context):
    if data["asistente"]["modelo"] != data["chat"]["modelo"] or not data["chat"]["modelo"].strip():
        raise ValueError("El chat y el asistente deben emplear el mismo modelo identificado.")
    signatures = {tuple(sorted(data[arm]["sha256_fuentes"])) for arm in ARMS}
    active = tuple(sorted(source["sha256"] for source in context["sources"].values()))
    if not active or signatures != {active}:
        raise ValueError("Los tres brazos deben usar las mismas fuentes del proyecto base.")
    results = {arm: measure(data[arm]) for arm in ARMS}
    assisted = results["asistente"]
    comparisons = {
        arm: {
            "reduccion_defectos_pct": reduction(
                assisted["defectos_por_requisito"], results[arm]["defectos_por_requisito"]
            ),
            "reduccion_tiempo_pct": reduction(assisted["tiempo_s"], results[arm]["tiempo_s"]),
        }
        for arm in ("chat", "manual")
    }
    defect_reduction = comparisons["chat"]["reduccion_defectos_pct"]
    completeness = trace(context)["complete"]
    return {
        "brazos": results,
        "comparativas": comparisons,
        "cadenas": completeness,
        "criterios": {
            "RNF-CAL-01": None if defect_reduction is None else defect_reduction >= 40,
            "RNF-CAL-02": completeness["percent"] >= 90,
            "hipotesis_defectos_frente_chat_y_manual": all(
                row["reduccion_defectos_pct"] is not None and row["reduccion_defectos_pct"] >= 40
                for row in comparisons.values()
            ),
            "hipotesis_tiempo_frente_chat_y_manual": all(
                row["reduccion_tiempo_pct"] >= 50 for row in comparisons.values()
            ),
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Calcular resultados de la evaluación comparativa")
    parser.add_argument("mediciones", type=Path)
    parser.add_argument("contexto", type=Path)
    args = parser.parse_args()
    try:
        report = evaluate(json.loads(args.mediciones.read_text()), json.loads(args.contexto.read_text()))
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
