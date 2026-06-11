from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any

from ai_revision_utils import AI_MARKDOWN_FILES, ai_markdown_path, read_text_if_ready
from artifact_utils import (
    artifact_id_from_filename,
    next_artifact_version,
    record_artifacts,
    versioned_filename,
)

DISCLAIMER = (
    "本資料はAIによる初回提案用のラフプランであり、施工図、見積書、法規確認、"
    "構造安全性確認、測量、排水設計の代替ではありません。\n\n"
    "寸法、境界、高低差、排水、法規、ブロック塀、土留め、擁壁、カーポート、"
    "電気工事、植栽の生育条件などは、必ず専門家による現地確認を行ってください。\n\n"
    "AI生成画像は完成イメージの参考であり、実際の仕上がり、寸法、施工可否を保証するものではありません。"
)

PLAN_PRESETS = [
    {
        "file": "plan-a.md",
        "title": "A案: 低予算・機能優先",
        "concept": "駐車スペース確保と雑草対策を優先し、既存要素を活かして工事項目を絞る。",
        "layout": "既存駐車場を拡張し、庭の一部を土間コンクリートまたは砂利敷きに置き換える。",
        "parking": "普通車1台と軽自動車1台の駐車を優先する。正確な寸法は現地確認が必要。",
        "approach": "玄関までの動線は歩きやすさを優先し、段差やぬかるみが出にくい仕上げを検討する。",
        "gate": "門まわりは既存利用を基本とし、必要最低限の表札・ポスト・照明改善に留める。",
        "screen": "道路からの視線が気になる位置だけ、低めのフェンスや植栽で補う。",
        "planting": "玄関横の残したい植栽を活かし、追加植栽は最小限にする。",
        "weed": "防草シート・砂利敷き・土間コンクリートを組み合わせ、管理面積を減らす。",
        "maintenance": "草取り面積を減らし、掃除しやすい舗装中心の構成にする。",
        "pros": ["費用を抑えやすい", "優先課題に集中できる", "工事範囲を段階化しやすい"],
        "cons": ["意匠性は控えめ", "目隠し効果は限定的", "将来追加工事が必要になる可能性がある"],
    },
    {
        "file": "plan-b.md",
        "title": "B案: バランス型",
        "concept": "駐車、雑草対策、玄関動線、ほどよい目隠しをバランスよく整える。",
        "layout": "駐車場拡張とアプローチを一体で計画し、庭の一部を管理しやすい植栽帯に整理する。",
        "parking": "2台分の駐車計画を軸にしつつ、乗降と玄関動線の干渉を確認する。",
        "approach": "玄関までの通路に舗装材や見切りを使い、歩行性と見た目を両立する。",
        "gate": "機能門柱、宅配ボックス、照明の追加を必要に応じて検討する。",
        "screen": "フェンスと常緑低木を組み合わせ、閉じすぎない目隠しにする。",
        "planting": "既存植栽を残しつつ、管理しやすい低木・下草を少量追加する。",
        "weed": "防草シート・砂利敷きと舗装を使い分け、水たまり箇所は排水確認を行う。",
        "maintenance": "舗装と植栽量のバランスを取り、日常管理の負担を抑える。",
        "pros": ["機能と見た目のバランスがよい", "施主の要望を広く拾える", "将来の追加にも対応しやすい"],
        "cons": ["A案より費用が上がりやすい", "素材選定で印象と金額が変わる", "排水確認が重要"],
    },
    {
        "file": "plan-c.md",
        "title": "C案: 意匠・快適性重視",
        "concept": "駐車機能を確保しながら、玄関まわりと道路側の見え方を整える。",
        "layout": "駐車場、アプローチ、門まわり、植栽を一体でデザインし、外観の印象を高める。",
        "parking": "2台駐車を確保しつつ、舗装目地や素材で単調にならない見せ方を検討する。",
        "approach": "アプローチに質感のある素材を使い、玄関までの誘導性を高める。",
        "gate": "機能門柱、宅配ボックス、照明、表札まわりをまとめて整える。",
        "screen": "目隠しフェンスと植栽を組み合わせ、道路からの視線をやわらげる。",
        "planting": "シンボルツリーや常緑低木を使い、ローメンテナンスでも印象が出る構成にする。",
        "weed": "見える部分は意匠性のある舗装や植栽帯、管理面は砂利・防草シートで整理する。",
        "maintenance": "管理しやすい樹種と舗装を選び、見た目と手入れのしやすさを両立する。",
        "pros": ["外観の印象を大きく改善できる", "目隠しと植栽の質が上がる", "満足度が高くなりやすい"],
        "cons": ["費用が上がりやすい", "素材と植栽選定に時間がかかる", "施工範囲が広がる可能性がある"],
    },
]


PROJECT_TYPE_LABELS = {
    "new": "新築外構",
    "renovation": "改修外構",
    "partial": "一部改修",
    "unknown": "未設定",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate proposal markdown files from a case folder."
    )
    parser.add_argument(
        "--case-dir",
        required=True,
        help="Case directory containing inputs/, working/, and outputs/.",
    )
    parser.add_argument(
        "--versioned",
        action="store_true",
        help="Write versioned output files such as proposal-v1.md and record them in working/artifacts.json.",
    )
    parser.add_argument(
        "--artifact-version",
        type=int,
        default=None,
        help="Explicit artifact version to use with --versioned.",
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
        help="AI intermediate artifact version to prefer, such as 2 for ai-plan-options-v2.md.",
    )
    return parser


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def output_path(outputs_dir: Path, filename: str, versioned: bool, version: int | None) -> Path:
    if versioned:
        if version is None:
            raise ValueError("version is required for versioned output")
        return outputs_dir / versioned_filename(filename, version)
    return outputs_dir / filename


def read_ai_files(case_dir: Path, ai_version: int | None = None) -> tuple[dict[str, str], list[str]]:
    working_dir = case_dir / "working"
    ai_files: dict[str, str] = {}
    used_sources: list[str] = []
    for key in AI_MARKDOWN_FILES:
        candidate_paths = [ai_markdown_path(working_dir, key, ai_version)]
        if ai_version not in (None, 1):
            candidate_paths.append(ai_markdown_path(working_dir, key))
        for path in candidate_paths:
            text_value = read_text_if_ready(path)
            if text_value:
                ai_files[key] = text_value
                used_sources.append(f"working/{path.name}")
                break
    return ai_files, used_sources


def ensure_disclaimer(text_value: str) -> str:
    if "施工図" in text_value and "測量" in text_value and "排水設計" in text_value:
        return text_value.rstrip() + "\n"
    return text_value.rstrip() + "\n\n## 免責\n\n" + DISCLAIMER + "\n"


def with_ai_source_note(title: str, body: str) -> str:
    return f"{body.rstrip()}\n\n---\n\n出典: AI中間成果物 `{title}` を整形。\n"


def render_ai_hearing_summary(state: dict[str, Any], ai_files: dict[str, str]) -> str:
    chunks = [
        "# ヒアリング要約",
        "",
        "## 案件情報",
        "",
        f"- 案件ID: {state.get('case_id', '未設定')}",
        f"- 案件名: {state.get('name', '未設定')}",
        f"- 地域: {state.get('region', '未設定')}",
        f"- 工事種別: {project_type_label(state.get('project_type', '未設定'))}",
        f"- 作成日: {date.today().isoformat()}",
        "",
    ]
    if ai_files.get("site_assessment"):
        chunks.extend(["## AI現況整理", "", ai_files["site_assessment"], ""])
    else:
        chunks.extend(["## 現況整理", "", render_hearing_summary(state), ""])
    if ai_files.get("hearing_questions"):
        chunks.extend(["## AIヒアリング質問", "", ai_files["hearing_questions"], ""])
    return "\n".join(chunks).rstrip() + "\n"


def split_ai_plan_sections(plan_options: str) -> dict[str, str]:
    markers = [
        ("plan-a.md", "## A案"),
        ("plan-b.md", "## B案"),
        ("plan-c.md", "## C案"),
    ]
    positions: list[tuple[str, str, int]] = []
    for filename, marker in markers:
        index = plan_options.find(marker)
        if index >= 0:
            positions.append((filename, marker, index))
    if len(positions) != 3:
        return {}
    positions.sort(key=lambda item: item[2])
    sections: dict[str, str] = {}
    for idx, (filename, marker, start) in enumerate(positions):
        end = positions[idx + 1][2] if idx + 1 < len(positions) else len(plan_options)
        body = plan_options[start:end].strip()
        title = marker.replace("##", "#", 1)
        sections[filename] = title + body[len(marker):] + "\n"
    return sections


def render_ai_proposal(state: dict[str, Any], ai_files: dict[str, str]) -> str:
    if ai_files.get("proposal_draft"):
        return ensure_disclaimer(ai_files["proposal_draft"])

    chunks = [
        "# 外構・造園ラフ提案資料",
        "",
        "## 1. 案件概要",
        "",
        f"- 案件ID: {state.get('case_id', '未設定')}",
        f"- 案件名: {state.get('name', '未設定')}",
        f"- 地域: {state.get('region', '未設定')}",
        f"- 工事種別: {project_type_label(state.get('project_type', '未設定'))}",
        f"- 作成日: {date.today().isoformat()}",
        "",
    ]
    if ai_files.get("site_assessment"):
        chunks.extend(["## 2. 現況整理", "", ai_files["site_assessment"], ""])
    if ai_files.get("hearing_questions"):
        chunks.extend(["## 3. ヒアリング事項", "", ai_files["hearing_questions"], ""])
    if ai_files.get("plan_options"):
        chunks.extend(["## 4. ラフプラン", "", ai_files["plan_options"], ""])
    if ai_files.get("work_items"):
        chunks.extend(["## 5. 工事項目", "", ai_files["work_items"], ""])
    if ai_files.get("image_prompts"):
        chunks.extend(["## 6. 画像生成用プロンプト概要", "", "詳細は `image-prompts.md` を参照。", ""])
    chunks.extend(["## 7. 免責", "", DISCLAIMER, ""])
    return "\n".join(chunks)


def bullets(items: list[str]) -> str:
    if not items:
        return "- 未設定"
    return "\n".join(f"- {item}" for item in items)


def case_text(state: dict[str, Any]) -> str:
    values: list[str] = [
        str(state.get("name", "")),
        str(state.get("region", "")),
        str(state.get("project_type", "")),
    ]
    for key in ("confirmed", "inferred", "needs_confirmation"):
        values.extend(str(item) for item in state.get(key, []))
    questions = state.get("questions", {})
    for items in questions.values():
        values.extend(str(item) for item in items)
    return " ".join(values)


def score_style(style: dict[str, Any], text_value: str) -> int:
    score = 0
    for key in ("name_ja", "notes"):
        value = str(style.get(key, ""))
        if value and value in text_value:
            score += 3
    for field in ("priority", "materials", "plants"):
        for value in style.get(field, []):
            value = str(value)
            if value and value in text_value:
                score += 2
    keyword_boosts = {
        "parking-first": ["駐車", "車", "普通車", "軽自動車"],
        "low-maintenance": ["雑草", "管理", "ローメンテナンス", "省管理", "防草"],
        "privacy-screen": ["目隠し", "視線", "道路", "隣地"],
        "simple-modern": ["シンプル", "モダン", "すっきり"],
        "wa-modern": ["和", "落ち着き", "自然石"],
        "natural": ["庭", "植栽", "ナチュラル", "やわらかい"],
    }
    for keyword in keyword_boosts.get(str(style.get("id", "")), []):
        if keyword in text_value:
            score += 3
    return score


def select_styles(styles: list[dict[str, Any]], state: dict[str, Any], limit: int = 3) -> list[dict[str, Any]]:
    text_value = case_text(state)
    ranked = sorted(
        styles,
        key=lambda style: (score_style(style, text_value), style.get("name_ja", "")),
        reverse=True,
    )
    return ranked[:limit]


def score_work_item(item: dict[str, Any], text_value: str) -> int:
    score = 0
    for key in ("name_ja", "category", "notes"):
        value = str(item.get(key, ""))
        if value and value in text_value:
            score += 3
    for value in item.get("check_points", []):
        value = str(value)
        if value and value in text_value:
            score += 1
    keyword_boosts = {
        "demolition": ["撤去", "古い", "芝", "花壇"],
        "excavation_disposal": ["撤去", "高低差", "勾配"],
        "concrete_driveway": ["駐車", "車", "土間", "コンクリート"],
        "expansion_joint": ["土間", "駐車", "目地"],
        "gravel": ["砂利", "雑草", "管理"],
        "weed_sheet": ["雑草", "防草", "管理"],
        "artificial_turf": ["人工芝", "庭", "雑草"],
        "interlocking": ["アプローチ", "歩きやすい", "舗装"],
        "tile_paving": ["アプローチ", "玄関", "歩きやすい"],
        "stone_paving": ["アプローチ", "玄関", "見た目"],
        "functional_gatepost": ["門", "玄関", "ポスト", "表札"],
        "delivery_box": ["宅配"],
        "carport": ["カーポート"],
        "cycle_port": ["自転車", "サイクル", "バイク"],
        "fence": ["目隠し", "視線", "フェンス", "境界"],
        "block_wall": ["ブロック", "境界", "塀"],
        "planting": ["植栽", "庭", "目隠し"],
        "soil_improvement": ["植栽", "土壌", "庭"],
        "lighting": ["照明", "夜間"],
        "drainage_adjustment": ["水たまり", "排水", "勾配"],
    }
    for keyword in keyword_boosts.get(str(item.get("id", "")), []):
        if keyword in text_value:
            score += 4
    return score


def select_work_items(work_items: list[dict[str, Any]], state: dict[str, Any], limit: int = 9) -> list[dict[str, Any]]:
    text_value = case_text(state)
    ranked = sorted(
        work_items,
        key=lambda item: (score_work_item(item, text_value), item.get("name_ja", "")),
        reverse=True,
    )
    selected = [item for item in ranked if score_work_item(item, text_value) > 0]
    if len(selected) < 5:
        fallback_ids = {
            "demolition",
            "concrete_driveway",
            "weed_sheet",
            "gravel",
            "fence",
            "planting",
        }
        selected.extend(item for item in work_items if item.get("id") in fallback_ids and item not in selected)
    return selected[:limit]


def numbered_questions(questions: dict[str, list[str]]) -> str:
    labels = [
        ("required", "必須"),
        ("optional", "任意"),
        ("if_known", "分かれば回答"),
    ]
    chunks = []
    for key, label in labels:
        items = questions.get(key, [])
        chunks.append(f"### {label}\n\n{bullets(items)}")
    return "\n\n".join(chunks)


def work_items_md(work_items: list[dict[str, Any]]) -> str:
    lines = ["# 工事項目リスト", ""]
    for item in work_items:
        check_points = "、".join(item.get("check_points", [])) or "要確認"
        lines.extend(
            [
                f"## {item.get('name_ja', item.get('id', '未設定'))}",
                "",
                f"- 目的: 初回提案における想定工事項目",
                f"- カテゴリ: {item.get('category', '未設定')}",
                f"- 確認項目: {check_points}",
                f"- 数量目安: {item.get('quantity_basis', '要確認')}",
                f"- 現地確認: 必要",
                f"- 注意点: {item.get('notes', '要確認')}",
                "",
            ]
        )
    lines.extend(["## 注意", "", "数量、範囲、施工可否、金額は現地確認後に確定する。", ""])
    return "\n".join(lines)


def project_type_label(value: str) -> str:
    return PROJECT_TYPE_LABELS.get(value, value or "未設定")


def render_hearing_summary(state: dict[str, Any]) -> str:
    return f"""# ヒアリング要約

## 案件情報

- 案件ID: {state.get('case_id', '未設定')}
- 案件名: {state.get('name', '未設定')}
- 地域: {state.get('region', '未設定')}
- 工事種別: {project_type_label(state.get('project_type', '未設定'))}
- 作成日: {date.today().isoformat()}

## 入力資料

- 要望文: {state.get('inputs', {}).get('request', '未設定')}
- 現況写真: {state.get('inputs', {}).get('photos', '未設定')}
- 現況平面図: {state.get('inputs', {}).get('site_plan', '未設定')}

## 確定情報

{bullets(state.get('confirmed', []))}

## AI推定情報

{bullets(state.get('inferred', []))}

## 要確認情報

{bullets(state.get('needs_confirmation', []))}

## まとめて確認したい質問

{numbered_questions(state.get('questions', {}))}
"""


def style_summary(styles: list[dict[str, Any]]) -> str:
    if not styles:
        return "- 未設定"
    lines = []
    for style in styles:
        priorities = "、".join(style.get("priority", [])) or "要確認"
        materials = "、".join(style.get("materials", [])) or "要確認"
        plants = "、".join(style.get("plants", [])) or "要確認"
        lines.append(
            f"- {style.get('name_ja', '未設定')}: 優先={priorities} / 素材={materials} / 植栽={plants}"
        )
    return "\n".join(lines)


def render_plan(
    plan: dict[str, Any],
    needs_confirmation: list[str],
    work_item_names: list[str],
    selected_styles: list[dict[str, Any]],
) -> str:
    return f"""# {plan['title']}

## コンセプト

{plan['concept']}

## 配置方針

{plan['layout']}

## 駐車計画

{plan['parking']}

## アプローチ計画

{plan['approach']}

## 門まわり

{plan['gate']}

## 目隠し・境界

{plan['screen']}

## 植栽

{plan['planting']}

## 雑草対策

{plan['weed']}

## メンテナンス性

{plan['maintenance']}

## 参考スタイル

{style_summary(selected_styles)}

## 主な工事項目

{bullets(work_item_names)}

## メリット

{bullets(plan['pros'])}

## デメリット

{bullets(plan['cons'])}

## 追加確認事項

{bullets(needs_confirmation)}

## 注意

このプランは初回提案用のラフプランであり、施工図ではありません。
"""


def render_image_prompts(state: dict[str, Any], selected_styles: list[dict[str, Any]]) -> str:
    style_names = "、".join(style.get("name_ja", "") for style in selected_styles if style.get("name_ja"))
    material_names = "、".join(
        dict.fromkeys(
            material
            for style in selected_styles
            for material in style.get("materials", [])
        )
    )
    plant_names = "、".join(
        dict.fromkeys(
            plant
            for style in selected_styles
            for plant in style.get("plants", [])
        )
    )
    base = (
        "日本の戸建て住宅の外構リフォーム。普通車1台と軽自動車1台の駐車スペース、"
        "ローメンテナンスな雑草対策、歩きやすい玄関アプローチ、道路からのほどよい目隠し。"
        f"{style_names}、清潔感、控えめな植栽、現実的な外構計画。"
        f"素材候補は{material_names}。植栽候補は{plant_names}。"
    )
    english = (
        "Japanese detached house exterior renovation, parking space for one regular car and one kei car, "
        "low-maintenance weed control, walkable entrance approach, moderate privacy screen from the street, "
        "simple modern low-maintenance style, realistic landscaping, modest planting, concrete driveway, gravel, privacy fence, small evergreen planting."
    )
    return f"""# 画像生成用プロンプト

## 対象案件

- 案件ID: {state.get('case_id', '未設定')}
- 案件名: {state.get('name', '未設定')}

## 日本語プロンプト

{base}

## English Prompt

{english}

## 残す要素

- 建物外観
- 玄関位置
- 道路位置
- 玄関横の残したい植栽

## 変える要素

- 駐車スペース
- 雑草が多い庭部分
- 玄関アプローチ
- 道路側の目隠し

## 変えてはいけない要素

- 建物形状
- 窓や玄関の位置
- 道路境界
- 隣地境界

## ネガティブプロンプト

- 建物形状を大きく変えない
- 窓、玄関、道路境界を勝手に増やさない
- 実在しない段差や構造物を増やしすぎない
- 車両や人物を必要以上に追加しない
- 非現実的な高級リゾート風にしない

## 注意

AI生成画像は完成イメージの参考であり、寸法、施工可否、法規適合、構造安全性を判断する根拠には使わない。
"""


def render_proposal(
    state: dict[str, Any],
    work_item_names: list[str],
    selected_styles: list[dict[str, Any]],
) -> str:
    comparison = "\n".join(
        f"| {plan['title'].split(':')[0]} | {plan['concept']} | {plan['pros'][0]} | {plan['cons'][0]} |"
        for plan in PLAN_PRESETS
    )
    return f"""# 外構・造園ラフ提案資料

## 1. 案件概要

- 案件ID: {state.get('case_id', '未設定')}
- 案件名: {state.get('name', '未設定')}
- 地域: {state.get('region', '未設定')}
- 工事種別: {project_type_label(state.get('project_type', '未設定'))}
- 作成日: {date.today().isoformat()}

## 2. 要望整理

{bullets(state.get('confirmed', []))}

## 3. 現況整理

### 確定情報

{bullets(state.get('confirmed', []))}

### AI推定情報

{bullets(state.get('inferred', []))}

### 要確認情報

{bullets(state.get('needs_confirmation', []))}

## 4. ラフプラン比較

| 案 | 方針 | 向いている場合 | 注意点 |
| --- | --- | --- | --- |
{comparison}

## 5. おすすめ案

初回提案としてはB案を軸に検討する。駐車場拡張、雑草対策、玄関動線、ほどよい目隠しを同時に整理でき、費用と見た目のバランスを取りやすい。

## 6. 参考スタイル

{style_summary(selected_styles)}

## 7. 工事項目

{bullets(work_item_names)}

## 8. イメージ生成用プロンプト

別紙 `image-prompts.md` を参照。

## 9. 次回打ち合わせ確認事項

{numbered_questions(state.get('questions', {}))}

## 10. 免責

{DISCLAIMER}
"""


def export_case(
    case_dir: Path,
    versioned: bool = False,
    artifact_version: int | None = None,
    revision_version: int | None = None,
    ai_version: int | None = None,
) -> dict[str, Any]:
    state_path = case_dir / "working" / "hearing-state.json"
    work_items_path = Path.cwd() / "references" / "work_items.json"
    styles_path = Path.cwd() / "references" / "style_presets.json"
    outputs_dir = case_dir / "outputs"

    if not state_path.exists():
        raise FileNotFoundError(f"Missing hearing state: {state_path}")
    if not work_items_path.exists():
        raise FileNotFoundError(f"Missing work item DB: {work_items_path}")
    if not styles_path.exists():
        raise FileNotFoundError(f"Missing style preset DB: {styles_path}")

    state = read_json(state_path)
    ai_files, ai_sources = read_ai_files(case_dir, ai_version=ai_version)
    work_items = json.loads(work_items_path.read_text(encoding="utf-8"))
    styles = json.loads(styles_path.read_text(encoding="utf-8"))
    selected_work_items = select_work_items(work_items, state)
    selected_styles = select_styles(styles, state)
    work_item_names = [item.get("name_ja", item.get("id", "未設定")) for item in selected_work_items]
    output_filenames = [
        "hearing-summary.md",
        "work-items.md",
        "image-prompts.md",
        "proposal.md",
        "plan-a.md",
        "plan-b.md",
        "plan-c.md",
    ]
    version = artifact_version
    if versioned and version is None:
        version = next_artifact_version(
            case_dir,
            [artifact_id_from_filename(filename) for filename in output_filenames],
        )
    generated_files: list[Path] = []

    def write_output(filename: str, content: str) -> None:
        path = output_path(outputs_dir, filename, versioned, version)
        write_text(path, content)
        generated_files.append(path)

    if ai_files:
        write_output("hearing-summary.md", render_ai_hearing_summary(state, ai_files))
        write_output(
            "work-items.md",
            with_ai_source_note(ai_sources_key(ai_sources, "work_items", ai_version), ai_files["work_items"])
            if ai_files.get("work_items")
            else work_items_md(selected_work_items),
        )
        write_output(
            "image-prompts.md",
            with_ai_source_note(ai_sources_key(ai_sources, "image_prompts", ai_version), ai_files["image_prompts"])
            if ai_files.get("image_prompts")
            else render_image_prompts(state, selected_styles),
        )
        write_output("proposal.md", render_ai_proposal(state, ai_files))
    else:
        write_output("hearing-summary.md", render_hearing_summary(state))
        write_output("work-items.md", work_items_md(selected_work_items))
        write_output("image-prompts.md", render_image_prompts(state, selected_styles))
        write_output("proposal.md", render_proposal(state, work_item_names, selected_styles))

    needs_confirmation = state.get("needs_confirmation", [])
    ai_plan_sections = split_ai_plan_sections(ai_files.get("plan_options", ""))
    if ai_plan_sections:
        for filename, content in ai_plan_sections.items():
            write_output(filename, ensure_disclaimer(content))
    elif ai_files.get("plan_options"):
        plan_content = with_ai_source_note(ai_sources_key(ai_sources, "plan_options", ai_version), ai_files["plan_options"])
        write_output("plan-a.md", ensure_disclaimer(plan_content))
        write_output("plan-b.md", "# B案\n\n`plan-a.md` のAIラフプラン案を参照。\n")
        write_output("plan-c.md", "# C案\n\n`plan-a.md` のAIラフプラン案を参照。\n")
    else:
        for plan in PLAN_PRESETS:
            write_output(
                plan["file"],
                render_plan(plan, needs_confirmation, work_item_names, selected_styles),
            )
    if versioned:
        records = [
            {
                "id": artifact_id_from_filename(path.name.replace(f"-v{version}", "")),
                "version": version,
                "path": path,
                "source": [
                    "working/hearing-state.json",
                    *ai_sources,
                ],
                "notes": "proposal markdown export",
            }
            for path in generated_files
        ]
        record_artifacts(
            case_dir,
            records,
            revision_version=revision_version,
            notes="proposal markdown export",
        )
    return {
        "versioned": versioned,
        "version": version,
        "ai_version": ai_version,
        "generated_files": [str(path.resolve()) for path in generated_files],
    }


def ai_sources_key(ai_sources: list[str], artifact_type: str, ai_version: int | None) -> str:
    preferred = ai_markdown_path(Path("working"), artifact_type, ai_version).as_posix()
    fallback = ai_markdown_path(Path("working"), artifact_type).as_posix()
    if preferred in ai_sources:
        return Path(preferred).name
    return Path(fallback).name


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    case_dir = Path(args.case_dir)
    if not case_dir.is_absolute():
        case_dir = Path.cwd() / case_dir

    result = export_case(
        case_dir,
        versioned=args.versioned,
        artifact_version=args.artifact_version,
        revision_version=args.revision_version,
        ai_version=args.ai_version,
    )
    print(f"Exported proposal files to: {case_dir / 'outputs'}")
    if args.versioned:
        print(f"Artifact version: v{result['version']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
