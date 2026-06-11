from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA = "ai-exterior-planner.artifacts.v1"


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def artifacts_path(case_dir: Path) -> Path:
    return case_dir / "working" / "artifacts.json"


def load_artifacts(case_dir: Path) -> dict[str, Any]:
    path = artifacts_path(case_dir)
    if not path.exists():
        return {
            "schema": SCHEMA,
            "case_dir": str(case_dir.resolve()),
            "artifacts": [],
        }
    data = read_json(path)
    data.setdefault("schema", SCHEMA)
    data.setdefault("case_dir", str(case_dir.resolve()))
    data.setdefault("artifacts", [])
    return data


def artifact_id_from_filename(filename: str) -> str:
    return Path(filename).stem


def versioned_filename(filename: str, version: int) -> str:
    path = Path(filename)
    return f"{path.stem}-v{version}{path.suffix}"


def next_artifact_version(case_dir: Path, artifact_ids: list[str]) -> int:
    data = load_artifacts(case_dir)
    max_version = 0
    wanted = set(artifact_ids)
    for artifact in data.get("artifacts", []):
        if artifact.get("id") not in wanted:
            continue
        try:
            max_version = max(max_version, int(artifact.get("version", 0)))
        except (TypeError, ValueError):
            continue
    return max_version + 1


def relative_to_case(case_dir: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(case_dir.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def record_artifacts(
    case_dir: Path,
    entries: list[dict[str, Any]],
    revision_version: int | None = None,
    notes: str = "",
) -> dict[str, Any]:
    data = load_artifacts(case_dir)
    created_at = datetime.now(timezone.utc).isoformat()
    for entry in entries:
        record = {
            "id": entry["id"],
            "version": entry["version"],
            "path": relative_to_case(case_dir, entry["path"]),
            "created_at": created_at,
            "source": entry.get("source", []),
            "revision_version": revision_version,
            "notes": notes or entry.get("notes", ""),
        }
        data["artifacts"].append(record)
    write_json(artifacts_path(case_dir), data)
    return data
