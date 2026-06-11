# 参照データスキーマ

作成日: 2026-05-04

このドキュメントは、`references/` 以下のJSON seedデータの形を定義する。

現時点のデータは初期提案用のseedであり、施工可否、地域適合、法規、見積、植栽生育を保証するものではない。

## 共通方針

- JSONにはコメントを書かない
- IDは英小文字、数字、ハイフン、アンダースコアのみを使う
- 表示名は日本語を基本にする
- 不明な値は空文字ではなく、必要に応じて `"unknown"` または `"要確認"` とする
- 数値目安を追加する場合は、専門家確認または出典確認が必要である

## `references/japanese_plants_seed.json`

日本向け植栽候補のseed。

### 形式

```json
[
  {
    "id": "aodamo",
    "name_ja": "アオダモ",
    "type": "中高木",
    "evergreen": false,
    "uses": ["シンボルツリー", "ナチュラル"],
    "sun": ["日向", "半日陰"],
    "maintenance": "中",
    "notes": "自然樹形を活かしやすい。地域や日照条件の確認が必要。"
  }
]
```

### フィールド

- `id`: 植栽ID
- `name_ja`: 和名または流通名
- `type`: `高木` / `中高木` / `中木` / `低木` / `下草` / `グランドカバー` など
- `evergreen`: 常緑なら `true`、落葉なら `false`
- `uses`: 用途。例: `シンボルツリー`, `目隠し`, `和モダン`, `省管理`
- `sun`: 日照条件。例: `日向`, `半日陰`, `日陰`
- `maintenance`: `低` / `中` / `高`
- `notes`: 注意点

## `references/style_presets.json`

外構テイストのプリセット。

### 形式

```json
[
  {
    "id": "simple-modern",
    "name_ja": "シンプルモダン",
    "priority": ["駐車場", "雑草対策", "省管理"],
    "materials": ["土間コンクリート", "機能門柱", "目隠しフェンス"],
    "plants": ["アオダモ", "ソヨゴ", "タマリュウ"],
    "notes": "直線的で管理しやすい構成。色数を抑える。"
  }
]
```

### フィールド

- `id`: スタイルID
- `name_ja`: 表示名
- `priority`: 向いている要望
- `materials`: 相性のよい素材・外構要素
- `plants`: 相性のよい植栽候補
- `notes`: 提案時の注意点

## `references/work_items.json`

外構・造園の工事項目seed。

### 形式

```json
[
  {
    "id": "concrete_driveway",
    "name_ja": "土間コンクリート",
    "category": "舗装",
    "check_points": ["面積", "勾配", "排水先", "目地", "車両重量"],
    "quantity_basis": "m2",
    "site_check_required": true,
    "notes": "勾配と排水は現地確認が必要。"
  }
]
```

### フィールド

- `id`: 工事項目ID
- `name_ja`: 表示名
- `category`: 工事項目カテゴリ
- `check_points`: 現地確認・ヒアリングで確認する項目
- `quantity_basis`: 数量拾いの単位または考え方。例: `m2`, `m`, `箇所`, `式`
- `site_check_required`: 現地確認が必要なら `true`
- `notes`: 注意点

## 互換性

スクリプトは、既存の最小フィールドだけでも動くようにする。ただし、今後の提案精度向上のため、上記フィールドを基本形とする。

## `working/hearing-state.json`

案件ごとのヒアリング状態を保存するJSON。`scripts/case_init.py` が初期状態を作成する。

### 主要フィールド

- `case_id`: 案件ID
- `name`: 案件名
- `region`: 地域
- `project_type`: `new` / `renovation` / `partial` / `unknown`
- `confirmed`: 確定情報
- `inferred`: AI推定情報
- `needs_confirmation`: 要確認情報
- `questions`: まとめて確認したい質問
- `plans`: 将来的なプラン案データ
- `plan_layout`: 簡易SVG平面図用の配置データ

## `working/image-index.json`

案件ごとの入力画像・図面分類台帳を保存するJSON。`scripts/case_init.py` が初期状態を作成し、`scripts/refresh_image_index.py` が `inputs/photos/` と `inputs/site-plan/` を走査して更新する。

この台帳は、現況写真、現況平面図、参考画像、商品写真の混同を避けるために使う。初期段階では、フォルダ規則からの仮分類を入れ、人間またはCodexが確認・修正する。

### 形式

```json
{
  "schema": "ai-exterior-planner.image-index.v1",
  "case_dir": "C:\\path\\to\\case",
  "case_id": "case-001",
  "updated_at": "2026-05-10T00:00:00+00:00",
  "assets": [
    {
      "id": "photos-0001",
      "path": "inputs/photos/front-view.jpg",
      "filename": "front-view.jpg",
      "input_group": "photos",
      "media_kind": "image",
      "classification": "current_photo",
      "classification_source": "folder_rule",
      "confidence": 0.55,
      "needs_user_confirmation": true,
      "reviewed": false,
      "tags": ["道路側", "全景"],
      "notes": "",
      "status": "active"
    }
  ]
}
```

### フィールド

- `id`: 台帳内ID
- `path`: 案件フォルダからの相対パス
- `filename`: 元ファイル名
- `input_group`: `photos` または `site-plan`
- `media_kind`: `image` または `pdf`
- `classification`: `current_photo` / `site_plan` / `reference_image` / `product_image` / `unknown`
- `classification_source`: `folder_rule` / `manual` / `ai_guess`
- `confidence`: 分類確信度。0.0から1.0
- `needs_user_confirmation`: ユーザー確認が必要なら `true`
- `reviewed`: 人間またはCodexが分類確認済みなら `true`
- `tags`: 自由タグ
- `notes`: 補足メモ
- `status`: `active` または `missing`

### 運用メモ

- `inputs/photos/` に置いた参考画像や商品写真も、この台帳で `reference_image` や `product_image` に変更して扱える
- `inputs/site-plan/` のPDFや補助スケッチも同じ台帳で管理できる
- 画像生成プロンプト作成時は、`current_photo` と `site_plan` を現況根拠として優先し、`reference_image` はテイスト参照として扱う

### `plan_layout` 形式

`scripts/generate_svg_plan.py` は `plan_layout` があればそれを優先して描画する。ない場合は内蔵デフォルト配置を使う。

```json
{
  "canvas": {
    "width": 1000,
    "height": 720
  },
  "site": {
    "x": 90,
    "y": 100,
    "width": 600,
    "height": 520,
    "label": "敷地外形（仮）"
  },
  "road": {
    "x": 90,
    "y": 620,
    "width": 600,
    "height": 62,
    "label": "道路"
  },
  "elements": [
    {
      "kind": "parking",
      "shape": "rect",
      "x": 115,
      "y": 430,
      "width": 215,
      "height": 165,
      "label": "駐車 1",
      "sub_label": "普通車想定",
      "needs_confirmation": true
    }
  ]
}
```

### `plan_layout.elements[]`

- `kind`: 要素種別。例: `house`, `entrance`, `parking`, `approach`, `garden`, `planting`, `privacy`, `gate`, `utility`
- `shape`: `rect` または `circle`
- `x`, `y`, `width`, `height`: `rect` 用の仮座標
- `cx`, `cy`, `r`: `circle` 用の仮座標
- `label`: 表示ラベル
- `sub_label`: 補助ラベル
- `needs_confirmation`: 要確認ラベルを出す場合は `true`

注意:

- 座標はSVG上の仮座標であり、実寸ではない
- 境界、寸法、高低差、排水は必ず現地確認が必要

## AI中間成果物

生成AI主導版では、AIが考えた内容を `working/` に中間成果物として保存する。

```text
working/
  ai-site-assessment.md
  ai-hearing-questions.md
  ai-plan-options.md
  ai-work-items.md
  ai-image-prompts.md
  ai-layout-plan.json
  ai-proposal-draft.md
```

`scripts/case_init.py` は、上記Markdownファイルをテンプレートとして作成する。テンプレートには `AI_EXTERIOR_PLANNER_TEMPLATE` マーカーが含まれる。`scripts/export_proposal.py` は、このマーカーが残っているファイルを未作成扱いにする。

修正指示後の改訂版AI中間成果物は、次のようなバージョン付きファイル名を使える。

```text
working/
  ai-plan-options-v2.md
  ai-work-items-v2.md
  ai-image-prompts-v2.md
  ai-proposal-draft-v2.md
  ai-layout-plan-v2.json
```

`scripts/apply_revision.py` は、`working/revisions.json` に記録した修正指示の次版として、これらのファイルを自動で準備する。`scripts/run_pipeline.py --revision-version 1 --ai-version 2` のように指定すると、改訂版AI中間成果物を優先して出力できる。

### `working/ai-layout-plan.json`

AIが作成するSVG描画用のラフレイアウトJSON。

`scripts/generate_svg_plan.py` は、`template_status` が `"template"` ではない `working/ai-layout-plan.json` または `working/ai-layout-plan-vN.json` があれば、それを `hearing-state.json` の `plan_layout` より優先して描画する。

### 形式

```json
{
  "canvas": {
    "width": 1000,
    "height": 720
  },
  "site": {
    "x": 90,
    "y": 100,
    "width": 600,
    "height": 520,
    "label": "敷地外形（仮）",
    "locked": true,
    "source": "site_plan",
    "confidence": 0.7
  },
  "road": {
    "x": 90,
    "y": 620,
    "width": 600,
    "height": 62,
    "label": "道路",
    "locked": true,
    "source": "site_plan",
    "confidence": 0.7
  },
  "elements": [
    {
      "kind": "parking",
      "shape": "rect",
      "x": 115,
      "y": 430,
      "width": 215,
      "height": 165,
      "label": "普通車駐車",
      "sub_label": "寸法要確認",
      "reason": "駐車2台化の要望を優先するため",
      "needs_confirmation": true,
      "locked": false,
      "source": "ai_proposal",
      "confidence": 0.6
    }
  ]
}
```

### フィールド

- `template_status`: テンプレートの場合は `"template"`。AI作成済みとして使う場合は削除する
- `canvas`: SVGキャンバス
- `site`: 敷地外形。実寸ではなく仮座標
- `road`: 道路。実寸ではなく仮座標
- `elements`: 描画要素
- `kind`: 要素種別
- `shape`: `rect` または `circle`
- `label`: 表示ラベル
- `sub_label`: 補助ラベル
- `reason`: AIがその配置にした理由
- `locked`: 保持すべき要素なら `true`
- `needs_confirmation`: 現地確認が必要なら `true`
- `source`: 判断元。例: `user_request`, `site_plan`, `photo`, `ai_proposal`
- `confidence`: AI判断の確信度。0.0から1.0

注意:

- `ai-layout-plan.json` は施工図ではない
- 実寸、境界、高低差、排水、法規適合を保証しない
- `locked` は「AIが勝手に変えない」ための印であり、現地確認済みを意味しない

## `working/revisions.json`

ユーザーの修正指示を記録するJSON。`scripts/apply_revision.py` が作成・追記する。

修正指示そのものはAIが解釈する。プログラムは、解釈結果を保存し、保持条件に触れそうな語句を警告し、次のAI改訂作業につなげる。

### 形式

```json
{
  "case_dir": "C:\\path\\to\\case",
  "schema": "ai-exterior-planner.revisions.v1",
  "revisions": [
    {
      "version": 1,
      "next_ai_version": 2,
      "created_at": "2026-05-07T00:00:00+00:00",
      "status": "recorded",
      "change_request": "フェンスを高くして、植栽を減らしたい",
      "keep": ["玄関横の既存樹"],
      "change": ["フェンス高さ", "植栽量"],
      "do_not_change": ["建物外形", "玄関位置", "道路境界"],
      "needs_confirmation": ["フェンス高さの法規", "境界", "風圧", "近隣配慮"],
      "warnings": ["`境界` は保持条件または現地確認対象に関わる可能性があります。変更前に確認してください。"],
      "locked_terms_checked": ["建物", "玄関", "道路境界"],
      "revision_diff_markdown": "working/revision-diff-v1.md",
      "next_ai_outputs": {
        "plan_options": "working/ai-plan-options-v2.md",
        "layout_plan": "working/ai-layout-plan-v2.json",
        "work_items": "working/ai-work-items-v2.md",
        "image_prompts": "working/ai-image-prompts-v2.md",
        "proposal_draft": "working/ai-proposal-draft-v2.md"
      }
    }
  ]
}
```

### 関連ファイル

`scripts/apply_revision.py` は、各修正ごとに次のMarkdownも作成する。

```text
working/revision-v1.md
working/revision-v2.md
working/revision-diff-v1.md
working/revision-diff-v2.md
```

`revision-vN.md` は、AIが次の改訂版中間成果物を作るための作業指示として使う。`revision-diff-vN.md` は、前版と改訂版AI中間成果物の差分確認に使う。

注意:

- `revisions.json` は最終提案資料ではなく、修正指示の台帳
- 既存の `outputs/` は `apply_revision.py` では上書きしない
- 実際の改訂内容は、AIが `ai-*-vN.md` と `ai-layout-plan-vN.json` を更新してから出力する
- 保持条件に関わる修正は警告に残し、施工可否や法規適合は断定しない

## `working/artifacts.json`

生成済み成果物の履歴を記録するJSON。`--versioned` を指定した出力時に、`scripts/export_proposal.py`, `scripts/generate_svg_plan.py`, `scripts/run_pipeline.py` が追記する。

通常出力の `outputs/proposal.md` や `outputs/plan-a.svg` は上書きされる可能性がある。履歴として残したい場合は、`--versioned` を使う。

### 形式

```json
{
  "schema": "ai-exterior-planner.artifacts.v1",
  "case_dir": "C:\\path\\to\\case",
  "artifacts": [
    {
      "id": "proposal",
      "version": 1,
      "path": "outputs/proposal-v1.md",
      "created_at": "2026-05-07T00:00:00+00:00",
      "source": [
        "working/hearing-state.json",
        "working/ai-proposal-draft.md"
      ],
      "revision_version": null,
      "notes": "proposal markdown export"
    },
    {
      "id": "plan-a",
      "version": 1,
      "path": "outputs/plan-a-v1.svg",
      "created_at": "2026-05-07T00:00:00+00:00",
      "source": [
        "working/hearing-state.json",
        "working/ai-layout-plan.json"
      ],
      "revision_version": null,
      "notes": "svg plan export"
    }
  ]
}
```

### フィールド

- `id`: 成果物ID。例: `proposal`, `plan-a`, `image-prompts`
- `version`: 成果物バージョン
- `path`: 案件フォルダからの相対パス
- `created_at`: UTC ISO日時
- `source`: 生成元ファイル
- `revision_version`: `working/revisions.json` の修正バージョンと紐付ける場合に使う
- `notes`: 生成メモ

### ファイル名ルール

`--versioned` を使う場合、ファイル名は次の形にする。

```text
outputs/proposal-v1.md
outputs/proposal-v2.md
outputs/plan-a-v1.svg
outputs/plan-a-v2.svg
```

注意:

- バージョン付き成果物は既存成果物を上書きしないための履歴ファイル
- 修正指示と紐付けたい場合は `--revision-version` を指定する
- 通常出力とバージョン付き出力は併用できる
