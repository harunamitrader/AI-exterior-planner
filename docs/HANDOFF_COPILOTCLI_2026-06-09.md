# AI-exterior-planner 引継ぎ資料

更新日: 2026-06-09
引継ぎ先: Copilot CLI

## 1. プロジェクト概要

AI-exterior-planner は、日本の外構工事・造園工事向けに、自然言語の要望、現況写真、簡易現況平面図から初回提案用のラフ資料を作る OSS です。

重要方針:

- 生成AIが提案内容を考える
- プログラムは保存、検証、整形、描画、出力、履歴管理を担当する
- CAD施工図や正確な見積生成は目的にしない
- 境界、高低差、排水、法規、構造安全性は必ず要確認扱いにする

## 2. リポジトリ

- プロジェクトルート: `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner`
- 主要ドキュメント:
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\README.md`
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\SPEC.md`
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\DATA_SCHEMA.md`
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AI_FIRST_IMPLEMENTATION_PLAN.md`
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AGENTIC_IMPLEMENTATION_PLAN.md`
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\WORKLOG.md`

## 3. 現在の実装状況

実装済み:

- 案件フォルダ初期化
  - `scripts/case_init.py`
  - `working/hearing-state.json`
  - `working/ai-*.md`
  - `working/ai-layout-plan.json`
  - `working/image-index.json`
- 提案資料整形
  - `scripts/export_proposal.py`
  - AI中間成果物優先、未作成時はフォールバック
- SVGラフ図生成
  - `scripts/generate_svg_plan.py`
  - `working/ai-layout-plan.json` または `ai-layout-plan-vN.json` を優先
- AI中間成果物検証
  - `scripts/validate_ai_outputs.py`
- 一括実行
  - `scripts/run_pipeline.py`
- 成果物バージョン管理
  - `working/artifacts.json`
  - `--versioned`
  - `--revision-version`
- 修正指示ワークフロー
  - `scripts/apply_revision.py`
  - `working/revisions.json`
  - `working/revision-vN.md`
  - `working/revision-diff-vN.md`
  - `ai-*-vN.md`, `ai-layout-plan-vN.json` の自動準備
  - `--ai-version` 指定で改訂版中間成果物を出力可能
- 入力画像分類台帳
  - `scripts/refresh_image_index.py`
  - `working/image-index.json`
  - `agents/ai_exterior_planner_agent/tools.py` から更新・読込可能
- ADK風エージェント
  - `agents/ai_exterior_planner_agent/agent.py`
  - `agents/ai_exterior_planner_agent/tools.py`

## 4. 直近の未完了タスク

優先度順:

1. `AI-first` / `fallback` の明示的切り替え
   - 現状は暗黙的に AI 中間成果物があれば優先、なければフォールバック
   - `run_pipeline.py`, `export_proposal.py` に `--ai-first`, `--fallback` を明示追加するか検討
2. 画像生成プロンプトの外構版 SLC 化
   - `templates/image-prompt.md`
   - `scripts/export_proposal.py`
   - Subject / Lighting / Camera を明示
   - `image-index.json` を参照し、現況写真と参考画像を混同しない
3. README の優先実装欄の更新
   - `working/image-index.json` はすでに実装済みなので、次タスクへ差し替える
4. MCP / Web アプリ化の設計書
   - `docs/MCP_DESIGN.md`
   - `docs/WEB_APP_DESIGN.md`
5. 自動テスト追加
   - `case_init.py`
   - `refresh_image_index.py`
   - `apply_revision.py`
   - `run_pipeline.py`

## 5. まず読むべきファイル

- 仕様全体:
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\SPEC.md`
- AI主導方針:
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AI_FIRST_PROPOSAL_SPEC.md`
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AI_FIRST_IMPLEMENTATION_PLAN.md`
- データ形式:
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\DATA_SCHEMA.md`
- 実装入口:
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\case_init.py`
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\export_proposal.py`
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\generate_svg_plan.py`
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\run_pipeline.py`
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\refresh_image_index.py`
  - `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\apply_revision.py`

## 6. よく使うコマンド

案件作成:

```powershell
python scripts/case_init.py --case-id case-001 --name "駐車場拡張の相談" --region "関東" --project-type renovation
```

画像分類台帳更新:

```powershell
python scripts/refresh_image_index.py --case-dir examples/case-001
```

AI中間成果物検証:

```powershell
python scripts/validate_ai_outputs.py --case-dir examples/case-001
```

提案資料とSVG一括生成:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001
```

履歴付き出力:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --versioned
```

修正指示記録:

```powershell
python scripts/apply_revision.py --case-dir examples/case-001 --change-request "フェンスを高くして植栽を減らしたい"
```

改訂版差分表示:

```powershell
python scripts/render_revision_diff.py --case-dir examples/case-001 --revision-version 1
```

改訂版中間成果物から再出力:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --versioned --revision-version 1 --ai-version 2
```

## 7. 実装上の注意

- 提案内容はプログラムで決めすぎない
- フォールバック実装を増やしすぎない
- 免責を削らない
- `locked`, `needs_confirmation`, `source`, `confidence` を壊さない
- 修正指示時は既存成果物を上書きしない
- `image-index.json` では `current_photo` と `reference_image` を混同しない
- 仕様書と README の記述が一部古くなる可能性があるので、コードと `WORKLOG.md` を優先して確認する

## 8. 次に着手するなら

おすすめの最初の作業:

1. `templates/image-prompt.md` を SLC 形式へ更新
2. `scripts/export_proposal.py` の `render_image_prompts()` を SLC 出力へ変更
3. `image-index.json` を参照し、`reference_image` をテイスト参照、`current_photo` を現況根拠として分離
4. `README.md` と `scripts/README.md` を追従更新

## 9. 完了条件の目安

次の小区切りで完了扱いにしてよい内容:

- `image-prompts.md` が外構版 SLC 形式になる
- `image-index.json` を参照して画像種別を使い分けられる
- `AI-first` と `fallback` の切り替え方が CLI で明示される
- README と仕様書が現状実装とズレすぎていない
