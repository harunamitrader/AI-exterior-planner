# AI Exterior Planner Agent

`ai_home_renovation_agent` の構成を参考にした、外構・造園向けのGoogle ADK風エージェント実装です。

このフォルダは、既存の `AI-exterior-planner` 本体を置き換えるものではありません。既存の `scripts/`、`references/`、`templates/`、案件フォルダを利用する薄いエージェント層です。

## 構成

```text
agents/ai_exterior_planner_agent/
  __init__.py
  agent.py
  tools.py
  requirements.txt
  README.md
```

## エージェント構成

- `ExteriorPlannerCoordinator`
  - ルートの振り分け役
- `InfoAgent`
  - 使い方、入力資料、免責の説明
- `RevisionAgent`
  - 既存案への修正指示を整理
- `PlanningPipeline`
  - `SiteAssessor`
  - `HearingPlanner`
  - `ExteriorPlanner`
  - `WorkCoordinator`
  - `DrawingPromptCoordinator`

## 主なツール

- `create_exterior_case`
- `read_exterior_case_state`
- `export_exterior_proposal`
- `generate_exterior_svg_plan`
- `run_exterior_pipeline`
- `summarize_reference_data`
- `record_revision_request`
- `render_revision_diff_markdown`
- `refresh_case_image_index`
- `read_image_index`

## 注意

- 初期実装は、Google ADKで動かすための構成案を兼ねた実装です。
- 画像生成そのものはまだ行いません。
- SVGとMarkdown生成は既存のローカルスクリプトを呼び出します。
- 修正指示後は、`ai-plan-options-v2.md` など次版AI中間成果物を更新してからパイプライン再出力する想定です。
- 本システムは施工図、見積書、法規確認、測量、構造安全性確認の代替ではありません。
