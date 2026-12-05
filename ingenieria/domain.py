from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Kind = Literal["Necesidad", "Requisito", "Arquitectura", "Prueba"]
Status = Literal["Propuesto", "Aprobado", "Rechazado"]
Category = Literal[
    "Necesidad", "Restricción", "Actor", "Arquitectura", "Diseño", "Verificación", "Validación"
]
Phase = Literal["fuentes", "requisitos", "arquitectura", "diseno", "verificacion", "validacion"]
KINDS = {"Necesidad": "NEC", "Requisito": "REQ", "Arquitectura": "ARQ", "Prueba": "PRU"}
CATEGORIES = {
    "Necesidad": ("Necesidad", "Restricción", "Actor"),
    "Requisito": (None,),
    "Arquitectura": ("Arquitectura", "Diseño"),
    "Prueba": ("Verificación", "Validación"),
}
LINKS = {("Necesidad", "Requisito"), ("Requisito", "Arquitectura"), ("Requisito", "Prueba")}


def now():
    return datetime.now(UTC).isoformat(timespec="milliseconds")


class Problem(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ProjectInput(Input):
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    engineer: str = Field(default="Equipo 6", min_length=1, max_length=100)


class ArtifactContent(Input):
    title: str = Field(min_length=1, max_length=130)
    text: str = Field(min_length=1, max_length=20000)


class ArtifactInput(ArtifactContent):
    kind: Kind
    category: Category | None = None
    engineer: str | None = Field(default=None, min_length=1, max_length=100)
    source_id: str | None = None


class Decision(Input):
    status: Literal["Aprobado", "Rechazado"]


class LinkInput(Input):
    origin: str
    target: str


class GenerateInput(Input):
    phase: Phase
    ids: list[str] = Field(default_factory=list, max_length=100)
    provider: Literal["demo", "copilot"] = "demo"


class ReviewInput(Input):
    provider: Literal["demo", "copilot"] = "demo"
