# scripts

ローカル実行用の補助スクリプト置き場です。

## case_init.py

案件フォルダを作成します。

```powershell
python scripts/case_init.py --case-id case-001 --name "駐車場拡張の相談" --region "関東" --project-type renovation
```

作成される構成:

```text
cases/case-001/
  inputs/
    request.md
    photos/
    site-plan/
  working/
    hearing-state.json
    assumptions.json
    extracted-site-notes.md
  outputs/
    .gitkeep
```

既存の案件フォルダがある場合は上書きしません。
作成される `working/hearing-state.json` には、簡易SVG平面図用の `plan_layout` 雛形も含まれます。
また、生成AI主導の提案作成用に `working/ai-*.md` と `working/ai-layout-plan.json` の雛形も作成されます。
`working/image-index.json` も作成され、入力画像・図面の分類台帳として使えます。

## refresh_image_index.py

`inputs/photos/` と `inputs/site-plan/` を走査し、`working/image-index.json` を更新します。

```powershell
python scripts/refresh_image_index.py --case-dir examples/case-001
```

このスクリプトは、フォルダ規則から `current_photo` や `site_plan` を仮分類し、手動で確認すべき項目は `needs_user_confirmation: true` のまま残します。

## export_proposal.py

案件フォルダの `working/hearing-state.json` から、初回提案用Markdownを生成します。
`references/style_presets.json` と `references/work_items.json` を参照し、案件内容に合いそうなスタイルと工事項目を簡易スコアリングで選びます。
ただし、`working/ai-*.md` にAI作成済みの中間成果物がある場合は、それを優先して `outputs/` へ整形します。テンプレートマーカー `AI_EXTERIOR_PLANNER_TEMPLATE` が残っているファイルは未作成扱いです。

```powershell
python scripts/export_proposal.py --case-dir examples/case-001
```

生成されるファイル:

```text
outputs/
  hearing-summary.md
  plan-a.md
  plan-b.md
  plan-c.md
  work-items.md
  image-prompts.md
  proposal.md
```

## generate_svg_plan.py

案件フォルダの `working/hearing-state.json` から、簡易ラフ平面図SVGを生成します。
`working/ai-layout-plan.json` がAI作成済みの場合はそれを優先して描画します。ない場合は `hearing-state.json` の `plan_layout` を使います。どちらもない場合は内蔵デフォルト配置を使います。

```powershell
python scripts/generate_svg_plan.py --case-dir examples/case-001 --output outputs/plan-a.svg
```

生成されるファイル:

```text
outputs/
  plan-a.svg
```

注意:

- SVGは配置意図を共有するためのラフ図です。
- 縮尺、寸法、境界、高低差、排水は確定情報ではありません。
- 施工図として使わないでください。

## run_pipeline.py

案件フォルダから、提案Markdown一式と簡易SVG平面図をまとめて生成します。

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001
```

生成されるファイル:

```text
outputs/
  hearing-summary.md
  plan-a.md
  plan-b.md
  plan-c.md
  work-items.md
  image-prompts.md
  proposal.md
  plan-a.svg
```

SVGを生成しない場合:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --skip-svg
```

ツール連携向けにJSONで結果を出す場合:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --json
```

成果物を上書きせず、`proposal-v1.md` や `plan-a-v1.svg` として保存する場合:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --versioned
```

修正指示と成果物バージョンを紐付ける場合:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --versioned --revision-version 1
```

修正指示に対応する改訂版AI中間成果物を明示して生成する場合:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --versioned --revision-version 1 --ai-version 2
```

AI中間成果物を検証してから生成する場合:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --validate
```

警告も失敗扱いにする場合:

```powershell
python scripts/run_pipeline.py --case-dir examples/case-001 --strict-validation
```

## validate_ai_outputs.py

`working/ai-*.md` と `working/ai-layout-plan.json` を検証します。

```powershell
python scripts/validate_ai_outputs.py --case-dir examples/case-001
```

確認すること:

- AI中間成果物がテンプレートのままではないか
- 必須セクションがあるか
- 施工可否、法規、境界、排水、構造安全性、見積金額を断定していないか
- `ai-layout-plan.json` がSVG描画可能な構造か
- `locked` と `needs_confirmation` が含まれているか

JSONで結果を出す場合:

```powershell
python scripts/validate_ai_outputs.py --case-dir examples/case-001 --json
```

改訂版AI中間成果物を検証する場合:

```powershell
python scripts/validate_ai_outputs.py --case-dir examples/case-001 --ai-version 2
```

## バージョン付き出力

`export_proposal.py` と `generate_svg_plan.py` は個別にも `--versioned` を指定できます。

```powershell
python scripts/export_proposal.py --case-dir examples/case-001 --versioned
python scripts/generate_svg_plan.py --case-dir examples/case-001 --versioned
```

`--versioned` を使うと、生成履歴が `working/artifacts.json` に記録されます。

## apply_revision.py

ユーザーの修正指示を `working/revisions.json` に記録し、AIが改訂案を作るための `working/revision-vN.md` を生成します。あわせて、次版AI中間成果物として `working/ai-plan-options-v2.md` や `working/ai-layout-plan-v2.json` などを自動で準備し、`working/revision-diff-vN.md` も作成します。

```powershell
python scripts/apply_revision.py --case-dir examples/case-001 --change-request "フェンスを高くして、植栽を減らしたい" --keep "玄関横の既存樹" --change "フェンス高さ;植栽量" --do-not-change "建物外形;玄関位置;道路境界" --needs-confirmation "フェンス高さの法規;境界;近隣配慮"
```

JSONで結果を出す場合:

```powershell
python scripts/apply_revision.py --case-dir examples/case-001 --change-request "駐車場をもう少し広くしたい" --json
```

注意:

- 既存の `outputs/` は上書きしません。
- 修正指示の記録後、AIは `working/ai-plan-options-v2.md` や `working/ai-layout-plan-v2.json` など次版ファイルを更新し、検証後に `run_pipeline.py --revision-version 1 --ai-version 2` で再出力する流れです。
- 建物、玄関、道路境界、桝、既存植栽など保持条件に触れそうな指示は警告として記録します。

## render_revision_diff.py

修正前後のAI中間成果物差分を `working/revision-diff-vN.md` として再生成します。

```powershell
python scripts/render_revision_diff.py --case-dir examples/case-001 --revision-version 1
```
