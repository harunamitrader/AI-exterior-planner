from __future__ import annotations

import argparse
import html
import json
from datetime import date
from pathlib import Path
from typing import Any

from ai_revision_utils import ai_layout_path, load_layout_if_ready
from artifact_utils import (
    artifact_id_from_filename,
    next_artifact_version,
    record_artifacts,
    versioned_filename,
)

WIDTH = 1000
HEIGHT = 720

PROJECT_TYPE_LABELS = {
    "new": "新築外構",
    "renovation": "改修外構",
    "partial": "一部改修",
    "unknown": "未設定",
}

KIND_STYLES = {
    "house": {"fill": "#e6edf5", "stroke": "#1e3a5f", "legend": "建物"},
    "entrance": {"fill": "#fff7ed", "stroke": "#9a3412", "legend": "玄関"},
    "parking": {"fill": "#dbeafe", "stroke": "#1d4ed8", "legend": "駐車スペース"},
    "approach": {"fill": "#fdecc8", "stroke": "#b45309", "legend": "アプローチ"},
    "garden": {"fill": "#e7f5d8", "stroke": "#4d7c0f", "legend": "庭整理・雑草対策", "dash": "8 6"},
    "planting": {"fill": "#a7f3d0", "stroke": "#047857", "legend": "既存/追加植栽"},
    "privacy": {"fill": "#c7d2fe", "stroke": "#4338ca", "legend": "目隠し"},
    "gate": {"fill": "#fce7f3", "stroke": "#be185d", "legend": "門まわり"},
    "utility": {"fill": "#ffffff", "stroke": "#64748b", "legend": "桝・メーター"},
}

DEFAULT_LAYOUT = {
    "canvas": {"width": WIDTH, "height": HEIGHT},
    "site": {"x": 90, "y": 100, "width": 600, "height": 520, "label": "敷地外形（仮）"},
    "road": {"x": 90, "y": 620, "width": 600, "height": 62, "label": "道路"},
    "elements": [
        {"kind": "house", "shape": "rect", "x": 350, "y": 125, "width": 285, "height": 215, "label": "建物"},
        {"kind": "entrance", "shape": "rect", "x": 465, "y": 330, "width": 62, "height": 22, "label": "玄関"},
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
        {"kind": "planting", "shape": "circle", "cx": 560, "cy": 385, "r": 28, "label": "既存植栽 残し"},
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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate a rough SVG site plan from a case folder.")
    parser.add_argument("--case-dir", required=True, help="Case directory containing working/hearing-state.json.")
    parser.add_argument("--output", default="outputs/plan-a.svg", help="Output SVG path relative to the case directory.")
    parser.add_argument(
        "--versioned",
        action="store_true",
        help="Write a versioned SVG such as plan-a-v1.svg and record it in working/artifacts.json.",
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
        help="AI layout version to prefer, such as 2 for ai-layout-plan-v2.json.",
    )
    return parser


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def int_value(data: dict[str, Any], key: str, default: int = 0) -> int:
    try:
        return int(data.get(key, default))
    except (TypeError, ValueError):
        return default


def read_state(case_dir: Path, ai_version: int | None = None) -> dict[str, Any]:
    state_path = case_dir / "working" / "hearing-state.json"
    if not state_path.exists():
        raise FileNotFoundError(f"Missing hearing state: {state_path}")
    state = json.loads(state_path.read_text(encoding="utf-8"))
    working_dir = case_dir / "working"
    candidate_paths = [ai_layout_path(working_dir, ai_version)]
    if ai_version not in (None, 1):
        candidate_paths.append(ai_layout_path(working_dir))
    for path in candidate_paths:
        if not path.exists():
            continue
        ai_layout = load_layout_if_ready(path)
        if ai_layout is not None:
            state["plan_layout"] = ai_layout
            state["_layout_source"] = f"working/{path.name}"
            break
    return state


def text(x: int, y: int, value: str, size: int = 18, weight: str = "400", fill: str = "#1f2933") -> str:
    return (
        f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(value)}</text>'
    )


def rect(
    x: int,
    y: int,
    width: int,
    height: int,
    fill: str,
    stroke: str = "#1f2933",
    stroke_width: int = 2,
    radius: int = 0,
    dash: str | None = None,
) -> str:
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"{dash_attr}/>'
    )


def line(x1: int, y1: int, x2: int, y2: int, stroke: str = "#52616b", width: int = 2, dash: str | None = None) -> str:
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{width}"{dash_attr}/>'


def circle(cx: int, cy: int, r: int, fill: str, stroke: str = "#1f2933") -> str:
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


def label_box(x: int, y: int, value: str, fill: str = "#ffffff") -> str:
    return rect(x, y - 22, max(120, len(value) * 13), 30, fill, "#94a3b8", 1, 4) + text(x + 10, y, value, 15)


def element_center(element: dict[str, Any]) -> tuple[int, int]:
    if element.get("shape") == "circle":
        return int_value(element, "cx"), int_value(element, "cy")
    return (
        int_value(element, "x") + int_value(element, "width") // 2,
        int_value(element, "y") + int_value(element, "height") // 2,
    )


def element_label_y(element: dict[str, Any], center_y: int) -> int:
    if element.get("shape") == "circle":
        return center_y + int_value(element, "r", 14) + 28
    return center_y - 4


def render_element(element: dict[str, Any]) -> list[str]:
    kind = str(element.get("kind", "unknown"))
    style = KIND_STYLES.get(kind, {"fill": "#f1f5f9", "stroke": "#64748b", "legend": kind})
    shape = element.get("shape", "rect")
    fill = str(element.get("fill", style["fill"]))
    stroke = str(element.get("stroke", style["stroke"]))
    dash = str(element.get("dash", style.get("dash", ""))) or None
    parts: list[str] = []

    if shape == "circle":
        parts.append(circle(int_value(element, "cx"), int_value(element, "cy"), int_value(element, "r", 20), fill, stroke))
    else:
        parts.append(
            rect(
                int_value(element, "x"),
                int_value(element, "y"),
                int_value(element, "width", 80),
                int_value(element, "height", 40),
                fill,
                stroke,
                2,
                4,
                dash,
            )
        )

    center_x, center_y = element_center(element)
    label = str(element.get("label", style.get("legend", kind)))
    sub_label = str(element.get("sub_label", ""))
    label_y = element_label_y(element, center_y)
    parts.append(text(center_x - max(20, len(label) * 7), label_y, label, 15 if shape == "circle" else 16, "700", stroke))
    if sub_label:
        parts.append(text(center_x - max(20, len(sub_label) * 6), label_y + 22, sub_label, 13, "400", stroke))
    if element.get("needs_confirmation"):
        parts.append(label_box(center_x - 60, max(120, int_value(element, "y", center_y) - 20), "要確認", "#fefce8"))
    if element.get("locked"):
        parts.append(label_box(center_x - 52, max(150, int_value(element, "y", center_y) + 26), "保持", "#ecfdf5"))
    return parts


def render_legend(elements: list[dict[str, Any]]) -> list[str]:
    used_kinds: list[str] = []
    for element in elements:
        kind = str(element.get("kind", "unknown"))
        if kind not in used_kinds:
            used_kinds.append(kind)

    parts = [rect(715, 95, 240, 385, "#ffffff", "#cbd5e1", 2, 6), text(735, 128, "凡例", 20, "700")]
    for i, kind in enumerate(used_kinds[:7]):
        style = KIND_STYLES.get(kind, {"fill": "#f1f5f9", "stroke": "#64748b", "legend": kind})
        y = 160 + i * 38
        parts.append(rect(730, y - 18, 28, 22, style["fill"], "#64748b", 1, 3))
        parts.append(text(772, y, str(style.get("legend", kind)), 15))
    return parts


def render_svg(state: dict[str, Any]) -> str:
    case_id = state.get("case_id", "未設定")
    name = state.get("name", "未設定")
    project_type = PROJECT_TYPE_LABELS.get(state.get("project_type", ""), state.get("project_type", "未設定"))
    created = date.today().isoformat()
    layout_source = state.get("_layout_source", "working/hearing-state.json plan_layout")
    needs_confirmation = state.get("needs_confirmation", [])
    layout = state.get("plan_layout") or DEFAULT_LAYOUT
    canvas = layout.get("canvas", {})
    width = int_value(canvas, "width", WIDTH)
    height = int_value(canvas, "height", HEIGHT)
    site = layout.get("site", DEFAULT_LAYOUT["site"])
    road = layout.get("road", DEFAULT_LAYOUT["road"])
    elements_data = layout.get("elements", DEFAULT_LAYOUT["elements"])

    elements: list[str] = []
    elements.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">')
    elements.append('<rect width="100%" height="100%" fill="#f8faf7"/>')
    elements.append(text(40, 42, "AI-exterior-planner ラフ平面図", 26, "700", "#111827"))
    elements.append(text(40, 72, f"{case_id} / {name} / {project_type} / {created}", 15, "400", "#475569"))
    elements.append(text(40, 94, f"layout source: {layout_source}", 12, "400", "#64748b"))
    elements.append(text(650, 42, "ラフプラン・施工図ではありません", 17, "700", "#b42318"))
    elements.append(text(650, 68, "寸法・境界・高低差・排水は要現地確認", 14, "400", "#b42318"))

    elements.append(rect(int_value(site, "x", 90), int_value(site, "y", 100), int_value(site, "width", 600), int_value(site, "height", 520), "#f5f0df", "#334155", 3))
    elements.append(text(int_value(site, "x", 90) + 10, int_value(site, "y", 100) + 26, str(site.get("label", "敷地外形（仮）")), 16, "700"))

    road_x = int_value(road, "x", 90)
    road_y = int_value(road, "y", 620)
    road_w = int_value(road, "width", 600)
    road_h = int_value(road, "height", 62)
    elements.append(rect(road_x, road_y, road_w, road_h, "#d9dee3", "#64748b", 2))
    elements.append(text(road_x + road_w // 2 - 25, road_y + road_h // 2 + 10, str(road.get("label", "道路")), 20, "700", "#334155"))
    elements.append(line(road_x, road_y, road_x + road_w, road_y, "#b42318", 3, "8 6"))
    elements.append(text(road_x + 12, road_y - 10, "道路境界 要確認", 14, "700", "#b42318"))

    for element in elements_data:
        elements.extend(render_element(element))

    elements.extend(render_legend(elements_data))
    elements.append(text(735, 390, "要確認情報", 17, "700", "#b42318"))
    for i, item in enumerate(needs_confirmation[:5]):
        elements.append(text(735, 418 + i * 22, f"- {item}", 14, "400", "#b42318"))

    elements.append(rect(715, 505, 240, 115, "#fff7ed", "#fed7aa", 2, 6))
    elements.append(text(735, 535, "注意", 17, "700", "#9a3412"))
    elements.append(text(735, 560, "この図は配置意図の共有用です。", 13, "400", "#9a3412"))
    elements.append(text(735, 582, "縮尺・寸法・境界は仮です。", 13, "400", "#9a3412"))
    elements.append(text(735, 604, "施工前に現地確認が必要です。", 13, "400", "#9a3412"))

    elements.append("</svg>")
    return "\n".join(elements)


def resolve_output_path(case_dir: Path, output: str, versioned: bool, version: int | None) -> Path:
    output_path = Path(output)
    if not output_path.is_absolute():
        output_path = case_dir / output_path
    if versioned:
        if version is None:
            raise ValueError("version is required for versioned output")
        output_path = output_path.with_name(versioned_filename(output_path.name, version))
    return output_path


def generate_svg_file(
    case_dir: Path,
    output: str = "outputs/plan-a.svg",
    versioned: bool = False,
    artifact_version: int | None = None,
    revision_version: int | None = None,
    ai_version: int | None = None,
) -> dict[str, Any]:
    output_name = Path(output).name
    artifact_id = artifact_id_from_filename(output_name)
    version = artifact_version
    if versioned and version is None:
        version = next_artifact_version(case_dir, [artifact_id])

    output_path = resolve_output_path(case_dir, output, versioned, version)
    state = read_state(case_dir, ai_version=ai_version)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_svg(state), encoding="utf-8", newline="\n")

    if versioned:
        record_artifacts(
            case_dir,
            [
                {
                    "id": artifact_id,
                    "version": version,
                    "path": output_path,
                    "source": [
                        "working/hearing-state.json",
                        state.get("_layout_source", "working/ai-layout-plan.json"),
                    ],
                    "notes": "svg plan export",
                }
            ],
            revision_version=revision_version,
            notes="svg plan export",
        )

    return {
        "versioned": versioned,
        "version": version,
        "ai_version": ai_version,
        "svg_path": str(output_path.resolve()),
    }


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    case_dir = Path(args.case_dir)
    if not case_dir.is_absolute():
        case_dir = Path.cwd() / case_dir

    result = generate_svg_file(
        case_dir,
        output=args.output,
        versioned=args.versioned,
        artifact_version=args.artifact_version,
        revision_version=args.revision_version,
        ai_version=args.ai_version,
    )
    print(f"Generated SVG plan: {result['svg_path']}")
    if args.versioned:
        print(f"Artifact version: v{result['version']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
