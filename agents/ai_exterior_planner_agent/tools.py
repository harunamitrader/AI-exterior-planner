from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ai_revision_utils import AI_MARKDOWN_FILES, ai_layout_path, ai_markdown_path, revision_to_ai_version
PROJECT_TYPES = {"new", "renovation", "partial", "unknown"}


def project_root() -> Path:
    return PROJECT_ROOT


def _resolve_case_dir(case_dir: str) -> Path:
    path = Path(case_dir)
    if not path.is_absolute():
        path = project_root() / path
    return path


def _run_script(script_name: str, args: list[str]) -> dict[str, Any]:
    root = project_root()
    script_path = root / "scripts" / script_name
    if not script_path.exists():
        return {
            "ok": False,
            "error": f"Script not found: {script_path}",
        }

    completed = subprocess.run(
        [sys.executable, str(script_path), *args],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    return {
        "ok": completed.returncode == 0,
        "returncode": completed.returncode,
        "stdout": completed.stdout.strip(),
        "stderr": completed.stderr.strip(),
    }


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def _public_path(path: Path) -> str:
    return str(path.resolve())


def create_exterior_case(
    case_id: str,
    name: str,
    region: str = "未設定",
    project_type: str = "unknown",
    base_dir: str = "cases",
) -> str:
    """Create a new exterior planning case folder using scripts/case_init.py."""
    if project_type not in PROJECT_TYPES:
        return json.dumps(
            {
                "ok": False,
                "error": f"project_type must be one of {sorted(PROJECT_TYPES)}",
            },
            ensure_ascii=False,
        )

    result = _run_script(
        "case_init.py",
        [
            "--case-id",
            case_id,
            "--name",
            name,
            "--region",
            region,
            "--project-type",
            project_type,
            "--base-dir",
            base_dir,
        ],
    )
    case_dir = _resolve_case_dir(str(Path(base_dir) / case_id))
    result["case_dir"] = _public_path(case_dir)
    return json.dumps(result, ensure_ascii=False, indent=2)


def read_exterior_case_state(case_dir: str) -> str:
    """Read working/hearing-state.json from a case folder."""
    case_path = _resolve_case_dir(case_dir)
    state_path = case_path / "working" / "hearing-state.json"
    if not state_path.exists():
        return json.dumps(
            {
                "ok": False,
                "error": f"hearing-state.json not found: {state_path}",
            },
            ensure_ascii=False,
        )

    state = _read_json(state_path)
    return json.dumps(
        {
            "ok": True,
            "case_dir": _public_path(case_path),
            "state": state,
        },
        ensure_ascii=False,
        indent=2,
    )


def read_image_index(case_dir: str) -> str:
    """Read working/image-index.json from a case folder."""
    case_path = _resolve_case_dir(case_dir)
    index_path = case_path / "working" / "image-index.json"
    if not index_path.exists():
        return json.dumps(
            {
                "ok": False,
                "error": f"image-index.json not found: {index_path}",
            },
            ensure_ascii=False,
        )
    return json.dumps(
        {
            "ok": True,
            "case_dir": _public_path(case_path),
            "image_index": _read_json(index_path),
        },
        ensure_ascii=False,
        indent=2,
    )


def refresh_case_image_index(case_dir: str) -> str:
    """Scan inputs/photos and inputs/site-plan and refresh working/image-index.json."""
    case_path = _resolve_case_dir(case_dir)
    result = _run_script("refresh_image_index.py", ["--case-dir", _public_path(case_path), "--json"])
    refreshed: dict[str, Any] | None = None
    if result.get("stdout"):
        try:
            refreshed = json.loads(str(result["stdout"]))
        except json.JSONDecodeError:
            refreshed = None
    return json.dumps(
        {
            "ok": bool(result.get("ok")),
            "case_dir": _public_path(case_path),
            "image_index_refresh": refreshed,
            "script": result,
        },
        ensure_ascii=False,
        indent=2,
    )


def export_exterior_proposal(case_dir: str) -> str:
    """Generate proposal markdown files for a case."""
    case_path = _resolve_case_dir(case_dir)
    result = _run_script("export_proposal.py", ["--case-dir", _public_path(case_path)])
    result["outputs_dir"] = _public_path(case_path / "outputs")
    result["expected_files"] = [
        _public_path(case_path / "outputs" / filename)
        for filename in (
            "hearing-summary.md",
            "plan-a.md",
            "plan-b.md",
            "plan-c.md",
            "work-items.md",
            "image-prompts.md",
            "proposal.md",
        )
    ]
    return json.dumps(result, ensure_ascii=False, indent=2)


def generate_exterior_svg_plan(case_dir: str, output: str = "outputs/plan-a.svg") -> str:
    """Generate a rough SVG plan from working/hearing-state.json."""
    case_path = _resolve_case_dir(case_dir)
    result = _run_script(
        "generate_svg_plan.py",
        [
            "--case-dir",
            _public_path(case_path),
            "--output",
            output,
        ],
    )
    output_path = Path(output)
    if not output_path.is_absolute():
        output_path = case_path / output_path
    result["svg_path"] = _public_path(output_path)
    return json.dumps(result, ensure_ascii=False, indent=2)


def run_exterior_pipeline(
    case_dir: str,
    versioned: bool = False,
    revision_version: int | None = None,
    ai_version: int | None = None,
) -> str:
    """Generate proposal markdown files and SVG plan for a case."""
    case_path = _resolve_case_dir(case_dir)
    args = ["--case-dir", _public_path(case_path), "--json"]
    if versioned:
        args.append("--versioned")
    if revision_version is not None:
        args.extend(["--revision-version", str(revision_version)])
        if ai_version is None:
            ai_version = revision_to_ai_version(revision_version)
    if ai_version is not None:
        args.extend(["--ai-version", str(ai_version)])
    result = _run_script("run_pipeline.py", args)
    pipeline_result: dict[str, Any] | None = None
    if result.get("stdout"):
        try:
            pipeline_result = json.loads(str(result["stdout"]))
        except json.JSONDecodeError:
            pipeline_result = None
    return json.dumps(
        {
            "ok": bool(result.get("ok")),
            "case_dir": _public_path(case_path),
            "pipeline": pipeline_result,
            "script": result,
        },
        ensure_ascii=False,
        indent=2,
    )


def validate_ai_intermediate_outputs(
    case_dir: str,
    strict: bool = False,
    ai_version: int | None = None,
    revision_version: int | None = None,
) -> str:
    """Validate AI-authored intermediate files under working/."""
    case_path = _resolve_case_dir(case_dir)
    args = ["--case-dir", _public_path(case_path), "--json"]
    if strict:
        args.append("--strict")
    if revision_version is not None and ai_version is None:
        ai_version = revision_to_ai_version(revision_version)
    if ai_version is not None:
        args.extend(["--ai-version", str(ai_version)])
    result = _run_script("validate_ai_outputs.py", args)
    validation_result: dict[str, Any] | None = None
    if result.get("stdout"):
        try:
            validation_result = json.loads(str(result["stdout"]))
        except json.JSONDecodeError:
            validation_result = None
    return json.dumps(
        {
            "ok": bool(result.get("ok")),
            "case_dir": _public_path(case_path),
            "validation": validation_result,
            "script": result,
        },
        ensure_ascii=False,
        indent=2,
    )


def summarize_reference_data(limit: int = 8) -> str:
    """Summarize available style, work item, and plant seed data."""
    root = project_root()
    references = {
        "styles": root / "references" / "style_presets.json",
        "work_items": root / "references" / "work_items.json",
        "plants": root / "references" / "japanese_plants_seed.json",
    }
    summary: dict[str, Any] = {"ok": True, "references": {}}

    for key, path in references.items():
        if not path.exists():
            summary["references"][key] = {
                "ok": False,
                "path": _public_path(path),
                "error": "not found",
            }
            continue
        values = json.loads(path.read_text(encoding="utf-8"))
        summary["references"][key] = {
            "ok": True,
            "path": _public_path(path),
            "count": len(values),
            "sample": values[:limit],
        }

    return json.dumps(summary, ensure_ascii=False, indent=2)


def save_ai_intermediate_artifact(
    case_dir: str,
    artifact_type: str,
    content: str,
    ai_version: int | None = None,
    revision_version: int | None = None,
) -> str:
    """Save AI-authored intermediate markdown into working/ai-*.md."""
    if artifact_type not in AI_MARKDOWN_FILES:
        return json.dumps(
            {
                "ok": False,
                "error": f"artifact_type must be one of {sorted(AI_MARKDOWN_FILES)}",
            },
            ensure_ascii=False,
        )

    case_path = _resolve_case_dir(case_dir)
    working_dir = case_path / "working"
    if not working_dir.exists():
        return json.dumps(
            {
                "ok": False,
                "error": f"working directory not found: {working_dir}",
            },
            ensure_ascii=False,
        )

    if revision_version is not None and ai_version is None:
        ai_version = revision_to_ai_version(revision_version)
    output_path = ai_markdown_path(working_dir, artifact_type, ai_version)
    _write_text(output_path, content)
    return json.dumps(
        {
            "ok": True,
            "artifact_type": artifact_type,
            "ai_version": ai_version,
            "path": _public_path(output_path),
        },
        ensure_ascii=False,
        indent=2,
    )


def save_ai_layout_plan(
    case_dir: str,
    layout_json: str,
    ai_version: int | None = None,
    revision_version: int | None = None,
) -> str:
    """Save AI-authored layout JSON into working/ai-layout-plan.json."""
    case_path = _resolve_case_dir(case_dir)
    working_dir = case_path / "working"
    if not working_dir.exists():
        return json.dumps(
            {
                "ok": False,
                "error": f"working directory not found: {working_dir}",
            },
            ensure_ascii=False,
        )

    try:
        layout = json.loads(layout_json)
    except json.JSONDecodeError as exc:
        return json.dumps(
            {
                "ok": False,
                "error": f"Invalid layout_json: {exc}",
            },
            ensure_ascii=False,
        )

    if revision_version is not None and ai_version is None:
        ai_version = revision_to_ai_version(revision_version)
    layout.pop("template_status", None)
    output_path = ai_layout_path(working_dir, ai_version)
    _write_json(output_path, layout)
    return json.dumps(
        {
            "ok": True,
            "ai_version": ai_version,
            "path": _public_path(output_path),
            "element_count": len(layout.get("elements", [])),
        },
        ensure_ascii=False,
        indent=2,
    )


def record_revision_request(
    case_dir: str,
    change_request: str,
    keep: str = "",
    change: str = "",
    do_not_change: str = "",
    needs_confirmation: str = "",
) -> str:
    """Record a user revision request through scripts/apply_revision.py."""
    case_path = _resolve_case_dir(case_dir)
    args = [
        "--case-dir",
        _public_path(case_path),
        "--change-request",
        change_request,
        "--json",
    ]
    if keep:
        args.extend(["--keep", keep])
    if change:
        args.extend(["--change", change])
    if do_not_change:
        args.extend(["--do-not-change", do_not_change])
    if needs_confirmation:
        args.extend(["--needs-confirmation", needs_confirmation])

    result = _run_script("apply_revision.py", args)
    revision_result: dict[str, Any] | None = None
    if result.get("stdout"):
        try:
            revision_result = json.loads(str(result["stdout"]))
        except json.JSONDecodeError:
            revision_result = None
    return json.dumps(
        {
            "ok": bool(result.get("ok")),
            "case_dir": _public_path(case_path),
            "revision": revision_result,
            "script": result,
        },
        ensure_ascii=False,
        indent=2,
    )


def render_revision_diff_markdown(case_dir: str, revision_version: int | None = None) -> str:
    """Render markdown diff between the previous AI intermediate outputs and the revision target version."""
    case_path = _resolve_case_dir(case_dir)
    args = ["--case-dir", _public_path(case_path)]
    if revision_version is not None:
        args.extend(["--revision-version", str(revision_version)])
    result = _run_script("render_revision_diff.py", args)
    return json.dumps(
        {
            "ok": bool(result.get("ok")),
            "case_dir": _public_path(case_path),
            "script": result,
        },
        ensure_ascii=False,
        indent=2,
    )
