from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path


PROJECT_TYPES = {"new", "renovation", "partial", "unknown"}

AI_MARKDOWN_TEMPLATES = (
    "ai-site-assessment.md",
    "ai-hearing-questions.md",
    "ai-plan-options.md",
    "ai-work-items.md",
    "ai-image-prompts.md",
    "ai-proposal-draft.md",
)

DEFAULT_IMAGE_INDEX = {
    "schema": "ai-exterior-planner.image-index.v1",
    "case_dir": "",
    "case_id": "",
    "updated_at": None,
    "assets": [],
}


DEFAULT_PLAN_LAYOUT = {
    "canvas": {
        "width": 1000,
        "height": 720,
    },
    "site": {
        "x": 90,
        "y": 100,
        "width": 600,
        "height": 520,
        "label": "敷地外形（仮）",
    },
    "road": {
        "x": 90,
        "y": 620,
        "width": 600,
        "height": 62,
        "label": "道路",
    },
    "elements": [
        {
            "kind": "house",
            "shape": "rect",
            "x": 350,
            "y": 125,
            "width": 285,
            "height": 215,
            "label": "建物",
        },
        {
            "kind": "entrance",
            "shape": "rect",
            "x": 465,
            "y": 330,
            "width": 62,
            "height": 22,
            "label": "玄関",
        },
        {
            "kind": "parking",
            "shape": "rect",
            "x": 115,
            "y": 430,
            "width": 215,
            "height": 165,
            "label": "駐車 1",
            "sub_label": "普通車想定",
            "needs_confirmation": True,
        },
        {
            "kind": "parking",
            "shape": "rect",
            "x": 335,
            "y": 430,
            "width": 175,
            "height": 165,
            "label": "駐車 2",
            "sub_label": "軽想定",
            "needs_confirmation": True,
        },
        {
            "kind": "approach",
            "shape": "rect",
            "x": 455,
            "y": 352,
            "width": 80,
            "height": 242,
            "label": "アプローチ",
            "sub_label": "歩きやすさ優先",
        },
        {
            "kind": "garden",
            "shape": "rect",
            "x": 115,
            "y": 150,
            "width": 200,
            "height": 250,
            "label": "庭整理",
            "sub_label": "防草・砂利/植栽帯",
            "needs_confirmation": True,
        },
        {
            "kind": "planting",
            "shape": "circle",
            "cx": 560,
            "cy": 385,
            "r": 28,
            "label": "既存植栽 残し",
        },
        {
            "kind": "privacy",
            "shape": "rect",
            "x": 102,
            "y": 112,
            "width": 18,
            "height": 485,
            "label": "ほどよい目隠し",
            "sub_label": "フェンス/植栽",
        },
        {
            "kind": "gate",
            "shape": "rect",
            "x": 545,
            "y": 570,
            "width": 75,
            "height": 34,
            "label": "門まわり",
            "sub_label": "宅配/照明 任意",
        },
        {
            "kind": "utility",
            "shape": "circle",
            "cx": 640,
            "cy": 585,
            "r": 14,
            "label": "桝・メーター 要確認",
            "needs_confirmation": True,
        },
    ],
}


DEFAULT_AI_LAYOUT_PLAN = {
    "template_status": "template",
    "canvas": {
        "width": 1000,
        "height": 720,
    },
    "site": {
        "x": 90,
        "y": 100,
        "width": 600,
        "height": 520,
        "label": "敷地外形（AI作成後に更新）",
        "locked": True,
        "source": "site_plan",
        "confidence": 0.0,
    },
    "road": {
        "x": 90,
        "y": 620,
        "width": 600,
        "height": 62,
        "label": "道路（AI作成後に更新）",
        "locked": True,
        "source": "site_plan",
        "confidence": 0.0,
    },
    "elements": [],
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create a local case folder for AI-exterior-planner."
    )
    parser.add_argument("--case-id", required=True, help="Case folder name, e.g. case-001.")
    parser.add_argument("--name", required=True, help="Human-readable case name.")
    parser.add_argument("--region", default="未設定", help="Region label, e.g. Kanto.")
    parser.add_argument(
        "--project-type",
        default="unknown",
        choices=sorted(PROJECT_TYPES),
        help="new, renovation, partial, or unknown.",
    )
    parser.add_argument(
        "--base-dir",
        default="cases",
        help="Base directory for cases. Defaults to ./cases.",
    )
    return parser


def write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


def write_json(path: Path, data: dict) -> None:
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def template_root() -> Path:
    return Path(__file__).resolve().parents[1] / "templates"


def write_ai_working_templates(working_dir: Path) -> None:
    root = template_root()
    for filename in AI_MARKDOWN_TEMPLATES:
        template_path = root / filename
        if not template_path.exists():
            continue
        write_text(working_dir / filename, template_path.read_text(encoding="utf-8"))


def create_case(args: argparse.Namespace) -> Path:
    root = Path.cwd()
    base_dir = Path(args.base_dir)
    if not base_dir.is_absolute():
        base_dir = root / base_dir

    case_dir = base_dir / args.case_id
    if case_dir.exists():
        raise FileExistsError(f"Case already exists: {case_dir}")

    input_photos = case_dir / "inputs" / "photos"
    input_site_plan = case_dir / "inputs" / "site-plan"
    working_dir = case_dir / "working"
    outputs_dir = case_dir / "outputs"

    for directory in (input_photos, input_site_plan, working_dir, outputs_dir):
        directory.mkdir(parents=True, exist_ok=False)

    today = date.today().isoformat()

    request_md = f"""# 要望メモ

## 案件情報

- 案件ID: {args.case_id}
- 案件名: {args.name}
- 地域: {args.region}
- 工事種別: {args.project_type}
- 作成日: {today}

## 要望

ここに施主の要望を自然文で書く。

例:

- 駐車場を2台分に広げたい
- 雑草対策をしたい
- 玄関まわりをすっきりさせたい
- 目隠しも少しほしい

## 分かっている情報

- 駐車台数:
- 車種:
- 予算感:
- 残したいもの:
- 撤去したいもの:
- 好みのテイスト:

## 分からない情報

- 敷地寸法:
- 高低差:
- 排水:
- 境界:
"""

    hearing_state = {
        "case_id": args.case_id,
        "name": args.name,
        "region": args.region,
        "project_type": args.project_type,
        "created_at": today,
        "inputs": {
            "request": "inputs/request.md",
            "photos": "inputs/photos/",
            "site_plan": "inputs/site-plan/",
        },
        "confirmed": [],
        "inferred": [],
        "needs_confirmation": [],
        "questions": {
            "required": [],
            "optional": [],
            "if_known": [],
        },
        "plans": [],
        "plan_layout": DEFAULT_PLAN_LAYOUT,
    }

    assumptions = {
        "case_id": args.case_id,
        "notes": [
            "AI推定情報は確定情報として扱わない。",
            "寸法、境界、高低差、排水、法規、構造安全性は現地確認が必要。",
        ],
    }
    image_index = dict(DEFAULT_IMAGE_INDEX)
    image_index["case_dir"] = str(case_dir.resolve())
    image_index["case_id"] = args.case_id

    write_text(case_dir / "inputs" / "request.md", request_md)
    write_json(working_dir / "hearing-state.json", hearing_state)
    write_json(working_dir / "assumptions.json", assumptions)
    write_json(working_dir / "image-index.json", image_index)
    write_ai_working_templates(working_dir)
    write_json(working_dir / "ai-layout-plan.json", DEFAULT_AI_LAYOUT_PLAN)
    write_text(
        working_dir / "extracted-site-notes.md",
        "# 現況整理メモ\n\n## 確定情報\n\n-\n\n## AI推定情報\n\n-\n\n## 要確認情報\n\n-\n",
    )
    write_text(outputs_dir / ".gitkeep", "")

    return case_dir


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        case_dir = create_case(args)
    except FileExistsError as exc:
        parser.error(str(exc))
        return 2

    print(f"Created case: {case_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
