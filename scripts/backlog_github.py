import csv
import json
import subprocess
from pathlib import Path

COLORS = {
    "especificacion": "477485",
    "funcionalidad": "0D765B",
    "calidad": "CCA458",
    "integracion": "775BA1",
    "devops": "283E6C",
}


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True)


def publish():
    with Path("docs/backlog.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="|"))
    for name, color in COLORS.items():
        gh("label", "create", name, "--color", color, "--force")
    current = json.loads(gh("api", "repos/{owner}/{repo}/milestones?state=all&per_page=100"))
    milestones = {row["title"] for row in current}
    for sprint in dict.fromkeys(row["sprint"] for row in rows):
        if sprint not in milestones:
            gh("api", "repos/{owner}/{repo}/milestones", "-f", f"title={sprint}")
    issues = json.loads(gh("issue", "list", "--state", "all", "--limit", "200", "--json", "title"))
    known = {row["title"].partition(" · ")[0] for row in issues}
    for row in rows:
        if row["id"] not in known:
            body = (
                f"**Requisitos** {row['requisitos']}\n\n**Criterio de aceptación** {row['aceptacion']}\n"
            )
            gh(
                "issue",
                "create",
                "--title",
                f"{row['id']} · {row['titulo']}",
                "--label",
                row["etiqueta"],
                "--milestone",
                row["sprint"],
                "--body",
                body,
            )


if __name__ == "__main__":
    publish()
