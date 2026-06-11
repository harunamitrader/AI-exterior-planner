# AI-exterior-planner 実装計画

作成日: 2026-04-25

補足計画:

- エージェント型実装計画: `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AGENTIC_IMPLEMENTATION_PLAN.md`
- エージェント型ワークフロー仕様: `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AGENT_WORKFLOW_SPEC.md`
- 生成AI主導版 実装計画: `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AI_FIRST_IMPLEMENTATION_PLAN.md`
- 生成AI主導の提案資料作成仕様: `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AI_FIRST_PROPOSAL_SPEC.md`

## 1. 実装方針

最初の実装は、WebアプリではなくCodex skillとして成立する最小構成にする。

最優先は「写真・現況図・要望を受け取り、不足情報を質問し、ラフ提案資料を作る」こと。画像生成、MCP、CAD連携は後続段階に分ける。

実装方針は、生成AI主導とする。提案内容、現況理解、ヒアリング、プラン比較、工事項目、画像生成プロンプト、レイアウト意図はAIが作る。プログラムは保存、検証、整形、SVG描画、出力、バージョン管理を担当する。

設計原則:

- まずMarkdownとJSONで完結させる
- 推定情報と確定情報を必ず分ける
- 不明点は質問に回し、AIが勝手に確定しない
- プログラムが固定ロジックで提案内容を決めない
- AIが作った中間成果物を保存し、レビューできるようにする
- スクリプトはAI出力の整形と検証に集中する
- 出力は施工図ではなく初回提案資料と明記する
- 日本の外構実務に必要なルールを小さくDB化する
- Webアプリ化しやすいフォルダ構造とデータ構造にする

## 2. マイルストーン

### M0: OSS公開前の土台整備

目的:

リポジトリを第三者が見ても意図を理解できる状態にする。

[手順]

- `README.md` を日本語中心に整える
- `docs/SPEC.md` の英語・日本語の粒度を揃える
- `CONTRIBUTING.md` を追加する
- `SECURITY.md` を追加する
- `docs/REFERENCES.md` に参考OSSとライセンス注意を整理する
- GitHub公開時に不要なローカル案件データが混ざらないよう `.gitignore` を確認する

[検証]

- 初見の読者が「何をするOSSか」「何をしないOSSか」をREADMEだけで理解できる
- ライセンス、免責、参考OSSの扱いが明記されている
- `cases/` 以下の実案件データがGit管理されない

成果物:

- `README.md`
- `CONTRIBUTING.md`
- `SECURITY.md`
- `docs/REFERENCES.md`

### M1: Codex skill MVP

目的:

Codex上で `japanese-exterior-planner` skillとして、対話ヒアリングと提案資料生成の流れを実行できるようにする。

[手順]

- `skills/japanese-exterior-planner/SKILL.md` を実運用できる粒度に拡張する
- 入力確認、現況整理、質問、プラン生成、免責出力の順番を明文化する
- 回答フォーマットを固定する
- `templates/` を追加し、ヒアリング要約、プラン、提案書のテンプレートを作る
- サンプル案件を1つ作る

[検証]

- サンプル案件に対して、AIが不足情報を質問できる
- AIが「確定情報」「推定情報」「要確認情報」を分けて出力できる
- ラフプランA/B/Cが同じテンプレートで出力される
- 免責が毎回出力される

成果物:

- `skills/japanese-exterior-planner/SKILL.md`
- `templates/hearing-summary.md`
- `templates/plan.md`
- `templates/proposal.md`
- `examples/case-001/`

### M2: 案件フォルダ作成CLI

目的:

案件ごとの入力・作業中データ・出力を一定の構造で管理できるようにする。

[手順]

- `scripts/case_init.py` を実装する
- 案件ID、案件名、地域、新築/改修を受け取れるようにする
- `inputs/`, `working/`, `outputs/` を自動作成する
- `inputs/request.md` の雛形を生成する
- `working/hearing-state.json` の初期状態を生成する
- 実行方法を `scripts/README.md` に追記する

[検証]

- `python scripts/case_init.py --case-id case-001 --name "sample"` で案件フォルダが作成される
- 再実行時に既存案件を誤って上書きしない
- Windows PowerShellで動作する
- 生成されたJSONが構文エラーにならない

成果物:

- `scripts/case_init.py`
- `scripts/README.md`
- `examples/case-001/`

### M3: 参照DBのseed整備

目的:

AIの提案が毎回ぶれすぎないよう、日本向け外構ルール、工事項目、植栽、スタイルを参照できる形にする。

[手順]

- `references/japanese_exterior_rules.md` を増補する
- `references/work_items.json` の項目を20件程度まで増やす
- `references/japanese_plants_seed.json` の項目を20件程度まで増やす
- `references/style_presets.json` に最低5スタイルを用意する
- 各JSONに最低限のスキーマ方針をコメントではなく `docs/DATA_SCHEMA.md` に書く

[検証]

- すべてのJSONが `ConvertFrom-Json` で読み込める
- skillが各DBを参照してプランに反映できる
- 数値目安は「要専門家確認」扱いになっている

成果物:

- `references/japanese_exterior_rules.md`
- `references/work_items.json`
- `references/japanese_plants_seed.json`
- `references/style_presets.json`
- `docs/DATA_SCHEMA.md`

### M4: 提案資料生成

目的:

AIの回答とAI中間成果物を、施主または外構会社に渡せるMarkdown提案資料として整える。

[手順]

- `scripts/export_proposal.py` を実装する
- AIが作った `working/ai-proposal-draft.md` を優先して使う
- AIが作った `working/ai-plan-options.md`, `working/ai-work-items.md`, `working/ai-image-prompts.md` を最終成果物へ整形する
- AI中間成果物がない場合だけ、明示的なフォールバックとして固定サンプル出力を使う
- プランA/B/C、工事項目、追加確認事項、免責を含める
- 画像生成プロンプトを `outputs/image-prompts.md` に分離する
- サンプル案件で出力例を作る

[検証]

- サンプル案件から `outputs/proposal.md` が生成される
- 施工図ではない旨の免責が含まれる
- 未確定情報が「要確認」として残る
- 施主向けに読める日本語になっている
- AI中間成果物がある場合、固定A/B/C案に依存しない

成果物:

- `scripts/export_proposal.py`
- `outputs/proposal.md` のサンプル
- `outputs/image-prompts.md` のサンプル

### M5: 簡易SVG平面図生成

目的:

AIが考えた配置意図を、手描きレベルのラフ平面図SVGとして出力できるようにする。

[手順]

- `scripts/generate_svg_plan.py` を実装する
- AIが作った `working/ai-layout-plan.json` を優先して描画する
- `ai-layout-plan.json` がない場合は `hearing-state.json` の `plan_layout` を描画する
- 寸法不明箇所や推定箇所に「要確認」ラベルを出す
- `examples/case-001/outputs/plan-a.svg` を作る
- READMEに「施工図ではない」と明記する

[検証]

- SVGがブラウザで開ける
- ラフ図として配置意図が分かる
- 推定箇所が視覚的に分かる
- 入力JSONが不完全でもエラーで落ちず、要確認として出力できる
- プログラムが配置内容を決めず、AI生成レイアウトを描画している

成果物:

- `scripts/generate_svg_plan.py`
- `examples/case-001/outputs/plan-a.svg`

### M6: 画像生成プロンプト支援

目的:

ComfyUIや画像生成APIへ渡しやすいプロンプトを安定して作れるようにする。

[手順]

- `templates/image-prompt.md` を追加する
- スタイル、素材、植栽、残す要素、変える要素、変えてはいけない要素を分ける
- 日本語プロンプトと英語プロンプトを両方出す
- ネガティブプロンプトの雛形を作る
- 画像生成結果は寸法判断に使わない注意書きを入れる

[検証]

- サンプル案件で複数案のプロンプトが出力される
- 建物形状を変えない指示が含まれる
- AI生成画像の限界が明記される

成果物:

- `templates/image-prompt.md`
- `outputs/image-prompts.md`

### M7: MCP化の検討と最小実装

目的:

skill内に埋め込んだ参照DBを、将来的にMCPとして分離できる形にする。

[手順]

- `docs/MCP_DESIGN.md` を作成する
- Plant DB MCPのツール案を定義する
- Work Item DB MCPのツール案を定義する
- Plan Generator MCPのツール案を定義する
- まずは実装せず、I/O仕様を固める

[検証]

- skillから参照したい情報がMCP toolとして表現できる
- Webアプリ化しても同じI/Oを使えそうか確認できる
- APIキーや個人情報をMCPに渡しすぎない設計になっている

成果物:

- `docs/MCP_DESIGN.md`

### M8: Webアプリ化準備

目的:

Codex skillで固めたワークフローを、将来Webアプリへ移植できるようにする。

[手順]

- `docs/WEB_APP_DESIGN.md` を作成する
- 画面構成を定義する
- 案件データモデルを定義する
- BYOK方式と自社API課金方式を比較する
- 一般施主向けの質問UIを整理する

[検証]

- skill版のデータ構造をWebアプリでも使える
- ユーザーが何度も小分けに回答しなくてよいよう、質問がカテゴリ別にまとまっている
- 分からない項目を未回答のまま進められる
- APIキー、写真、図面の取り扱いリスクが整理されている

成果物:

- `docs/WEB_APP_DESIGN.md`

## 3. 優先順位

最短で使える形にするなら、次の順番で実装する。

1. M0: OSS公開前の土台整備
2. M1: Codex skill MVP
3. M2: 案件フォルダ作成CLI
4. M3: 参照DBのseed整備
5. M4: 提案資料生成
6. M5: 簡易SVG平面図生成
7. M6: 画像生成プロンプト支援
8. M7: MCP化の検討
9. M8: Webアプリ化準備

## 4. 初回実装スプリント

最初の1スプリントでは、M0からM2までを対象にする。

### Sprint 1 ゴール

第三者がリポジトリをcloneし、サンプル案件を作り、Codex skillとしてヒアリングとラフ提案の流れを試せる状態にする。

[手順]

- READMEを日本語化・公開向けに整える
- CONTRIBUTINGとSECURITYを追加する
- SKILL.mdを実運用向けに増補する
- templatesを追加する
- case_init.pyを実装する
- examples/case-001を追加する
- WORKLOGを更新する

[検証]

- JSON構文チェックが通る
- `case_init.py` がWindows PowerShellで動く
- サンプル案件の入力から、AIが質問すべき不足情報を列挙できる
- `README.md` から使い方が追える

## 5. 実装時の注意

- 実案件写真や個人情報はリポジトリに入れない
- 外構寸法や法規は出典不明の断定を避ける
- 施工可能性や安全性は専門家確認扱いにする
- 画像生成結果を実寸・設計根拠にしない
- 参考OSSのコードを直接コピーする場合はライセンスを確認する
- 日本語利用を主軸にしつつ、将来の海外利用を妨げない命名にする

## 6. 完了判定

初期リリース `v0.1.0` の完了条件:

- READMEに目的、非ゴール、使い方、免責がある
- Codex skillとして使うための `SKILL.md` がある
- サンプル案件がある
- 案件フォルダ作成CLIがある
- 参照DB seedがある
- 提案資料テンプレートがある
- JSON構文チェックが通る
- OSS公開時に実案件データが含まれていない

## 7. 次期実装テーマ

`ai_home_renovation_agent` の調査結果と生成AI主導方針を踏まえ、次期実装では次を優先する。

1. AI中間成果物の保存形式
2. Codex skill / agent のAI中間成果物作成フロー
3. `export_proposal.py` のAI出力対応
4. `generate_svg_plan.py` のAIレイアウト対応
5. AI出力検証ツール
6. 成果物バージョン管理
7. 修正指示ワークフロー
8. MCP / Webアプリ化設計

詳細な手順と検証方法は `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AI_FIRST_IMPLEMENTATION_PLAN.md` に定義する。
