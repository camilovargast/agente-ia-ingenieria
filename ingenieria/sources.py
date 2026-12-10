import hashlib
from io import BytesIO
from pathlib import Path, PureWindowsPath
from xml.etree import ElementTree
from zipfile import ZipFile

from pypdf import PdfReader

from .domain import Problem, now

FORMATS = {".pdf", ".txt", ".md", ".docx"}
MAX_BYTES = 10 * 1024 * 1024
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def docx_text(data):
    with ZipFile(BytesIO(data)) as archive:
        entry = archive.getinfo("word/document.xml")
        if entry.file_size > 32 * 1024 * 1024:
            raise Problem("El documento DOCX expandido supera 32 MiB.")
        root = ElementTree.fromstring(archive.read(entry))
    return "\n".join(
        "".join(node.text or "" for node in para.iter(WORD + "t")) for para in root.iter(WORD + "p")
    )


def extract(store, project_id, filename, data):
    name = Path(PureWindowsPath(filename).name).name
    extension = Path(name).suffix.lower()
    if extension not in FORMATS:
        raise Problem("Formato no admitido. Formatos válidos: PDF, TXT, MD y DOCX.", 415)
    if len(data) > MAX_BYTES:
        raise Problem("La fuente supera el máximo de 10 MiB.", 413)
    digest = hashlib.sha256(data).hexdigest()
    source_id = f"FUE-{digest[:16]}"
    if any(row["sha256"] == digest for row in store.read(project_id)["sources"].values()):
        raise Problem("Fuente duplicada. El contenido coincide con una fuente registrada.", 409)
    try:
        if extension == ".pdf":
            pdf = PdfReader(BytesIO(data))
            if pdf.is_encrypted and not pdf.decrypt(""):
                raise Problem("El PDF requiere contraseña.")
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        elif extension == ".docx":
            text = docx_text(data)
        else:
            try:
                text = data.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = data.decode("cp1252")
    except Problem:
        raise
    except Exception as error:
        raise Problem(
            "No se pudo leer el documento. Comprueba que el formato sea válido.", 422
        ) from error
    text = text.replace("\x00", "").strip()
    source = {
        "id": source_id,
        "filename": name,
        "format": extension[1:].upper(),
        "sha256": digest,
        "size": len(data),
        "date": now(),
        "status": "Disponible" if text else "Sin texto extraíble",
        "text": text,
        "characters": len(text),
    }
    with store.write(project_id) as context:
        registered = context["sources"]
        if any(row["sha256"] == digest for row in registered.values()):
            raise Problem("Fuente duplicada. El contenido coincide con una fuente registrada.", 409)
        if source_id in registered:
            source_id = f"FUE-{digest}"
            source["id"] = source_id
        registered[source_id] = source
    return summary(source)


def summary(source):
    return {key: value for key, value in source.items() if key != "text"}


def line_of(text, quote):
    index = text.find(quote) if quote else -1
    return text.count("\n", 0, index) + 1 if index >= 0 else None


def locations(context):
    """Archivo y línea de la cita que respalda cada artefacto con origen en una fuente."""
    result = {}
    for artifact in context["artifacts"].values():
        origin = artifact["origin"]
        source = context["sources"].get(origin["ref"]) if origin["type"] == "fuente" else None
        if source:
            result[artifact["id"]] = {
                "file": source["filename"],
                "line": line_of(source["text"], artifact.get("evidence")),
            }
    return result
