from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from ai_revision_utils import AI_MARKDOWN_FILES, ai_layout_path, ai_markdown_path, load_layout_if_ready, read_text_if_ready


AI_MARKDOWN_RULES = {
    "site_assessment": {
        "required_patterns": ["確定情報", "AI推定情報", "要確認情報", "保持"],
    },
    "hearing_questions": {
        "required_patterns": ["必須", "任意", "分かれば"],
    },
    "plan_options": {
        "required_patterns": ["A案", "B案", "C案"],
    },
    "work_items": {
        "required_patterns": ["工事項目"],
    },
    "image_prompts": {
        "required_patterns": ["日本語プロンプト", "変えてはいけない要素", "ネガティブ"],
    },
    "proposal_draft": {
        "required_patterns": ["免責"],
    },
}

UNSAFE_ASSERTION_PATTERNS = [
    {
        "pattern": r"施工できます|施工可能です|問題なく施工",
        "message": "施工可否を断定している可能性があります。",
    },
    {
        "pattern": r"法規適合|法的に問題ありません|条例上問題ありません",
        "message": "法規・条例適合を断定している可能性があります。",
    },
    {
        "pattern": r"境界は確定|境界確定済み|隣地境界は確実",
        "message": "境界を断定している可能性があります。",
    },
    {
        "pattern": r"排水(は|も)?問題ありません|排水勾配は十分|水はけは保証",
        "message": "排水を断定している可能性があります。",
    },
    {
        "pattern": r"構造上問題ありません|安全性は問題ありません|強度は十分",
        "message": "構造安全性を断定している可能性があります。",
    },
    {
        "pattern": r"見積(金額)?は[0-9０-９,，]+円|総額[0-9０-９,，]+円",
        "message": "見積金額を確定している可能性があります。",
    },
]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate AI-authored intermediate outputs for a case.")
    parser.add_argument("--case-dir", required=True, help="Case directory containing working/ AI outputs.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON result.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as failures.",
    )
    parser.add_argument(
        "--ai-version",
        type=int,
        default=None,
        help="AI intermediate artifact version to validate, such as 2 for ai-*-v2 files.",
    )
    return parser


def resolve_case_dir(case_dir: str) -> Path:
    path = Path(case_dir)
    if not path.is_absolute():
        path = Path.cwd() / path
    return path


def add_issue(issues: list[dict[str, Any]], severity: str, path: Path | None, message: str) -> None:
    issues.append(
        {
            "severity": severity,
            "path": str(path.resolve()) if path else None,
            "message": message,
        }
    )


def validate_required_patterns(path: Path, text_value: str, patterns: list[str], issues: list[dict[str, Any]]) -> None:
    for pattern in patterns:
        if pattern not in text_value:
            add_issue(issues, "warning", path, f"必須セクションまたは語句 `{pattern}` が見つかりません。")


def validate_unsafe_assertions(path: Path, text_value: str, issues: list[dict[str, Any]]) -> None:
    for item in UNSAFE_ASSERTION_PATTERNS:
        if re.search(item["pattern"], text_value):
            add_issue(issues, "warning", path, item["message"])


def validate_markdown_files(case_dir: Path, issues: list[dict[str, Any]], ai_version: int | None = None) -> list[str]:
    working_dir = case_dir / "working"
    completed: list[str] = []
    for key, filename in AI_MARKDOWN_FILES.items():
        candidate_paths = [ai_markdown_path(working_dir, key, ai_version)]
        if ai_version not in (None, 1):
            candidate_paths.append(ai_markdown_path(working_dir, key))
        ready_path: Path | None = None
        text_value: str | None = None
        for path in candidate_paths:
            text_value = read_text_if_ready(path)
            if text_value:
                ready_path = path
                break
        if ready_path is None:
            path = candidate_paths[0]
            add_issue(issues, "warning", path, "AI中間成果物ファイルがありません。")
            continue
        completed.append(key)
        validate_required_patterns(ready_path, text_value, AI_MARKDOWN_RULES[key]["required_patterns"], issues)
        validate_unsafe_assertions(ready_path, text_value, issues)
    return completed


def int_like(value: Any) -> bool:
    return isinstance(value, int) or (isinstance(value, float) and value.is_integer())


def validate_rect_element(path: Path, element: dict[str, Any], index: int, issues: list[dict[str, Any]]) -> None:
    for key in ("x", "y", "width", "height"):
        if not int_like(element.get(key)):
            add_issue(issues, "error", path, f"elements[{index}] の `{key}` が数値ではありません。")


def validate_circle_element(path: Path, element: dict[str, Any], index: int, issues: list[dict[str, Any]]) -> None:
    for key in ("cx", "cy", "r"):
        if not int_like(element.get(key)):
            add_issue(issues, "error", path, f"elements[{index}] の `{key}` が数値ではありません。")


def validate_layout(case_dir: Path, issues: list[dict[str, Any]], ai_version: int | None = None) -> bool:
    working_dir = case_dir / "working"
    candidate_paths = [ai_layout_path(working_dir, ai_version)]
    if ai_version not in (None, 1):
        candidate_paths.append(ai_layout_path(working_dir))
    path = candidate_paths[0]
    layout = None
    for candidate in candidate_paths:
        if not candidate.exists():
            continue
        layout = load_layout_if_ready(candidate)
        if layout is not None:
            path = candidate
            break
    if layout is None and not path.exists():
        add_issue(issues, "warning", path, "AIレイアウトJSONがありません。")
        return False
    if layout is None:
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            add_issue(issues, "error", path, f"AIレイアウトJSONの構文エラー: {exc}")
            return False
        add_issue(issues, "warning", path, "AIレイアウトJSONがテンプレートのままです。")
        return False

    for key in ("canvas", "site", "road", "elements"):
        if key not in layout:
            add_issue(issues, "error", path, f"AIレイアウトJSONに `{key}` がありません。")

    elements = layout.get("elements")
    if not isinstance(elements, list):
        add_issue(issues, "error", path, "`elements` が配列ではありません。")
        return False
    if not elements:
        add_issue(issues, "warning", path, "`elements` が空です。")
        return True

    has_locked = False
    has_needs_confirmation = False
    for index, element in enumerate(elements):
        if not isinstance(element, dict):
            add_issue(issues, "error", path, f"elements[{index}] がオブジェクトではありません。")
            continue
        if not element.get("kind"):
            add_issue(issues, "error", path, f"elements[{index}] に `kind` がありません。")
        if not element.get("label"):
            add_issue(issues, "warning", path, f"elements[{index}] に `label` がありません。")
        if not element.get("reason"):
            add_issue(issues, "warning", path, f"elements[{index}] に配置理由 `reason` がありません。")
        shape = element.get("shape", "rect")
        if shape == "circle":
            validate_circle_element(path, element, index, issues)
        elif shape == "rect":
            validate_rect_element(path, element, index, issues)
        else:
            add_issue(issues, "error", path, f"elements[{index}] の `shape` が `rect` / `circle` 以外です。")
        has_locked = has_locked or bool(element.get("locked"))
        has_needs_confirmation = has_needs_confirmation or bool(element.get("needs_confirmation"))

    if not has_locked:
        add_issue(issues, "warning", path, "`locked: true` の保持要素がありません。")
    if not has_needs_confirmation:
        add_issue(issues, "warning", path, "`needs_confirmation: true` の要確認要素がありません。")
    return True


def validate_case(case_dir: Path, strict: bool = False, ai_version: int | None = None) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    if not case_dir.exists():
        add_issue(issues, "error", case_dir, "案件フォルダが存在しません。")
    working_dir = case_dir / "working"
    if not working_dir.exists():
        add_issue(issues, "error", working_dir, "workingフォルダが存在しません。")
    hearing_state = working_dir / "hearing-state.json"
    if not hearing_state.exists():
        add_issue(issues, "error", hearing_state, "hearing-state.json がありません。")
    else:
        try:
            json.loads(hearing_state.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            add_issue(issues, "error", hearing_state, f"hearing-state.json の構文エラー: {exc}")

    completed = []
    layout_ready = False
    if not any(issue["severity"] == "error" for issue in issues):
        completed = validate_markdown_files(case_dir, issues, ai_version=ai_version)
        layout_ready = validate_layout(case_dir, issues, ai_version=ai_version)

    errors = [issue for issue in issues if issue["severity"] == "error"]
    warnings = [issue for issue in issues if issue["severity"] == "warning"]
    ok = not errors and (not strict or not warnings)
    return {
        "ok": ok,
        "strict": strict,
        "ai_version": ai_version,
        "case_dir": str(case_dir.resolve()),
        "completed_ai_markdown": completed,
        "layout_ready": layout_ready,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "issues": issues,
    }


def print_human_result(result: dict[str, Any]) -> None:
    status = "OK" if result["ok"] else "NG"
    print(f"AI output validation: {status}")
    print(f"Case: {result['case_dir']}")
    print(f"Completed AI markdown: {', '.join(result['completed_ai_markdown']) or 'none'}")
    print(f"Layout ready: {result['layout_ready']}")
    print(f"Errors: {result['error_count']}")
    print(f"Warnings: {result['warning_count']}")
    if result["issues"]:
        print("")
        print("Issues:")
        for issue in result["issues"]:
            path = issue["path"] or "-"
            print(f"- [{issue['severity']}] {path}: {issue['message']}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    case_dir = resolve_case_dir(args.case_dir)
    result = validate_case(case_dir, strict=args.strict, ai_version=args.ai_version)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human_result(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
