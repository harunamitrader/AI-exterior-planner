# AI-exterior-planner

AI-exterior-planner は、自然言語の要望、現況写真、簡易的な現況平面図をもとに、外構工事・造園工事の初回提案を支援するためのOSSプロジェクトです。

最初の目的は、施工図面を完全自動生成することではありません。施主や外構会社が打ち合わせを始めやすくなるように、AIが不足情報を対話形式で確認し、ラフプラン、工事項目、イメージ生成用プロンプト、提案資料のたたき台を作ることを目指します。

## できること

ユーザーは次の情報を入力します。

- 現況写真
- 手描き、PDF、画像などの簡易現況平面図
- 「駐車場を広げたい」「雑草対策をしたい」などの自然言語の要望
- 予算感
- 好みの外構テイスト
- 残したいもの、撤去したいもの

AIは次の作業を支援します。

- 確定情報、AI推定情報、要確認情報の整理
- 足りない情報の対話ヒアリング
- ラフプランA/B/Cの作成
- 簡易平面図の作成
- 工事項目リストの作成
- 画像生成用プロンプトの作成
- 施工会社や施主に渡す提案資料の下書き作成

## 初期スコープ

第1段階では、Webアプリではなく Codex skill / MCP を前提にしたローカル実行型の仕組みとして作ります。

初期出力:

- ヒアリング要約
- 現況整理
- 不足情報リスト
- ラフプランA/B/C
- 簡易SVG平面図
- 画像生成用プロンプト
- 工事項目リスト
- 提案資料Markdown

## 対象ユーザー

- 外構会社の営業担当
- エクステリアプランナー
- 造園業者
- AIを使って外構提案の初稿を作りたい開発者
- 将来的には一般施主

## やらないこと

このプロジェクトは、次の作業を代替しません。

- 測量
- 境界確認
- 法規確認
- 構造安全性の判断
- 排水設計
- 正確な数量拾い
- 正確な見積作成
- 施工図面の作成

AI生成結果は初回提案用のラフ資料です。寸法、境界、高低差、排水、ブロック塀、土留め、擁壁、カーポート、電気工事、条例などは、必ず専門家と現地確認を行ってください。

## リポジトリ構成

```text
AI-exterior-planner/
  agents/
    ai_exterior_planner_agent/
      agent.py
      tools.py
  docs/
    SPEC.md
    IMPLEMENTATION_PLAN.md
    REFERENCES.md
  skills/
    japanese-exterior-planner/
      SKILL.md
  templates/
    hearing-summary.md
    plan.md
    proposal.md
    image-prompt.md
  references/
    japanese_exterior_rules.md
    japanese_plants_seed.json
    style_presets.json
    work_items.json
  scripts/
    README.md
    case_init.py
    run_pipeline.py
  examples/
    case-001/
  cases/
    .gitkeep
  WORKLOG.md
```

## ドキュメント

- 仕様書: `docs/SPEC.md`
- 実装計画: `docs/IMPLEMENTATION_PLAN.md`
- 参考資料・参考OSS: `docs/REFERENCES.md`
- 参照データスキーマ: `docs/DATA_SCHEMA.md`
- エージェント型ワークフロー仕様: `docs/AGENT_WORKFLOW_SPEC.md`
- エージェント型実装計画: `docs/AGENTIC_IMPLEMENTATION_PLAN.md`
- 生成AI主導の提案資料作成仕様: `docs/AI_FIRST_PROPOSAL_SPEC.md`
- 生成AI主導版 実装計画: `docs/AI_FIRST_IMPLEMENTATION_PLAN.md`
- ADK風エージェント実装: `agents/ai_exterior_planner_agent/README.md`
- Codex skill案: `skills/japanese-exterior-planner/SKILL.md`

## 使い方

現時点の最小利用手順:

```powershell
python scripts/case_init.py --case-id case-001 --name "駐車場拡張の相談" --region "関東" --project-type renovation
```

作成された案件フォルダの `inputs/request.md` に要望を書き、`inputs/photos/` と `inputs/site-plan/` に現況資料を入れてから、Codexで `japanese-exterior-planner` skillを使ってヒアリングとラフ提案を進める想定です。
新規案件の `working/hearing-state.json` には、簡易SVG平面図用の `plan_layout` 雛形も含まれます。
生成AI主導の提案作成用に、`working/ai-site-assessment.md`、`working/ai-plan-options.md`、`working/ai-layout-plan.json` などのAI中間成果物の雛形も作成されます。
あわせて `working/image-index.json` も作成され、現況写真、現況図、参考画像、商品写真の分類台帳として使えます。

入力フォルダから画像分類台帳を更新する場合:

```powershell
python scripts/refresh_image_index.py --case-dir examples/case-001
```

サンプル案件から提案資料を生成する場合:

```powershell
python scripts/export_proposal.py --case-dir examples/case-001
```

サンプル案件から簡易SVG平面図を生成する場合:

```powershell
python scripts/generate_svg_plan.py --case-dir examples/case-001 --output outputs/plan-a.svg
```

提案資料と簡易SVG平面図をまとめて生成する場合:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001
```

成果物を履歴として残す場合:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --versioned
```

この場合、`outputs/proposal-v1.md` や `outputs/plan-a-v1.svg` が作成され、`working/artifacts.json` に記録されます。

AI中間成果物を検証してから生成する場合:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --validate
```

修正指示を記録する場合:

```powershell
python scripts/apply_revision.py --case-dir examples/case-001 --change-request "フェンスを高くして、植栽を減らしたい" --keep "玄関横の既存樹" --change "フェンス高さ;植栽量" --do-not-change "建物外形;玄関位置;道路境界"
```

この操作を行うと、`working/revisions.json` と `working/revision-v1.md` に加えて、次版AI中間成果物の雛形として `working/ai-plan-options-v2.md` や `working/ai-layout-plan-v2.json` などが自動で用意されます。

改訂版AI中間成果物の差分を確認する場合:

```powershell
python scripts/render_revision_diff.py --case-dir examples/case-001 --revision-version 1
```

改訂版AI中間成果物を使って次版成果物を生成する場合:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --versioned --revision-version 1 --ai-version 2
```

## ADK風エージェント実装

`ai_home_renovation_agent` を参考にしたフォーク風の実装として、`agents/ai_exterior_planner_agent/` に `agent.py` / `tools.py` 構成を追加しています。

この実装は既存の `scripts/` を呼び出す薄いエージェント層です。既存のCodex skill版やローカルCLI版を置き換えず、将来的なMCP化やWebアプリ化に向けた役割分担の試作として扱います。

主な役割:

- `ExteriorPlannerCoordinator`: 全体の振り分け
- `SiteAssessor`: 現況整理
- `HearingPlanner`: 不足情報のヒアリング
- `ExteriorPlanner`: ラフプラン作成
- `WorkCoordinator`: 工事項目整理
- `DrawingPromptCoordinator`: 提案資料、SVG、画像プロンプト生成
- `RevisionAgent`: 修正指示の記録

## 開発ステータス

現在はローカルCLI / Codex skill / ADK風エージェントのMVP段階です。

優先実装:

1. 修正指示から改訂版AI中間成果物を更新する運用の洗練
2. 入力画像分類台帳 `working/image-index.json`
3. `AI-first` / `fallback` の明示的切り替え
4. MCP設計
5. Webアプリ設計

## ライセンス

MIT License
