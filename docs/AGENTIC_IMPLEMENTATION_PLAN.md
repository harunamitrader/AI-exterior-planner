# エージェント型実装計画

作成日: 2026-05-06

## 1. 方針

`ai_home_renovation_agent` のようなマルチエージェント構成を参考にしつつ、AI-exterior-planner ではまず Codex skill とローカルCLIで実用できる小さな形に落とし込む。

現時点で `case_init.py`、`export_proposal.py`、`generate_svg_plan.py` は動いている。ただし、現行の `export_proposal.py` には固定プリセットと簡易スコアリングが残っているため、次は生成AIが作った中間成果物を整形・検証・出力する構成へ移行する。

2026-05-06時点で、フォーク風のADKエージェント層として `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\agents\ai_exterior_planner_agent` を追加済み。既存のローカルCLIを呼び出す薄いエージェント実装として扱う。

生成AI主導版の詳細は `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AI_FIRST_IMPLEMENTATION_PLAN.md` を優先する。

## 2. 優先順位

優先度は次の順番とする。

1. ADK風エージェント層を追加する
2. AI中間成果物の保存形式を定義する
3. エージェントがAI中間成果物を作る手順にする
4. `export_proposal.py` をAI出力整形へ移行する
5. `generate_svg_plan.py` をAIレイアウト描画へ移行する
6. AI出力検証ツールを追加する
7. 成果物の版管理を追加する
8. 入力画像の分類台帳を追加する
9. 修正指示による次バージョン生成を追加する
10. MCP化、Webアプリ化のI/Oを固める

## 2.5 Phase 0: ADK風エージェント層

目的:

`ai_home_renovation_agent` の構成を参考にし、外構版の `agent.py` / `tools.py` を追加する。

[手順]

- `agents/ai_exterior_planner_agent/agent.py` を追加する
- `agents/ai_exterior_planner_agent/tools.py` を追加する
- 既存の `scripts/case_init.py`, `scripts/export_proposal.py`, `scripts/generate_svg_plan.py` をツール経由で呼べるようにする
- `InfoAgent`, `SiteAssessor`, `HearingPlanner`, `ExteriorPlanner`, `WorkCoordinator`, `DrawingPromptCoordinator`, `RevisionAgent` を定義する
- `README.md` にエージェント実装の場所を追記する

[検証]

- Python構文チェックが通る
- `summarize_reference_data` が参照DBを読める
- ツール経由で案件作成、提案資料生成、SVG生成を呼び出せる

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\agents\ai_exterior_planner_agent\agent.py`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\agents\ai_exterior_planner_agent\tools.py`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\agents\ai_exterior_planner_agent\README.md`

## 3. Phase A: 保持条件のデータ化

目的:

建物、玄関、道路、境界、桝、残す植栽など、AIが勝手に変えてはいけない要素を `hearing-state.json` と `plan_layout` に明示する。

[手順]

- `docs/DATA_SCHEMA.md` に `locked`, `source`, `confidence` を追加する
- `scripts/case_init.py` の `DEFAULT_PLAN_LAYOUT` に `locked` を入れる
- `examples/case-001/working/hearing-state.json` に保持条件を反映する
- `scripts/generate_svg_plan.py` で `locked` 要素を視覚的に区別するか、凡例に表示する

[検証]

- 新規案件作成時に `locked` が入る
- JSON構文チェックが通る
- SVGに保持対象または要確認が分かる表示が出る
- 提案書内に「変えてはいけない要素」が出る

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\DATA_SCHEMA.md`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\case_init.py`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\generate_svg_plan.py`

## 4. Phase B: 外構版SLC画像プロンプト

目的:

画像生成プロンプトを、外構向けに安定した形式へ整理する。

[手順]

- `templates/image-prompt.md` に Subject / Lighting / Camera の項目を追加する
- `scripts/export_proposal.py` の `image-prompts.md` 出力をSLC形式にする
- 保持条件、変える要素、変えてはいけない要素を必ず出力する
- 日本語プロンプトと英語プロンプトの両方を出す

[検証]

- サンプル案件の `outputs/image-prompts.md` にSLC項目が出る
- 建物外形、玄関、道路、桝などを変えない指示が含まれる
- AI生成画像を施工根拠にしない注意書きが含まれる

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\templates\image-prompt.md`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\export_proposal.py`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\examples\case-001\outputs\image-prompts.md`

## 5. Phase C: 成果物バージョン管理

目的:

初回提案と修正版を上書きせず、履歴として残せるようにする。

[手順]

- `working/artifacts.json` の仕様を `docs/DATA_SCHEMA.md` に追加する
- `scripts/export_proposal.py` に `--versioned` オプションを追加する
- `scripts/generate_svg_plan.py` に `--versioned` オプションを追加する
- 生成時に `proposal-v1.md`, `plan-a-v1.svg` のようなファイル名を使えるようにする
- 生成物のパス、バージョン、作成日時、元データを `working/artifacts.json` に記録する

[検証]

- 2回実行しても既存成果物が上書きされない
- `working/artifacts.json` に履歴が残る
- 最新版を人間が追える
- 通常出力とバージョン付き出力の両方が使える

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\working/artifacts.json` の仕様
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\export_proposal.py`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\generate_svg_plan.py`

## 6. Phase D: 一括実行スクリプト

目的:

案件フォルダから提案資料、画像プロンプト、SVGを一括生成できるようにする。

[手順]

- `scripts/run_pipeline.py` を追加する
- 内部で `export_proposal.py` と `generate_svg_plan.py` 相当の処理を呼ぶ
- `--case-dir`, `--versioned`, `--skip-svg` を受け取れるようにする
- 実行結果として生成ファイル一覧を表示する

[検証]

- `python scripts/run_pipeline.py --case-dir examples/case-001` で一括生成できる
- Windows PowerShellで動作する
- 途中で失敗した場合、どのステップで止まったか分かる

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\run_pipeline.py`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\README.md`

## 7. Phase E: 入力画像分類台帳

目的:

写真、現況図、参考イメージ、商品写真を分けて扱えるようにする。

[手順]

- `working/image-index.json` の仕様を作る
- 最初はAI自動分類ではなく、人間またはCodexが分類結果を記入する形式にする
- `inputs/photos/README.md` と `inputs/site-plan/README.md` に分類の考え方を追記する
- 将来的なマルチモーダルAI分類に備え、`confidence` と `needs_user_confirmation` を持たせる

[検証]

- 現況写真と参考画像を区別して記録できる
- 分類に自信がない画像が要確認として残る
- 画像生成プロンプトで参考画像と現況写真を混同しない

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\DATA_SCHEMA.md`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\examples\case-001\working\image-index.json`

実装状況:

- `scripts/case_init.py` が `working/image-index.json` を初期作成する
- `scripts/refresh_image_index.py` を追加し、`inputs/photos/` と `inputs/site-plan/` の走査で台帳を更新できる
- ADK風エージェントツール `refresh_case_image_index`, `read_image_index` から呼び出し可能

## 8. Phase F: 修正指示ワークフロー

目的:

ユーザーの「フェンスを高く」「植栽を減らす」などの指示から、次バージョンの提案を作れるようにする。

[手順]

- `working/revisions.json` の仕様を作る
- 修正指示を `change_request`, `keep`, `change`, `do_not_change` に分解する
- `scripts/apply_revision.py` を追加する
- `hearing-state.json` と `plan_layout` を更新する前に、変更差分をMarkdownで出す
- ユーザー確認後に次バージョンの成果物を生成する

[検証]

- 修正指示から変更対象と保持対象が分かれる
- 保持条件に反する修正は警告される
- 修正後の `proposal-v2.md` または `plan-a-v2.svg` が作れる

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\scripts\apply_revision.py`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\DATA_SCHEMA.md`

## 9. Phase G: MCP / Webアプリ化設計

目的:

Codex skill版のワークフローを、MCPやWebアプリへ移植できるようにする。

[手順]

- `docs/MCP_DESIGN.md` を作成する
- `docs/WEB_APP_DESIGN.md` を作成する
- MCP tool候補を定義する
- Webアプリの画面、データモデル、BYOK方式、自社API方式を整理する

MCP tool候補:

- `create_case`
- `read_case_state`
- `update_hearing_state`
- `search_plants`
- `search_work_items`
- `generate_proposal`
- `generate_svg_plan`
- `record_revision`

[検証]

- ローカルCLIのI/OとMCP toolのI/Oが大きく食い違わない
- Webアプリでも同じ `hearing-state.json` 相当のデータを使える
- APIキー、写真、個人情報の扱いが整理されている

成果物:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\MCP_DESIGN.md`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\WEB_APP_DESIGN.md`

## 10. 次に実装する最小セット

直近では、次の3つをまとめて実装するのが効果が大きい。

1. AI中間成果物の保存形式
2. Codex skill / agent のAI中間成果物作成フロー
3. `export_proposal.py` のAI出力対応

理由:

- プログラムが提案内容を決めすぎている状態を解消できる
- 生成AIの推論結果をレビュー可能な中間成果物として残せる
- SVG、画像プロンプト、提案資料をAI主導に統一できる
- 修正指示と版管理の前提になる

## 11. 完了判定

次期小リリースの完了条件:

- AI中間成果物の形式が定義されている
- Codex skill または agent がAI中間成果物を作る手順になっている
- 固定A/B/C案なしで提案資料を生成できる
- AIが作った `ai-layout-plan.json` からSVGを生成できる
- AI出力の検証ができる
- JSON構文チェックとPython構文チェックが通る
