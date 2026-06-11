from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA = "ai-exterior-planner.image-index.v1"
SUPPORTED_EXTENSIONS = {
    ".jpg": "image",
    ".jpeg": "image",
    ".png": "image",
    ".webp": "image",
    ".gif": "image",
    ".bmp": "image",
    ".tif": "image",
    ".tiff": "image",
    ".pdf": "pdf",
}
FOLDER_DEFAULTS = {
    "photos": {
        "classification": "current_photo",
        "confidence": 0.55,
    },
    "site-plan": {
        "classification": "site_plan",
        "confidence": 0.8,
    },
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Refresh working/image-index.json from inputs/ asset files.")
    parser.add_argument("--case-dir", required=True, help="Case directory containing inputs/ and working/.")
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


def image_index_path(case_dir: Path) -> Path:
    return case_dir / "working" / "image-index.json"


def empty_index(case_dir: Path) -> dict[str, Any]:
    case_id = case_dir.name
    hearing_state_path = case_dir / "working" / "hearing-state.json"
    if hearing_state_path.exists():
        try:
            case_id = read_json(hearing_state_path).get("case_id", case_id)
        except json.JSONDecodeError:
            pass
    return {
        "schema": SCHEMA,
        "case_dir": str(case_dir.resolve()),
        "case_id": case_id,
        "updated_at": None,
        "assets": [],
    }


def load_image_index(case_dir: Path) -> dict[str, Any]:
    path = image_index_path(case_dir)
    if not path.exists():
        return empty_index(case_dir)
    data = read_json(path)
    data.setdefault("schema", SCHEMA)
    data.setdefault("case_dir", str(case_dir.resolve()))
    data.setdefault("case_id", case_dir.name)
    data.setdefault("assets", [])
    return data


def detect_media_kind(path: Path) -> str | None:
    return SUPPORTED_EXTENSIONS.get(path.suffix.lower())


def iter_assets(case_dir: Path) -> list[tuple[Path, str, str]]:
    assets: list[tuple[Path, str, str]] = []
    for folder_name in ("photos", "site-plan"):
        folder = case_dir / "inputs" / folder_name
        if not folder.exists():
            continue
        for path in sorted(folder.iterdir()):
            if not path.is_file():
                continue
            if path.name.lower() == "readme.md":
                continue
            media_kind = detect_media_kind(path)
            if media_kind is None:
                continue
            assets.append((path, folder_name, media_kind))
    return assets


def relative_path(case_dir: Path, path: Path) -> str:
    return path.resolve().relative_to(case_dir.resolve()).as_posix()


def default_asset_record(case_dir: Path, path: Path, folder_name: str, media_kind: str, ordinal: int) -> dict[str, Any]:
    defaults = FOLDER_DEFAULTS.get(folder_name, {"classification": "unknown", "confidence": 0.0})
    return {
        "id": f"{folder_name}-{ordinal:04d}",
        "path": relative_path(case_dir, path),
        "filename": path.name,
        "input_group": folder_name,
        "media_kind": media_kind,
        "classification": defaults["classification"],
        "classification_source": "folder_rule",
        "confidence": defaults["confidence"],
        "needs_user_confirmation": True,
        "reviewed": False,
        "tags": [],
        "notes": "",
        "status": "active",
    }


def refresh_image_index(case_dir: Path) -> dict[str, Any]:
    data = load_image_index(case_dir)
    existing_by_path = {
        str(asset.get("path")): asset
        for asset in data.get("assets", [])
        if isinstance(asset, dict) and asset.get("path")
    }
    assets: list[dict[str, Any]] = []
    seen_paths: set[str] = set()
    scanned = iter_assets(case_dir)
    for ordinal, (path, folder_name, media_kind) in enumerate(scanned, start=1):
        rel_path = relative_path(case_dir, path)
        seen_paths.add(rel_path)
        existing = existing_by_path.get(rel_path, {})
        asset = default_asset_record(case_dir, path, folder_name, media_kind, ordinal)
        if existing:
            asset.update(
                {
                    "id": existing.get("id", asset["id"]),
                    "classification": existing.get("classification", asset["classification"]),
                    "classification_source": existing.get("classification_source", asset["classification_source"]),
                    "confidence": existing.get("confidence", asset["confidence"]),
                    "needs_user_confirmation": existing.get("needs_user_confirmation", asset["needs_user_confirmation"]),
                    "reviewed": existing.get("reviewed", asset["reviewed"]),
                    "tags": existing.get("tags", asset["tags"]),
                    "notes": existing.get("notes", asset["notes"]),
                }
            )
        assets.append(asset)

    missing_assets: list[dict[str, Any]] = []
    for rel_path, existing in existing_by_path.items():
        if rel_path in seen_paths:
            continue
        missing = dict(existing)
        missing["status"] = "missing"
        missing_assets.append(missing)

    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    data["assets"] = assets + missing_assets
    write_json(image_index_path(case_dir), data)
    return {
        "ok": True,
        "case_dir": str(case_dir.resolve()),
        "image_index_path": str(image_index_path(case_dir).resolve()),
        "active_asset_count": len(assets),
        "missing_asset_count": len(missing_assets),
        "active_assets": assets,
    }


def print_human_result(result: dict[str, Any]) -> None:
    print(f"Refreshed image index: {result['image_index_path']}")
    print(f"Active assets: {result['active_asset_count']}")
    print(f"Missing assets kept in ledger: {result['missing_asset_count']}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    case_dir = resolve_case_dir(args.case_dir)
    result = refresh_image_index(case_dir)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human_result(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
