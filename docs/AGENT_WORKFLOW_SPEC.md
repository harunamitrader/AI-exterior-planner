# エージェント型ワークフロー仕様

作成日: 2026-05-06

## 1. 位置づけ

このドキュメントは、AI-exterior-planner を「外構プランナー用のエージェント型ワークフロー」として扱うための仕様を定義する。

初期実装は Codex skill とローカルCLIを前提にする。将来的にMCP、Webアプリ、BYOK型AI連携へ拡張する場合も、ここで定義する役割分担とデータ構造を基本にする。

本ワークフローは、生成AIが提案内容を考えることを前提にする。プログラムは提案判断を固定ロジックで代替せず、AI出力の保存、検証、整形、描画、出力を担当する。

参考:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\REFERENCE_HOME_RENOVATION_AGENT.md`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\SPEC.md`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\DATA_SCHEMA.md`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\docs\AI_FIRST_PROPOSAL_SPEC.md`

## 2. ゴール

- 施主の自然言語要望、現況写真、簡易現況図から初回提案のたたき台を作る
- 足りない情報をAI側がまとめて質問する
- 確定情報、AI推定情報、要確認情報を分ける
- 建物、道路、境界、玄関、桝、既存物などの保持条件を明示する
- ラフプラン、簡易SVG平面図、画像生成プロンプト、工事項目、提案資料を出力する
- 反復修正に対応できるよう、成果物を版管理しやすい形にする
- 固定プリセットではなく、生成AIが案件ごとに提案内容を作る

## 3. 非ゴール

- 施工図の自動作成
- 法規適合や条例適合の最終判断
- 境界確定、測量、排水設計、構造安全性判断
- 正確な数量拾い、見積金額の自動確定
- AI生成画像を完成保証や施工可否の根拠にすること

## 4. ワークフロー全体

```text
User Input
  -> Intake / Info
  -> Input Classifier
  -> Site Assessor
  -> Hearing Planner
  -> Exterior Planner
  -> Work Coordinator
  -> Drawing / Prompt Generator
  -> Proposal Exporter
  -> Revision Handler
```

初期のCodex skill版では、これらを別プロセスのエージェントとして実装しなくてもよい。`SKILL.md` の手順、`working/hearing-state.json`、各スクリプトで役割を分ける。

## 5. 役割定義

### 5.1 Intake / Info

目的:

- ユーザーに使い方を説明する
- 入力できる資料を案内する
- 施工図や見積書ではなく、初回提案用のラフ資料であることを明示する

主な出力:

- 入力案内
- 免責
- 案件フォルダ作成に必要な最小情報

### 5.2 Input Classifier

目的:

- 入力ファイルを種類別に分類する
- 現況写真、現況平面図、参考イメージ、商品写真、施工例写真、建築図面の一部などを分ける

分類結果は将来的に `working/image-index.json` に保存する。

```json
{
  "files": [
    {
      "path": "inputs/photos/front.jpg",
      "type": "current_photo",
      "confidence": 0.82,
      "needs_user_confirmation": true,
      "notes": "道路側から撮影した現況写真と思われる"
    }
  ]
}
```

注意:

- 判定に自信がない場合は必ず `needs_user_confirmation: true` にする
- 現況図と参考イメージを混同しない
- 個人情報、表札、車両ナンバーが写る可能性を警告する

### 5.3 Site Assessor

目的:

- 現況写真、現況図、要望文から敷地条件を整理する
- 確定情報、AI推定情報、要確認情報へ振り分ける
- 保持すべき要素を抽出する

抽出対象:

- 建物外形
- 玄関位置
- 道路位置
- 駐車スペース候補
- 既存アプローチ
- 門柱、塀、フェンス
- 植栽、庭石、花壇
- 雨水桝、汚水桝、量水器、ガスメーター
- 高低差、階段、スロープ
- 隣地境界、道路境界

### 5.4 Hearing Planner

目的:

- 足りない情報をまとめて質問する
- ユーザーが分からない項目を未回答のまま進められるようにする

質問カテゴリ:

- 必須
- 任意
- 分かれば回答
- 現地確認推奨

質問は1回3問のような固定上限を設けない。初回はカテゴリ別にまとめて提示する。

### 5.5 Exterior Planner

目的:

- 生成AIが外構ラフプランを複数案作る
- 予算、優先順位、使い勝手、メンテナンス性を考慮する

標準案:

- A案: 低予算・機能優先
- B案: バランス型
- C案: 意匠・快適性重視

注意:

- A/B/Cの形式は出力上の整理方法であり、案の中身は固定プリセットではなくAIが作る
- 参照DBは候補提示に使い、最終的な採用理由はAIが説明する

各案に含める内容:

- コンセプト
- 駐車計画
- アプローチ計画
- 門まわり
- 目隠し・境界
- 植栽
- 雑草対策
- メリット
- デメリット
- 追加確認事項

### 5.6 Work Coordinator

目的:

- 工事項目を整理する
- 現地確認が必要な項目を明示する
- 概算や工程の前提を作る

参照データ:

- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\references\work_items.json`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\references\style_presets.json`
- `C:\Users\sgmxk\Desktop\AI\repos\github\harunamitrader\AI-exterior-planner\references\japanese_plants_seed.json`

### 5.7 Drawing / Prompt Generator

目的:

- AIが作成した `plan_layout` または `ai-layout-plan.json` から簡易SVG平面図を生成する
- AIが画像生成用プロンプトを作る
- 変えてはいけない要素を明示する

プログラムの役割:

- AIが作ったレイアウトJSONを検証する
- SVGとして描画する
- 要確認、保持条件、免責を表示する
- 配置計画そのものは固定ロジックで決めない

画像生成プロンプトは、外構版SLC形式で整理する。

- Subject: 外構要素、素材、植栽、建物、道路、門まわり
- Lighting: 日中、夕景、夜景、外構照明、自然光
- Camera: 道路側、玄関側、俯瞰、アイレベル、施工例写真風

### 5.8 Proposal Exporter

目的:

- 施主または外構会社に渡せるMarkdown提案資料を出力する
- ヒアリング要約、ラフプラン、SVG、工事項目、画像生成プロンプト、免責をまとめる
- AIが作った中間成果物を最終成果物へ整形する

注意:

- 提案本文、工事項目、案の比較、画像生成プロンプトはAI作成を基本にする
- プログラムは固定プランを生成せず、見出し、順序、ファイル分割、免責挿入を担当する

出力先:

- `outputs/hearing-summary.md`
- `outputs/plan-a.md`
- `outputs/plan-b.md`
- `outputs/plan-c.md`
- `outputs/plan-a.svg`
- `outputs/work-items.md`
- `outputs/image-prompts.md`
- `outputs/proposal.md`

### 5.9 Revision Handler

目的:

- ユーザーの修正指示を既存案へ反映する
- 「残す要素」「変える要素」「変えてはいけない要素」を毎回再確認する
- 成果物を上書きせず、版管理できるようにする

修正例:

- 駐車スペースを広げる
- フェンスを高くする
- 植栽を減らしてローメンテナンスにする
- 門柱を宅配ボックス付きにする
- 夜景イメージにする
- 和モダン寄りにする

## 6. 保持条件

AIは、提案や画像生成で以下を勝手に変えてはいけない。

- 建物外形
- 玄関位置
- 道路位置
- 隣地境界、道路境界
- 既存の桝、量水器、ガスメーター
- 残す指定のある植栽、庭石、塀、フェンス
- 高低差、階段、スロープ
- 駐車寸法と車両動線に関わる前提

`plan_layout.elements[]` には将来的に次のフィールドを追加する。

```json
{
  "kind": "house",
  "label": "建物",
  "locked": true,
  "needs_confirmation": false,
  "source": "site_plan",
  "confidence": 0.9
}
```

## 7. 成果物バージョン管理

初期はファイル名ルールで管理する。

```text
outputs/
  proposal-v1.md
  proposal-v2.md
  plan-a-v1.svg
  plan-a-v2.svg
  image-prompts-v1.md
  image-prompts-v2.md
```

中期では `working/artifacts.json` を追加する。

```json
{
  "artifacts": [
    {
      "id": "proposal",
      "version": 1,
      "path": "outputs/proposal-v1.md",
      "created_at": "2026-05-06T10:00:00+09:00",
      "source": ["working/hearing-state.json"],
      "notes": "初回提案"
    }
  ]
}
```

## 8. エラーと未確定情報の扱い

- 入力不足で止めず、仮定と要確認を明示して進める
- 寸法が不明な場合は仮寸法として扱う
- 境界、排水、高低差、法規は必ず要確認に残す
- 画像分類の信頼度が低い場合は、ユーザー確認を促す
- JSONが壊れている場合は、どのファイルのどの項目が問題かを返す

## 9. 受け入れ条件

最小実装の受け入れ条件:

- `case_init.py` で新規案件フォルダを作成できる
- `hearing-state.json` に `plan_layout` が含まれる
- `export_proposal.py` で提案Markdown一式を生成できる
- `generate_svg_plan.py` でラフSVGを生成できる
- 出力に免責、要確認、保持条件が含まれる
- サンプル案件で一連の流れを再現できる

AI主導実装の受け入れ条件:

- AIが `working/ai-*.md` と `working/ai-layout-plan.json` を作る
- `export_proposal.py` はAI中間成果物を整形する
- `generate_svg_plan.py` はAIレイアウトJSONを描画する
- 固定プリセットは明示的なフォールバック扱いになっている

次期実装の受け入れ条件:

- 入力画像の分類結果を保存できる
- 成果物の版管理ができる
- 修正指示から次バージョンの提案資料またはSVGを生成できる
- 画像生成プロンプトに外構版SLCと保持条件が含まれる
