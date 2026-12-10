"""Registro del experimento comparativo (P6-08, RNF-CAL-01).

Ayuda a obtener evidencia real para `scripts/evaluar.py`: cronometra cada fase de cada
brazo, guarda los requisitos producidos con la huella de las fuentes y el modelo usados,
prepara una hoja de revisión ciega para la persona experta y consolida todo en
`mediciones.json`. No genera ni estima mediciones: solo registra las que se toman.
"""

import argparse
import csv
import hashlib
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

from ingenieria.validation import incose

ARMS = ("asistente", "chat", "manual")
PHASES = ("generacion", "revision", "correccion")
TIMES = "tiempos.csv"
SHEET = "hoja_revision.csv"
KEY = "clave.json"
TIME_FIELDS = ("brazo", "fase", "evento", "instante", "segundos")
SHEET_FIELDS = ("codigo", "texto", "reglas_automaticas", "defectos_experto", "evidencia")


def now():
    return datetime.now(timezone.utc)


def read_rows(path, delimiter=","):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def write_rows(path, fields, rows, delimiter=","):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter=delimiter)
        writer.writeheader()
        writer.writerows(rows)


def open_interval(rows, arm, phase):
    start = None
    for row in rows:
        if (row["brazo"], row["fase"]) == (arm, phase) and row["evento"] in ("inicio", "fin"):
            start = row if row["evento"] == "inicio" else None
    return start


def record_time(folder, arm, phase, event, seconds=None, instant=None):
    path = folder / TIMES
    rows = read_rows(path)
    pending = open_interval(rows, arm, phase)
    instant = instant or now()
    row = {"brazo": arm, "fase": phase, "evento": event, "instante": instant.isoformat()}
    if event == "inicio" and pending:
        raise ValueError(f"Ya hay un intervalo abierto para {arm}/{phase}; regístralo con «fin».")
    if event == "fin":
        if not pending:
            raise ValueError(f"No hay un «inicio» abierto para {arm}/{phase}.")
        seconds = (instant - datetime.fromisoformat(pending["instante"])).total_seconds()
    if event == "manual" and (seconds is None or seconds <= 0):
        raise ValueError("El registro manual requiere --segundos mayor que cero.")
    row["segundos"] = "" if seconds is None else round(seconds, 1)
    write_rows(path, TIME_FIELDS, [*rows, row])
    return row


def totals(folder):
    rows = read_rows(folder / TIMES)
    result = {arm: dict.fromkeys(PHASES, 0.0) for arm in ARMS}
    for row in rows:
        if row["evento"] in ("fin", "manual"):
            result[row["brazo"]][row["fase"]] += float(row["segundos"])
    open_ones = [f"{a}/{p}" for a in ARMS for p in PHASES if open_interval(rows, a, p)]
    if open_ones:
        raise ValueError("Intervalos sin cerrar: " + ", ".join(open_ones))
    return result


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def texts_from(path):
    if path.suffix == ".json":
        context = json.loads(path.read_text(encoding="utf-8"))
        texts = [
            row["text"]
            for row in context["artifacts"].values()
            if row["kind"] == "Requisito" and row["status"] == "Aprobado"
        ]
        return texts, sorted(row["sha256"] for row in context["sources"].values())
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip()], None


def record_requirements(folder, arm, path, sources=(), model=""):
    texts, hashes = texts_from(Path(path))
    if sources:
        hashes = sorted(digest(source) for source in sources)
    if not texts:
        raise ValueError("No se encontraron requisitos (en un contexto solo cuentan los aprobados).")
    if not hashes:
        raise ValueError("Indica con --fuentes los archivos entregados a este brazo.")
    if arm != "manual" and not model.strip():
        raise ValueError("Los brazos asistente y chat requieren --modelo con el modelo y versión.")
    record = {"brazo": arm, "modelo": model.strip(), "sha256_fuentes": hashes, "requisitos": texts}
    target = folder / f"requisitos_{arm}.json"
    target.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return record


def load_arms(folder):
    missing = [arm for arm in ARMS if not (folder / f"requisitos_{arm}.json").exists()]
    if missing:
        raise ValueError("Faltan los requisitos de: " + ", ".join(missing))
    return {
        arm: json.loads((folder / f"requisitos_{arm}.json").read_text(encoding="utf-8")) for arm in ARMS
    }


def blind_sheet(folder, seed):
    if (folder / SHEET).exists():
        raise ValueError("La hoja de revisión ya existe; no se sobrescribe la revisión experta.")
    arms = load_arms(folder)
    items = [(arm, index, text) for arm in ARMS for index, text in enumerate(arms[arm]["requisitos"])]
    random.Random(seed).shuffle(items)
    rows, key = [], {}
    for number, (arm, index, text) in enumerate(items, 1):
        code = f"R-{number:03d}"
        rules = sorted({hit["rule"] for hit in incose({"id": code, "text": text})})
        rows.append(dict(zip(SHEET_FIELDS, (code, text, " ".join(rules), "", ""))))
        key[code] = {"brazo": arm, "indice": index}
    write_rows(folder / SHEET, SHEET_FIELDS, rows, delimiter="|")
    (folder / KEY).write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    return len(rows)


def expert_counts(folder):
    key = json.loads((folder / KEY).read_text(encoding="utf-8"))
    counts = {}
    for row in read_rows(folder / SHEET, delimiter="|"):
        value = row["defectos_experto"].strip()
        if not value.isdigit():
            raise ValueError(f"{row['codigo']}: falta un entero no negativo en defectos_experto.")
        if int(value) and not row["evidencia"].strip():
            raise ValueError(f"{row['codigo']}: cada defecto experto requiere evidencia.")
        place = key[row["codigo"]]
        counts[(place["brazo"], place["indice"])] = int(value)
    return counts


def consolidate(folder):
    arms, seconds, counts = load_arms(folder), totals(folder), expert_counts(folder)
    warnings, data = [], {}
    for arm in ARMS:
        texts = arms[arm]["requisitos"]
        if any((arm, index) not in counts for index in range(len(texts))):
            raise ValueError(f"La hoja de revisión no cubre todos los requisitos de {arm}.")
        warnings += [
            f"{arm}/{phase} sin tiempo registrado" for phase in PHASES if not seconds[arm][phase]
        ]
        data[arm] = {
            "modelo": arms[arm]["modelo"],
            "sha256_fuentes": arms[arm]["sha256_fuentes"],
            "tiempo_s": {phase: round(seconds[arm][phase]) for phase in PHASES},
            "requisitos": [
                {"texto": text, "defectos_experto": counts[(arm, index)]}
                for index, text in enumerate(texts)
            ],
        }
    return data, warnings


def build_parser():
    parser = argparse.ArgumentParser(description="Registrar el experimento comparativo")
    parser.add_argument("--dir", type=Path, default=Path("experimento/registro"))
    commands = parser.add_subparsers(dest="orden", required=True)
    timer = commands.add_parser("tiempo", help="cronometrar una fase de un brazo")
    timer.add_argument("brazo", choices=ARMS)
    timer.add_argument("fase", choices=PHASES)
    timer.add_argument("evento", choices=("inicio", "fin", "manual"))
    timer.add_argument("--segundos", type=float, help="solo con «manual»: duración medida aparte")
    reqs = commands.add_parser("requisitos", help="guardar los requisitos producidos por un brazo")
    reqs.add_argument("brazo", choices=ARMS)
    reqs.add_argument("archivo", type=Path, help="context.json del asistente o texto, uno por línea")
    reqs.add_argument("--fuentes", type=Path, nargs="*", default=())
    reqs.add_argument("--modelo", default="")
    sheet = commands.add_parser("hoja", help="crear la hoja de revisión ciega")
    sheet.add_argument("--semilla", type=int, default=None)
    commands.add_parser("consolidar", help="escribir mediciones.json para scripts/evaluar.py")
    return parser


def run(args):
    args.dir.mkdir(parents=True, exist_ok=True)
    if args.orden == "tiempo":
        row = record_time(args.dir, args.brazo, args.fase, args.evento, args.segundos)
        return f"{row['brazo']}/{row['fase']}: {row['evento']} {row['segundos']}".rstrip()
    if args.orden == "requisitos":
        record = record_requirements(args.dir, args.brazo, args.archivo, args.fuentes, args.modelo)
        return f"{len(record['requisitos'])} requisitos guardados para {args.brazo}."
    if args.orden == "hoja":
        seed = args.semilla if args.semilla is not None else random.SystemRandom().randrange(10**9)
        return f"Hoja ciega con {blind_sheet(args.dir, seed)} requisitos en {args.dir / SHEET}."
    data, warnings = consolidate(args.dir)
    for warning in warnings:
        print(f"Aviso: {warning}", file=sys.stderr)
    target = args.dir / "mediciones.json"
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return f"Mediciones escritas en {target}."


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        print(run(args))
    except (ValueError, KeyError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
