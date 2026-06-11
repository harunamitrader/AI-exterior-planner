from __future__ import annotations

import argparse
import difflib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ai_revision_utils import (
    AI_LAYOUT_FILENAME,
    AI_MARKDOWN_FILES,
    ai_layout_path,
    ai_markdown_path,
    previous_ai_version,
    revision_to_ai_version,
)


PROTECTED_KEYWORDS = (
    "建物",
    "建物外形",
    "玄関",
    "道路",
    "道路境界",
    "隣地境界",
    "境界",
    "桝",
    "雨水桝",
    "汚水桝",
    "量水器",
    "メーター",
    "ガスメーター",
    "高低差",
    "階段",
    "スロープ",
    "既存植栽",
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Record an AI-first revision request for a case.")
    parser.add_argument("--case-dir", required=True, help="Case directory containing working/ files.")
    parser.add_argument("--change-request", required=True, help="Original user revision request.")
    parser.add_argument("--keep", default="", help="Elements to keep, separated by semicolon or newline.")
    parser.add_argument("--change", default="", help="Elements to change, separated by semicolon or newline.")
    parser.add_argument("--do-not-change", default="", help="Elements that must not change, separated by semicolon or newline.")
    parser.add_argument("--needs-confirmation", default="", help="Items that need site/user confirmation.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON result.")
    return parser


def resolve_case_dir(case_dir: str) -> Path:
    path = Path(case_dir)
    if not path.is_absolute():
        path = Path.cwd() / path
    return path


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def split_items(value: str) -> list[str]:
    if not value.strip():
        return []
    normalized = value.replace("\r\n", "\n").replace("；", ";").replace("、", ";")
    items: list[str] = []
    for chunk in normalized.replace("\n", ";").split(";"):
        item = chunk.strip(" -\t")
        if item:
            items.append(item)
    return items


def load_layout(case_dir: Path) -> dict[str, Any] | None:
    ai_layout = case_dir / "working" / "ai-layout-plan.json"
    state_path = case_dir / "working" / "hearing-state.json"
    if ai_layout.exists():
        try:
            layout = read_json(ai_layout)
            if layout.get("template_status") != "template":
                return layout
        except json.JSONDecodeError:
            return None
    if state_path.exists():
        try:
            state = read_json(state_path)
            return state.get("plan_layout")
        except json.JSONDecodeError:
            return None
    return None


def previous_markdown_source_path(working_dir: Path, artifact_type: str, next_ai_version: int) -> Path:
    previous_version = previous_ai_version(next_ai_version)
    if previous_version is not None:
        previous_path = ai_markdown_path(working_dir, artifact_type, previous_version)
        if previous_path.exists():
            return previous_path
    return ai_markdown_path(working_dir, artifact_type)


def previous_layout_source_path(working_dir: Path, next_ai_version: int) -> Path:
    previous_version = previous_ai_version(next_ai_version)
    if previous_version is not None:
        previous_path = ai_layout_path(working_dir, previous_version)
        if previous_path.exists():
            return previous_path
    return ai_layout_path(working_dir)


def prepare_next_ai_outputs(case_dir: Path, next_ai_version: int) -> dict[str, Any]:
    working_dir = case_dir / "working"
    prepared: dict[str, Any] = {"ai_version": next_ai_version, "files": []}

    for artifact_type in AI_MARKDOWN_FILES:
        source_path = previous_markdown_source_path(working_dir, artifact_type, next_ai_version)
        target_path = ai_markdown_path(working_dir, artifact_type, next_ai_version)
        if not target_path.exists():
            if source_path.exists():
                write_text(target_path, read_text(source_path))
                status = "created_from_previous"
            else:
                write_text(target_path, "")
                status = "created_empty"
        else:
            status = "kept_existing"
        prepared["files"].append(
            {
                "artifact_type": artifact_type,
                "source_path": str(source_path.resolve()),
                "target_path": str(target_path.resolve()),
                "status": status,
            }
        )

    source_layout_path = previous_layout_source_path(working_dir, next_ai_version)
    target_layout_path = ai_layout_path(working_dir, next_ai_version)
    if not target_layout_path.exists():
        if source_layout_path.exists():
            target_layout_path.write_text(source_layout_path.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
            layout_status = "created_from_previous"
        else:
            target_layout_path.write_text(json.dumps({"template_status": "template", "elements": []}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            layout_status = "created_empty"
    else:
        layout_status = "kept_existing"
    prepared["files"].append(
        {
            "artifact_type": "layout_plan",
            "source_path": str(source_layout_path.resolve()),
            "target_path": str(target_layout_path.resolve()),
            "status": layout_status,
        }
    )
    return prepared


def diff_block(before_path: Path, after_path: Path) -> str:
    before_text = before_path.read_text(encoding="utf-8").splitlines() if before_path.exists() else []
    after_text = after_path.read_text(encoding="utf-8").splitlines() if after_path.exists() else []
    diff_lines = list(
        difflib.unified_diff(
            before_text,
            after_text,
            fromfile=before_path.name,
            tofile=after_path.name,
            lineterm="",
        )
    )
    if not diff_lines:
        return "差分なし"
    return "\n".join(diff_lines[:200])


def revision_diff_markdown(case_dir: Path, revision_version: int, next_ai_version: int) -> str:
    working_dir = case_dir / "working"
    lines = [
        f"# 改訂差分 v{revision_version}",
        "",
        f"- 修正指示バージョン: v{revision_version}",
        f"- AI中間成果物バージョン: v{next_ai_version}",
        "",
        "## 差分サマリー",
        "",
        "以下は、前版と改訂版AI中間成果物の差分比較です。",
        "",
    ]
    for artifact_type in AI_MARKDOWN_FILES:
        before_path = previous_markdown_source_path(working_dir, artifact_type, next_ai_version)
        after_path = ai_markdown_path(working_dir, artifact_type, next_ai_version)
        lines.extend(
            [
                f"## {after_path.name}",
                "",
                f"- 比較元: `{before_path.name}`",
                f"- 比較先: `{after_path.name}`",
                "",
                "```diff",
                diff_block(before_path, after_path),
                "```",
                "",
            ]
        )
    before_layout = previous_layout_source_path(working_dir, next_ai_version)
    after_layout = ai_layout_path(working_dir, next_ai_version)
    lines.extend(
        [
            f"## {after_layout.name}",
            "",
            f"- 比較元: `{before_layout.name}`",
            f"- 比較先: `{after_layout.name}`",
            "",
            "```diff",
            diff_block(before_layout, after_layout),
            "```",
            "",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def collect_locked_terms(layout: dict[str, Any] | None) -> list[str]:
    terms: list[str] = list(PROTECTED_KEYWORDS)
    if not layout:
        return terms

    for area_key in ("site", "road"):
        area = layout.get(area_key)
        if isinstance(area, dict) and area.get("locked"):
            label = str(area.get("label", "")).strip()
            if label:
                terms.append(label)

    for element in layout.get("elements", []) if isinstance(layout.get("elements"), list) else []:
        if not isinstance(element, dict) or not element.get("locked"):
            continue
        for key in ("label", "sub_label", "kind"):
            value = str(element.get(key, "")).strip()
            if value:
                terms.append(value)
    return sorted(set(terms), key=len, reverse=True)


def detect_warnings(change_request: str, change_items: list[str], locked_terms: list[str]) -> list[str]:
    text_value = " ".join([change_request, *change_items])
    warnings: list[str] = []
    for term in locked_terms:
        if term and term in text_value:
            warnings.append(f"`{term}` は保持条件または現地確認対象に関わる可能性があります。変更前に確認してください。")
    return warnings


def next_revision_version(revisions_path: Path) -> int:
    if not revisions_path.exists():
        return 1
    data = read_json(revisions_path)
    revisions = data.get("revisions", [])
    if not isinstance(revisions, list):
        return 1
    return len(revisions) + 1


def revision_markdown(revision: dict[str, Any]) -> str:
    def bullets(items: list[str]) -> str:
        return "\n".join(f"- {item}" for item in items) if items else "- 未設定"

    warnings = revision.get("warnings", [])
    next_ai_outputs = revision.get("next_ai_outputs", {})
    return f"""# 修正指示 v{revision["version"]}

## 元の修正指示

{revision["change_request"]}

## 残す要素

{bullets(revision["keep"])}

## 変える要素

{bullets(revision["change"])}

## 変えてはいけない要素

{bullets(revision["do_not_change"])}

## 要確認

{bullets(revision["needs_confirmation"])}

## 警告

{bullets(warnings)}

## AIへの改訂作業指示

- 既存のAI中間成果物を読み、上記の修正指示を反映した改訂案を作成する。
- 建物外形、玄関位置、道路境界、隣地境界、桝、量水器、既存植栽などの保持条件を勝手に変更しない。
- 保持条件に関わる修正は、提案として断定せず「要確認」に残す。
- 改訂後は、次版AI中間成果物を更新する。
- 既存成果物を上書きする前に、変更理由と要確認事項を明記する。

## 次に作るAI中間成果物候補

- `{next_ai_outputs.get("site_assessment", "-")}`
- `{next_ai_outputs.get("hearing_questions", "-")}`
- `{next_ai_outputs.get("plan_options", "-")}`
- `{next_ai_outputs.get("layout_plan", "-")}`
- `{next_ai_outputs.get("work_items", "-")}`
- `{next_ai_outputs.get("image_prompts", "-")}`
- `{next_ai_outputs.get("proposal_draft", "-")}`
"""


def record_revision(
    case_dir: Path,
    change_request: str,
    keep: list[str],
    change: list[str],
    do_not_change: list[str],
    needs_confirmation: list[str],
) -> dict[str, Any]:
    working_dir = case_dir / "working"
    if not working_dir.exists():
        raise FileNotFoundError(f"working directory not found: {working_dir}")

    revisions_path = working_dir / "revisions.json"
    version = next_revision_version(revisions_path)
    next_ai_version = revision_to_ai_version(version)
    layout = load_layout(case_dir)
    locked_terms = collect_locked_terms(layout)
    warnings = detect_warnings(change_request, change, locked_terms)
    prepared_ai_outputs = prepare_next_ai_outputs(case_dir, next_ai_version)
    diff_md_path = working_dir / f"revision-diff-v{version}.md"
    write_text(diff_md_path, revision_diff_markdown(case_dir, version, next_ai_version))

    revision = {
        "version": version,
        "next_ai_version": next_ai_version,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "recorded",
        "change_request": change_request,
        "keep": keep,
        "change": change,
        "do_not_change": do_not_change,
        "needs_confirmation": needs_confirmation,
        "warnings": warnings,
        "locked_terms_checked": locked_terms,
        "prepared_ai_outputs": prepared_ai_outputs["files"],
        "revision_diff_markdown": f"working/{diff_md_path.name}",
        "next_ai_outputs": {
            "site_assessment": f"working/{ai_markdown_path(working_dir, 'site_assessment', next_ai_version).name}",
            "hearing_questions": f"working/{ai_markdown_path(working_dir, 'hearing_questions', next_ai_version).name}",
            "plan_options": f"working/{ai_markdown_path(working_dir, 'plan_options', next_ai_version).name}",
            "layout_plan": f"working/{ai_layout_path(working_dir, next_ai_version).name}",
            "work_items": f"working/{ai_markdown_path(working_dir, 'work_items', next_ai_version).name}",
            "image_prompts": f"working/{ai_markdown_path(working_dir, 'image_prompts', next_ai_version).name}",
            "proposal_draft": f"working/{ai_markdown_path(working_dir, 'proposal_draft', next_ai_version).name}",
        },
    }

    if revisions_path.exists():
        data = read_json(revisions_path)
    else:
        data = {
            "case_dir": str(case_dir.resolve()),
            "schema": "ai-exterior-planner.revisions.v1",
            "revisions": [],
        }
    data.setdefault("revisions", []).append(revision)
    write_json(revisions_path, data)

    revision_md_path = working_dir / f"revision-v{version}.md"
    write_text(revision_md_path, revision_markdown(revision))

    return {
        "ok": True,
        "case_dir": str(case_dir.resolve()),
        "revisions_path": str(revisions_path.resolve()),
        "revision_markdown_path": str(revision_md_path.resolve()),
        "revision_diff_markdown_path": str(diff_md_path.resolve()),
        "revision": revision,
    }


def print_human_result(result: dict[str, Any]) -> None:
    revision = result["revision"]
    print(f"Recorded revision v{revision['version']}: {result['case_dir']}")
    print(f"Revisions JSON: {result['revisions_path']}")
    print(f"Revision markdown: {result['revision_markdown_path']}")
    print(f"Revision diff markdown: {result['revision_diff_markdown_path']}")
    if revision["warnings"]:
        print("")
        print("Warnings:")
        for warning in revision["warnings"]:
            print(f"- {warning}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    case_dir = resolve_case_dir(args.case_dir)
    result = record_revision(
        case_dir=case_dir,
        change_request=args.change_request,
        keep=split_items(args.keep),
        change=split_items(args.change),
        do_not_change=split_items(args.do_not_change),
        needs_confirmation=split_items(args.needs_confirmation),
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human_result(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
