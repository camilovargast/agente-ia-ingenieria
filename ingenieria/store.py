import fcntl
import json
import os
import re
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

from .domain import Problem, now


class Store:
    """One snapshot per project. Writers serialize and replace it atomically."""

    def __init__(self, root):
        self.root = Path(root).resolve()

    def path(self, project_id):
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", project_id):
            raise Problem("El proyecto indicado no existe.", 404)
        path = self.root / project_id
        if path.is_symlink():
            raise Problem("El proyecto indicado no existe.", 404)
        return path

    def read(self, project_id):
        path = self.path(project_id) / "context.json"
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError as error:
            raise Problem("El proyecto indicado no existe.", 404) from error

    @staticmethod
    def _save(path, context):
        temporary = path / ".context.tmp"
        with temporary.open("w", encoding="utf-8") as handle:
            json.dump(context, handle, ensure_ascii=False, separators=(",", ":"))
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(path / "context.json")

    @contextmanager
    def write(self, project_id):
        path = self.path(project_id)
        if not (path / "context.json").is_file():
            raise Problem("El proyecto indicado no existe.", 404)
        with (path / ".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            context = self.read(project_id)
            yield context
            context["updated_at"] = now()
            context["revision"] += 1
            self._save(path, context)

    def create(self, data, project_id=None):
        project_id = project_id or f"proyecto-{uuid4().hex[:12]}"
        path = self.path(project_id)
        self.root.mkdir(parents=True, exist_ok=True)
        try:
            path.mkdir(mode=0o700)
        except FileExistsError as error:
            raise Problem("Ya existe un proyecto con ese identificador.", 409) from error
        context = {
            "id": project_id,
            **data.model_dump(),
            "created_at": now(),
            "updated_at": now(),
            "revision": 0,
            "sources": {},
            "artifacts": {},
            "links": [],
            "reviews": [],
        }
        self._save(path, context)
        return metadata(context)

    def projects(self):
        if not self.root.exists():
            return []
        projects = [
            metadata(self.read(path.name))
            for path in self.root.iterdir()
            if path.is_dir() and not path.is_symlink() and (path / "context.json").is_file()
        ]
        return sorted(
            projects, key=lambda project: (project["id"] != "invernadero", project["name"].lower())
        )


def metadata(context):
    return {
        key: context[key]
        for key in ("id", "name", "description", "engineer", "created_at", "updated_at", "revision")
    }


def local_store():
    return Store(os.environ.get("INGENIERIA_DATA", "data"))
