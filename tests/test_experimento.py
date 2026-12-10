import importlib.util
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


experimento = load("experimento")
evaluar = load("evaluar")
T0 = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)


def test_timer_pairs_intervals_and_rejects_open_or_orphan_events(tmp_path):
    experimento.record_time(tmp_path, "chat", "generacion", "inicio", instant=T0)
    with pytest.raises(ValueError, match="abierto"):
        experimento.record_time(tmp_path, "chat", "generacion", "inicio", instant=T0)
    with pytest.raises(ValueError, match="Intervalos sin cerrar"):
        experimento.totals(tmp_path)
    experimento.record_time(tmp_path, "chat", "generacion", "fin", instant=T0 + timedelta(minutes=5))
    experimento.record_time(tmp_path, "chat", "generacion", "manual", seconds=60)
    with pytest.raises(ValueError, match="No hay"):
        experimento.record_time(tmp_path, "chat", "revision", "fin")
    with pytest.raises(ValueError, match="segundos"):
        experimento.record_time(tmp_path, "chat", "revision", "manual")
    assert experimento.totals(tmp_path)["chat"]["generacion"] == 360


def test_requirements_need_sources_and_model(tmp_path, store, demo):
    texts = tmp_path / "chat.txt"
    texts.write_text("El sistema deberá registrar la humedad.\n\n", encoding="utf-8")
    with pytest.raises(ValueError, match="--fuentes"):
        experimento.record_requirements(tmp_path, "chat", texts, model="m")
    with pytest.raises(ValueError, match="--modelo"):
        experimento.record_requirements(tmp_path, "chat", texts, [texts])
    context = store.root / demo / "context.json"
    record = experimento.record_requirements(tmp_path, "asistente", context, model="m")
    sources = store.read(demo)["sources"].values()
    assert record["sha256_fuentes"] == sorted(row["sha256"] for row in sources)
    assert record["requisitos"] and all(text for text in record["requisitos"])


def run_arms(tmp_path, store, demo):
    folder = tmp_path / "registro"
    folder.mkdir()
    source = tmp_path / "fuente.md"
    source.write_bytes(next(iter(store.read(demo)["sources"].values()))["text"].encode())
    context = json.loads((store.root / demo / "context.json").read_text())
    for row in context["sources"].values():
        row["sha256"] = experimento.digest(source)
    (tmp_path / "context.json").write_text(json.dumps(context))
    experimento.record_requirements(folder, "asistente", tmp_path / "context.json", model="m-1")
    for arm in ("chat", "manual"):
        texts = tmp_path / f"{arm}.txt"
        texts.write_text("El sistema deberá ser rápido.\nEl sistema deberá avisar.\n")
        experimento.record_requirements(folder, arm, texts, [source], "m-1" if arm == "chat" else "")
    for arm, minutes in (("asistente", 10), ("chat", 30), ("manual", 90)):
        experimento.record_time(folder, arm, "generacion", "manual", seconds=minutes * 60)
    return folder, context


def test_blind_sheet_consolidation_and_evaluation(tmp_path, store, demo):
    folder, context = run_arms(tmp_path, store, demo)
    total = experimento.blind_sheet(folder, seed=7)
    with pytest.raises(ValueError, match="sobrescribe"):
        experimento.blind_sheet(folder, seed=7)
    rows = experimento.read_rows(folder / experimento.SHEET, delimiter="|")
    assert len(rows) == total and "asistente" not in (folder / experimento.SHEET).read_text()
    with pytest.raises(ValueError, match="entero"):
        experimento.consolidate(folder)
    for row in rows:
        row["defectos_experto"] = "1"
    experimento.write_rows(folder / experimento.SHEET, experimento.SHEET_FIELDS, rows, "|")
    with pytest.raises(ValueError, match="evidencia"):
        experimento.consolidate(folder)
    for row in rows:
        row["evidencia"] = "Falta el criterio medible."
    experimento.write_rows(folder / experimento.SHEET, experimento.SHEET_FIELDS, rows, "|")
    data, warnings = experimento.consolidate(folder)
    assert "chat/revision sin tiempo registrado" in warnings
    report = evaluar.evaluate(data, context)
    assert report["brazos"]["asistente"]["tiempo_s"] == 600
    assert report["comparativas"]["manual"]["reduccion_tiempo_pct"] == pytest.approx(88.89)
    assert set(report["criterios"]) >= {"hipotesis_defectos_frente_chat_y_manual"}


def test_evaluation_rejects_different_models_or_sources(tmp_path, store, demo):
    folder, context = run_arms(tmp_path, store, demo)
    experimento.blind_sheet(folder, seed=1)
    rows = experimento.read_rows(folder / experimento.SHEET, delimiter="|")
    for row in rows:
        row["defectos_experto"] = "0"
    experimento.write_rows(folder / experimento.SHEET, experimento.SHEET_FIELDS, rows, "|")
    data, _ = experimento.consolidate(folder)
    data["chat"]["modelo"] = "otro"
    with pytest.raises(ValueError, match="mismo modelo"):
        evaluar.evaluate(data, context)
    data["chat"]["modelo"] = "m-1"
    data["manual"]["sha256_fuentes"] = ["0" * 64]
    with pytest.raises(ValueError, match="mismas fuentes"):
        evaluar.evaluate(data, context)


def test_cli_writes_measurements(tmp_path, store, demo, capsys):
    folder, _ = run_arms(tmp_path, store, demo)
    experimento.main(["--dir", str(folder), "hoja", "--semilla", "3"])
    rows = experimento.read_rows(folder / experimento.SHEET, delimiter="|")
    for row in rows:
        row["defectos_experto"] = "0"
    experimento.write_rows(folder / experimento.SHEET, experimento.SHEET_FIELDS, rows, "|")
    experimento.main(["--dir", str(folder), "tiempo", "chat", "revision", "inicio"])
    experimento.main(["--dir", str(folder), "tiempo", "chat", "revision", "fin"])
    experimento.main(["--dir", str(folder), "consolidar"])
    assert (folder / "mediciones.json").exists()
    assert "Mediciones escritas" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        experimento.main(["--dir", str(folder), "tiempo", "chat", "revision", "fin"])
