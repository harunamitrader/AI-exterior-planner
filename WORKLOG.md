# WORKLOG

## 2026-04-25

- Created initial OSS repository scaffold for `AI-exterior-planner`.
- Added README, MIT license, gitignore, specification draft, Codex skill draft, reference seed data, script placeholder, and case folder placeholder.
- Added implementation plan in `docs/IMPLEMENTATION_PLAN.md`.

## 2026-04-30

- Rewrote `README.md` in Japanese for OSS publication.
- Rewrote `docs/SPEC.md` as a Japanese specification document.

## 2026-05-01

- Updated the hearing policy to allow grouped questions instead of limiting each turn to three questions.

## 2026-05-02

- Started Sprint 1 implementation.
- Added `CONTRIBUTING.md`, `SECURITY.md`, and `docs/REFERENCES.md`.
- Added initial usage instructions to `README.md`.
- Expanded `skills/japanese-exterior-planner/SKILL.md` into an actionable workflow.
- Added proposal, plan, hearing summary, and image prompt templates.
- Implemented `scripts/case_init.py`.
- Added `examples/case-001` with fictional sample data.

## 2026-05-04

- Implemented `scripts/export_proposal.py`.
- Added proposal export usage to `README.md` and `scripts/README.md`.
- Generated sample output files under `examples/case-001/outputs/`.
- Implemented `scripts/generate_svg_plan.py`.
- Added SVG generation usage to `README.md` and `scripts/README.md`.
- Added `docs/DATA_SCHEMA.md`.
- Expanded reference seed data for plants, style presets, and work items.
- Updated `scripts/export_proposal.py` to select relevant style presets and work items from reference DBs.
- Updated `scripts/generate_svg_plan.py` to render from `working/hearing-state.json` `plan_layout` data when present.

## 2026-05-05

- Updated `scripts/case_init.py` to include a default `plan_layout` in new case `working/hearing-state.json` files.

## 2026-05-06

- Researched `ai_home_renovation_agent` from `awesome-llm-apps` as a reference multi-agent renovation planner.
- Added `docs/REFERENCE_HOME_RENOVATION_AGENT.md`.
- Updated `docs/REFERENCES.md` with the new reference entry.
- Added `docs/AGENT_WORKFLOW_SPEC.md` for the agent-style exterior planning workflow.
- Added `docs/AGENTIC_IMPLEMENTATION_PLAN.md` for the next implementation phases.
- Linked the new specification and implementation plan from `docs/SPEC.md` and `docs/IMPLEMENTATION_PLAN.md`.
- Added `agents/ai_exterior_planner_agent/` as an ADK-style fork implementation with `agent.py` and `tools.py`.
- Updated `README.md` and `docs/AGENTIC_IMPLEMENTATION_PLAN.md` with the agent implementation entry point.
- Added `scripts/run_pipeline.py` to generate proposal markdown files and SVG in one command.
- Updated the agent pipeline tool to call `scripts/run_pipeline.py`.
- Added `docs/AI_FIRST_PROPOSAL_SPEC.md` and `docs/AI_FIRST_IMPLEMENTATION_PLAN.md`.
- Updated specification and implementation plan documents to make AI-authored proposal content the primary design direction.
- Added AI intermediate artifact templates under `templates/`.
- Updated `scripts/case_init.py` to create `working/ai-*.md` and `working/ai-layout-plan.json` templates.
- Updated `scripts/export_proposal.py` to prefer completed AI intermediate markdown files over fallback preset output.
- Updated `scripts/generate_svg_plan.py` to prefer completed `working/ai-layout-plan.json`.
- Added `scripts/validate_ai_outputs.py` for AI intermediate output validation.
- Added `--validate` and `--strict-validation` to `scripts/run_pipeline.py`.
- Added agent tool support for validating AI intermediate outputs.

## 2026-05-07

- Added `scripts/apply_revision.py` to record AI-first revision requests.
- Added `working/revisions.json` and `working/revision-vN.md` schema notes to `docs/DATA_SCHEMA.md`.
- Updated the ADK-style revision tool to call `scripts/apply_revision.py`.
- Documented revision recording usage in `README.md` and `scripts/README.md`.
- Added `scripts/artifact_utils.py` and `working/artifacts.json` schema notes.
- Added `--versioned` artifact output support to proposal, SVG, and pipeline scripts.
- Added `--revision-version` support for linking generated artifacts to recorded revisions.

## 2026-05-10

- Added `scripts/ai_revision_utils.py` for versioned AI intermediate artifact path handling.
- Updated proposal export, SVG export, validation, pipeline, and agent tools to support `--ai-version`.
- Extended `scripts/apply_revision.py` to prepare next AI intermediate artifacts such as `ai-plan-options-v2.md`.
- Added `scripts/render_revision_diff.py` and `working/revision-diff-vN.md` generation.
- Updated README and schema docs for the revision-to-next-version workflow.
- Added `working/image-index.json` scaffolding to `scripts/case_init.py`.
- Added `scripts/refresh_image_index.py` to scan `inputs/photos/` and `inputs/site-plan/`.
- Added agent tool support for refreshing and reading the image index ledger.

## 2026-06-09

- Reviewed Hadaa, mnml.ai Landscape AI, and Archivinci AI Landscape as external landscape AI references.
- Added `docs/REFERENCE_LANDSCAPE_AI_TOOLS.md` with a comparative memo and AI-exterior-planner fit analysis.

## 2026-06-10

- Added `skills/ai-plantgraphy3/` for photo-first garden renovation image planning.
- Wrote the workflow for extracting existing garden elements, triaging them into keep/remove/hold, selecting modify/move/add items, and drafting image-edit prompts from only a current garden photo plus natural-language requests.
- Added `references/garden-analysis-rules.md` and `references/output-template.md` for classification rules and fixed response structure.
