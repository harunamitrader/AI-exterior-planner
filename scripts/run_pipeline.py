from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from ai_revision_utils import revision_to_ai_version
from export_proposal import export_case
from generate_svg_plan import generate_svg_file
from validate_ai_outputs import validate_case


PROPOSAL_OUTPUTS = (
    "hearing-summary.md",
    "plan-a.md",
    "plan-b.md",
    "plan-c.md",
    "work-items.md",
    "image-prompts.md",
    "proposal.md",
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the local AI-exterior-planner output pipeline for a case."
    )
    parser.add_argument(
        "--case-dir",
        required=True,
        help="Case directory containing inputs/, working/, and outputs/.",
    )
    parser.add_argument(
        "--svg-output",
        default="outputs/plan-a.svg",
        help="Output SVG path relative to the case directory. Defaults to outputs/plan-a.svg.",
    )
    parser.add_argument(
        "--skip-svg",
        action="store_true",
        help="Generate markdown proposal files only.",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate AI-authored intermediate outputs before export.",
    )
    parser.add_argument(
        "--strict-validation",
        action="store_true",
        help="Treat validation warnings as failures. Implies --validate.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON result.",
    )
    parser.add_argument(
        "--versioned",
        action="store_true",
        help="Write versioned output files and record them in working/artifacts.json.",
    )
    parser.add_argument(
        "--revision-version",
        type=int,
        default=None,
        help="Revision version to associate with artifact records.",
    )
    parser.add_argument(
        "--ai-version",
        type=int,
        default=None,
        help="AI intermediate artifact version to prefer. Defaults to revision_version + 1 when revision_version is set.",
    )
    return parser


def resolve_case_dir(case_dir: str) -> Path:
    path = Path(case_dir)
    if not path.is_absolute():
        path = Path.cwd() / path
    return path


def resolve_case_output(case_dir: Path, output: str) -> Path:
    path = Path(output)
    if not path.is_absolute():
        path = case_dir / path
    return path


def ensure_case_dir(case_dir: Path) -> None:
    if not case_dir.exists():
        raise FileNotFoundError(f"Case directory not found: {case_dir}")
    state_path = case_dir / "working" / "hearing-state.json"
    if not state_path.exists():
        raise FileNotFoundError(f"Missing hearing state: {state_path}")


def run_pipeline(
    case_dir: Path,
    svg_output: str,
    skip_svg: bool = False,
    validate: bool = False,
    strict_validation: bool = False,
    versioned: bool = False,
    revision_version: int | None = None,
    ai_version: int | None = None,
) -> dict[str, Any]:
    ensure_case_dir(case_dir)
    effective_ai_version = ai_version
    if effective_ai_version is None and revision_version is not None:
        effective_ai_version = revision_to_ai_version(revision_version)
    validation_result = None
    if validate or strict_validation:
        validation_result = validate_case(case_dir, strict=strict_validation, ai_version=effective_ai_version)
        if not validation_result["ok"]:
            return {
                "ok": False,
                "case_dir": str(case_dir.resolve()),
                "generated_files": [],
                "missing_files": [],
                "svg_path": None,
                "validation": validation_result,
            }

    export_result = export_case(
        case_dir,
        versioned=versioned,
        revision_version=revision_version,
        ai_version=effective_ai_version,
    )
    artifact_version = export_result.get("version")
    generated = [Path(path) for path in export_result["generated_files"]]
    svg_path: Path | None = None
    svg_result = None
    if not skip_svg:
        svg_result = generate_svg_file(
            case_dir,
            output=svg_output,
            versioned=versioned,
            artifact_version=artifact_version if versioned else None,
            revision_version=revision_version,
            ai_version=effective_ai_version,
        )
        svg_path = Path(svg_result["svg_path"])
        generated.append(svg_path)

    missing = [path for path in generated if not path.exists()]
    return {
        "ok": not missing,
        "case_dir": str(case_dir.resolve()),
        "generated_files": [str(path.resolve()) for path in generated],
        "missing_files": [str(path.resolve()) for path in missing],
        "svg_path": str(svg_path.resolve()) if svg_path else None,
        "validation": validation_result,
        "versioned": versioned,
        "ai_version": effective_ai_version,
        "artifact_version": artifact_version,
        "export": export_result,
        "svg": svg_result,
    }


def print_human_result(result: dict[str, Any]) -> None:
    print(f"Pipeline completed: {result['case_dir']}")
    print("")
    print("Generated files:")
    for path in result["generated_files"]:
        print(f"- {path}")
    if result["missing_files"]:
        print("")
        print("Missing files:")
        for path in result["missing_files"]:
            print(f"- {path}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    case_dir = resolve_case_dir(args.case_dir)
    result = run_pipeline(
        case_dir,
        args.svg_output,
        args.skip_svg,
        args.validate,
        args.strict_validation,
        args.versioned,
        args.revision_version,
        args.ai_version,
    )

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human_result(result)

    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
