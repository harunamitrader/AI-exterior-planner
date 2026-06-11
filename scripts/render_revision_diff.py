from __future__ import annotations

import argparse
import json
from pathlib import Path

from apply_revision import revision_diff_markdown
from ai_revision_utils import revision_to_ai_version


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Render revision diff markdown for versioned AI intermediate outputs.")
    parser.add_argument("--case-dir", required=True, help="Case directory containing working/revisions.json.")
    parser.add_argument(
        "--revision-version",
        type=int,
        default=None,
        help="Revision version to render. Defaults to the latest recorded revision.",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Optional output path. Defaults to working/revision-diff-vN.md.",
    )
    return parser


def resolve_case_dir(case_dir: str) -> Path:
    path = Path(case_dir)
    if not path.is_absolute():
        path = Path.cwd() / path
    return path


def load_revisions(case_dir: Path) -> dict:
    revisions_path = case_dir / "working" / "revisions.json"
    if not revisions_path.exists():
        raise FileNotFoundError(f"revisions.json not found: {revisions_path}")
    return json.loads(revisions_path.read_text(encoding="utf-8"))


def find_revision(data: dict, revision_version: int | None) -> dict:
    revisions = data.get("revisions", [])
    if not revisions:
        raise ValueError("revisions.json に修正指示がありません。")
    if revision_version is None:
        return revisions[-1]
    for revision in revisions:
        if revision.get("version") == revision_version:
            return revision
    raise ValueError(f"revision version not found: {revision_version}")


def render_revision_diff(case_dir: Path, revision_version: int | None = None, output: str | None = None) -> dict:
    data = load_revisions(case_dir)
    revision = find_revision(data, revision_version)
    resolved_revision_version = int(revision["version"])
    next_ai_version = int(revision.get("next_ai_version") or revision_to_ai_version(resolved_revision_version))
    if output:
        output_path = Path(output)
        if not output_path.is_absolute():
            output_path = case_dir / output_path
    else:
        output_path = case_dir / "working" / f"revision-diff-v{resolved_revision_version}.md"
    output_path.write_text(
        revision_diff_markdown(case_dir, resolved_revision_version, next_ai_version),
        encoding="utf-8",
        newline="\n",
    )
    return {
        "ok": True,
        "case_dir": str(case_dir.resolve()),
        "revision_version": resolved_revision_version,
        "next_ai_version": next_ai_version,
        "output_path": str(output_path.resolve()),
    }


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    case_dir = resolve_case_dir(args.case_dir)
    result = render_revision_diff(case_dir, revision_version=args.revision_version, output=args.output)
    print(f"Rendered revision diff: {result['output_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
