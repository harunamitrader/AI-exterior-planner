# 生成AI主導版 実装計画

作成日: 2026-05-06

## 1. 方針

AI-exterior-planner の実装方針を、プログラム主導の固定出力から、生成AI主導の提案資料作成へ移行する。

目標:

- 生成AIが提案内容を考える
- プログラムは保存、検証、整形、描画、出力を担当する
- 固定プリセットや簡易スコアリングはフォールバックまたはサンプル生成用に限定する
- 案件ごとの個別性をAIが反映できるようにする

## 2. 新しい責務分担

### 2.1 AIの責務

- 現況写真、現況図、要望文の理解
- 不足情報のヒアリング設計
- 確定情報、AI推定情報、要確認情報の整理
- 保持条件の抽出
- 外構案A/B/Cの作成
- 工事項目の選定と理由付け
- 画像生成プロンプトの作成
- SVG用レイアウトJSONの作成
- 修正指示の解釈

### 2.2 プログラムの責務

- 案件フォルダの作成
- 入力ファイルと作業ファイルの管理
- 参照DBの読み込み
- AI出力のスキーマ検証
- Markdownの整形
- SVGの描画
- 免責の強制挿入
- 成果物の保存とバージョン管理
- ローカルCLI、MCP、Webアプリから呼べるI/Oの提供

## 3. 移行ロードマップ

### Phase 0: 方針の明文化

目的:

AI主導の考え方を仕様書と実装計画に反映する。

[手順]

- `docs/AI_FIRST_PROPOSAL_SPEC.md` を追加する
- `docs/AI_FIRST_IMPLEMENTATION_PLAN.md` を追加する
- `docs/SPEC.md` からAI主導仕様へリンクする
- `docs/IMPLEMENTATION_PLAN.md` からAI主導実装計画へリンクする
- `docs/AGENT_WORKFLOW_SPEC.md` の役割定義をAI主導へ寄せる

[検証]

- プログラムが提案内容を決めない方針が明記されている
- 固定プリセットがフォールバック扱いであることが明記されている
- AIが作る中間成果物が定義されている

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AI_FIRST_PROPOSAL_SPEC.md`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AI_FIRST_IMPLEMENTATION_PLAN.md`

### Phase 1: AI中間成果物の保存形式

目的:

AIが考えた内容を、最終出力の前に保存できるようにする。

[手順]

- `docs/DATA_SCHEMA.md` にAI中間成果物の仕様を追加する
- `working/ai-site-assessment.md` のテンプレートを作る
- `working/ai-hearing-questions.md` のテンプレートを作る
- `working/ai-plan-options.md` のテンプレートを作る
- `working/ai-work-items.md` のテンプレートを作る
- `working/ai-image-prompts.md` のテンプレートを作る
- `working/ai-layout-plan.json` のスキーマを定義する
- `working/ai-proposal-draft.md` のテンプレートを作る

[検証]

- AIが作るべき成果物が明確である
- 最終出力の前にAI判断をレビューできる
- 中間成果物だけを差し替えて再出力できる

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\DATA_SCHEMA.md`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\templates\ai-site-assessment.md`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\templates\ai-plan-options.md`

### Phase 2: AI中間成果物を作るエージェント手順

目的:

Codex skill / ADK風agent が、固定テンプレートではなくAI中間成果物を作る流れにする。

[手順]

- `skills/japanese-exterior-planner/SKILL.md` をAI中間成果物作成フローへ更新する
- `agents/ai_exterior_planner_agent/agent.py` の各エージェント指示を、中間成果物を作る指示へ更新する
- `SiteAssessor` は `ai-site-assessment.md` 相当を作る
- `HearingPlanner` は `ai-hearing-questions.md` 相当を作る
- `ExteriorPlanner` は `ai-plan-options.md` と `ai-layout-plan.json` 相当を作る
- `WorkCoordinator` は `ai-work-items.md` 相当を作る
- `DrawingPromptCoordinator` は `ai-image-prompts.md` 相当を作る

[検証]

- AIが案件ごとに異なる提案内容を作れる
- `plan_layout` をプログラムが固定生成するのではなく、AIが配置意図を出す前提になっている
- 要確認と保持条件が必ず出る

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\skills\japanese-exterior-planner\SKILL.md`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\agents\ai_exterior_planner_agent\agent.py`

### Phase 3: `export_proposal.py` のAI出力対応

目的:

`export_proposal.py` を、提案内容を作るスクリプトから、AI中間成果物を整形するスクリプトへ移行する。

[手順]

- `working/ai-proposal-draft.md` がある場合はそれを優先して使う
- `working/ai-plan-options.md` がある場合は固定 `PLAN_PRESETS` を使わない
- `working/ai-work-items.md` がある場合は簡易スコアリングで工事項目を決めない
- `working/ai-image-prompts.md` がある場合はそれをそのまま `outputs/image-prompts.md` に整形する
- 固定プリセットは `--fallback` オプション時だけ使う

[検証]

- AI中間成果物ありの場合、固定A/B/C案に依存しない
- AI中間成果物なしの場合、フォールバックで従来サンプル出力ができる
- 免責は必ず入る
- Markdownの見出し構造が崩れない

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\export_proposal.py`

### Phase 4: `generate_svg_plan.py` のAIレイアウト対応

目的:

SVGの配置内容をプログラムが決めるのではなく、AIが作ったレイアウトJSONを描画する形にする。

[手順]

- `working/ai-layout-plan.json` があれば優先して描画する
- なければ `working/hearing-state.json` の `plan_layout` を描画する
- さらにない場合だけ内蔵デフォルトを使う
- `reason`, `locked`, `source`, `confidence` をSVGのラベルまたは凡例に反映する
- レイアウトJSONのスキーマ検証を追加する

[検証]

- AI作成の `ai-layout-plan.json` からSVGが出る
- `locked` と `needs_confirmation` が視覚的に分かる
- 施工図ではない注意が必ず出る

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\generate_svg_plan.py`

### Phase 5: AI出力検証ツール

目的:

AIの自由度を活かしつつ、安全性と構造を担保する。

[手順]

- `scripts/validate_ai_outputs.py` を追加する
- 必須ファイルの存在を確認する
- 必須セクションの有無を確認する
- 禁止断定表現を検出する
- `ai-layout-plan.json` の描画可能性を確認する
- `locked` 要素の変更リスクを確認する

[検証]

- AI出力が不足している場合に分かりやすいエラーが出る
- 境界、排水、法規、見積を断定する文言を警告できる
- `run_pipeline.py` から検証を呼べる

実装状況:

- `scripts/validate_ai_outputs.py` を追加済み
- `scripts/run_pipeline.py --validate` と `--strict-validation` から呼び出し可能

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\validate_ai_outputs.py`

### Phase 6: AI主導パイプライン

目的:

AI中間成果物の検証、提案資料出力、SVG出力を一括で実行できるようにする。

[手順]

- `scripts/run_pipeline.py` に `--ai-first` を追加する
- `--ai-first` 時はAI中間成果物を優先する
- `--fallback` が指定されたときだけ固定プリセットを使う
- 実行結果に、AI中間成果物を使ったか、フォールバックを使ったかを出す

[検証]

- AI中間成果物ありで一括生成できる
- AI中間成果物なしの場合に分かりやすく止まる、または明示的な `--fallback` で進められる
- 生成ファイル一覧がJSONで取得できる

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\run_pipeline.py`

### Phase 6.5: 成果物バージョン管理

目的:

AIが作った提案資料やSVGを上書きせず、履歴として残せるようにする。

[手順]

- `working/artifacts.json` の仕様を追加する
- `scripts/export_proposal.py` に `--versioned` を追加する
- `scripts/generate_svg_plan.py` に `--versioned` を追加する
- `scripts/run_pipeline.py` に `--versioned` と `--revision-version` を追加する
- `proposal-v1.md`, `plan-a-v1.svg` のようなファイル名で出力する

[検証]

- 2回実行すると `v1`, `v2` が作成される
- `working/artifacts.json` に履歴が残る
- 修正指示の `revision_version` と成果物を紐付けられる

実装状況:

- `scripts/artifact_utils.py` を追加済み
- `export_proposal.py`, `generate_svg_plan.py`, `run_pipeline.py` の `--versioned` 対応済み
- `working/artifacts.json` 記録に対応済み

### Phase 7: 修正指示のAI主導化

目的:

修正指示をAIが解釈し、次バージョンの中間成果物を作れるようにする。

[手順]

- `working/revisions.json` の仕様を拡張する
- `scripts/apply_revision.py` は変更を決めず、AIが作った改訂案を保存・検証する
- AIが `ai-plan-options-v2.md`, `ai-layout-plan-v2.json`, `ai-proposal-draft-v2.md` を作る流れにする
- プログラムは差分表示、検証、出力を担当する

[検証]

- 修正指示が `change`, `keep`, `do_not_change`, `needs_confirmation` に分かれる
- 保持条件に反する修正は警告される
- 次バージョン成果物が上書きされずに残る

実装状況:

- `scripts/apply_revision.py` を追加済み
- `working/revisions.json` と `working/revision-vN.md` を生成可能
- エージェントツール `record_revision_request` から呼び出し可能
- 保持条件に触れそうな語句を警告として記録可能
- 次版AI中間成果物 `ai-*-vN.md` と `ai-layout-plan-vN.json` を自動準備する処理を追加済み
- `working/revision-diff-vN.md` を生成し、差分確認できる
- `validate_ai_outputs.py`, `run_pipeline.py`, `generate_svg_plan.py`, `export_proposal.py` の `--ai-version` 対応済み

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\apply_revision.py`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\render_revision_diff.py`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\DATA_SCHEMA.md`

## 4. 優先実装順

直近の優先順位:

1. Phase 0: 方針の明文化
2. Phase 1: AI中間成果物の保存形式
3. Phase 2: AI中間成果物を作るエージェント手順
4. Phase 3: `export_proposal.py` のAI出力対応
5. Phase 4: `generate_svg_plan.py` のAIレイアウト対応
6. Phase 5: AI出力検証ツール

## 5. 完了判定

AI主導版のMVP完了条件:

- 生成AIが作る中間成果物の形式が定義されている
- Codex skill または agent が中間成果物を作る手順になっている
- 固定A/B/C案なしで `outputs/proposal.md` を作れる
- AIが作った `ai-layout-plan.json` から `outputs/plan-a.svg` を作れる
- AI出力の安全検証がある
- 免責、要確認、保持条件が必ず最終成果物に出る
- 固定プリセットは明示的なフォールバック扱いになっている
