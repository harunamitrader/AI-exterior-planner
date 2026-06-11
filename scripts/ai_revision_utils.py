from __future__ import annotations

import json
from pathlib import Path


AI_TEMPLATE_MARKER = "AI_EXTERIOR_PLANNER_TEMPLATE"

AI_MARKDOWN_FILES = {
    "site_assessment": "ai-site-assessment.md",
    "hearing_questions": "ai-hearing-questions.md",
    "plan_options": "ai-plan-options.md",
    "work_items": "ai-work-items.md",
    "image_prompts": "ai-image-prompts.md",
    "proposal_draft": "ai-proposal-draft.md",
}

AI_LAYOUT_FILENAME = "ai-layout-plan.json"


def versioned_ai_filename(filename: str, ai_version: int | None) -> str:
    if ai_version is None or ai_version <= 1:
        return filename
    path = Path(filename)
    return f"{path.stem}-v{ai_version}{path.suffix}"


def ai_markdown_path(working_dir: Path, artifact_type: str, ai_version: int | None = None) -> Path:
    return working_dir / versioned_ai_filename(AI_MARKDOWN_FILES[artifact_type], ai_version)


def ai_layout_path(working_dir: Path, ai_version: int | None = None) -> Path:
    return working_dir / versioned_ai_filename(AI_LAYOUT_FILENAME, ai_version)


def read_text_if_ready(path: Path) -> str | None:
    if not path.exists():
        return None
    text_value = path.read_text(encoding="utf-8").strip()
    if not text_value or AI_TEMPLATE_MARKER in text_value:
        return None
    return text_value


def load_layout_if_ready(path: Path) -> dict | None:
    if not path.exists():
        return None
    layout = json.loads(path.read_text(encoding="utf-8"))
    if layout.get("template_status") == "template":
        return None
    return layout


def previous_ai_version(ai_version: int | None) -> int | None:
    if ai_version is None or ai_version <= 2:
        return None
    return ai_version - 1


def revision_to_ai_version(revision_version: int) -> int:
    return max(2, revision_version + 1)
