# ai_home_renovation_agent 調査メモ

調査対象:

- URL: https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent
- ローカル確認先: `C:\Users\sgmxk\Desktop\AI\repos\github\external\awesome-llm-apps\advanced_ai_agents\multi_agent_apps\ai_home_renovation_agent`
- ライセンス: Apache-2.0

## 概要

`ai_home_renovation_agent` は、住宅の室内リノベーションを対象にした Google ADK ベースのマルチエージェント実装。

写真や要望文を入力し、現況分析、デザイン計画、工事ロードマップ、フォトリアルなイメージ生成までを一連の流れで扱う。分野は室内リノベーションだが、AI-exterior-planner が目指す「自然言語 + 現況写真 + 現況図から、提案資料やイメージを作る」流れと近い。

## 構成

主なファイル:

- `README.md`: 概要、セットアップ、利用例、マルチエージェント構成の説明
- `agent.py`: エージェント定義、ルーティング、専門エージェント、SequentialAgent
- `tools.py`: 画像生成、画像編集、アーティファクト管理、バージョン管理
- `requirements.txt`: Google ADK / Google GenAI / python-dotenv

エージェント構成:

- `HomeRenovationPlanner`
  - ルートの Coordinator / Dispatcher
  - 一般質問、既存レンダリング修正、新規計画を振り分ける
- `InfoAgent`
  - 一般的な説明や簡単な質問対応
- `RenderingEditor`
  - 既存レンダリング画像の反復修正
- `PlanningPipeline`
  - `SequentialAgent`
  - `VisualAssessor` -> `DesignPlanner` -> `ProjectCoordinator` の順に実行

## 参考にできる点

### 1. Coordinator / Dispatcher + Sequential Pipeline

外構版でも、全てを1つの巨大プロンプトにせず、役割を分ける構成が有効。

AI-exterior-planner では次のように置き換えられる。

- `InfoAgent`
  - 使い方説明、入力できる資料の案内、施工図ではないことの説明
- `SiteAssessor`
  - 現況写真、現況図、要望文から敷地条件を整理
  - 道路、建物、玄関、駐車場、庭、既存植栽、境界、見切り、排水、桝を抽出
- `ExteriorPlanner`
  - 外構案、ゾーニング、動線、駐車計画、植栽、目隠し、メンテナンス方針を作成
- `WorkCoordinator`
  - 工事項目、確認事項、概算前提、段階施工案、施主への次質問を整理
- `RenderingPromptAgent`
  - 外構イメージ生成用プロンプト、SVG平面図用レイアウト指示を作成

初期OSSでは Codex skill とスクリプト中心の構成にしているため、Google ADK をそのまま採用する必要はない。ただし、将来MCPやWebアプリ化するときの役割分担として参考になる。

### 2. 画像種別の自動判定

`VisualAssessor` は、アップロード画像を「現況写真」か「インスピレーション画像」か自動判定する前提で作られている。

外構版では次の分類が必要。

- 現況写真
- 現況平面図
- 参考イメージ
- 商品写真
- 施工例写真
- 測量図、配置図、建築図面の一部

特に現況平面図と参考イメージを混同すると危険なので、AI-exterior-planner では画像分類結果に `confidence` と `needs_user_confirmation` を持たせるのがよい。

### 3. レイアウト保持ルール

このリポジトリは、画像生成時に「既存の部屋レイアウトを変えない」ことを強く指示している。

外構では、次の要素を保持対象として扱う。

- 建物外形
- 玄関位置
- 道路境界
- 隣地境界
- 既存の門柱、塀、フェンス、土留め
- 排水桝、量水器、メーターボックス
- 残す植栽や庭石
- 高低差、階段、スロープ
- 駐車に必要な寸法と車両動線

AI-exterior-planner の `plan_layout` でも、保持対象には `locked: true`、未確認要素には `needs_confirmation: true` のような状態を追加すると扱いやすい。

### 4. SLC Formula

画像生成プロンプトで `Subject`, `Lighting`, `Camera` を分けている点は外構にも流用しやすい。

外構版の置き換え例:

- Subject
  - 建物、アプローチ、駐車場、門柱、フェンス、植栽、照明、舗装材
- Lighting
  - 晴天午前、夕景、夜景、植栽ライト、門柱灯、カーポート下の影
- Camera
  - 道路側アイレベル、玄関側、駐車場側、俯瞰、広角、施工例写真風

この考え方は、`templates/image-prompt.md` と `scripts/export_proposal.py` の画像プロンプト生成に反映できる。

### 5. アーティファクトのバージョン管理

`tools.py` は、生成画像や編集画像に `_v1`, `_v2` のようなバージョン番号を付け、セッション状態に履歴を持つ。

外構版でも以下の成果物にバージョン管理が欲しい。

- `proposal-v1.md`, `proposal-v2.md`
- `plan-a-v1.svg`, `plan-a-v2.svg`
- `image-prompt-v1.md`, `image-prompt-v2.md`
- `rendering-front-v1.png`, `rendering-front-v2.png`

初期はファイル名ルールだけでもよい。将来は `working/artifacts.json` のような台帳を追加すると、反復修正が扱いやすくなる。

### 6. 反復修正フロー

`RenderingEditor` は「白いキャビネットをクリーム色に」などの差分指示を、既存レンダリングに対して適用する。

外構版では次のような修正に対応したい。

- フェンスを高くする
- 駐車スペースを広げる
- 植栽を減らしてローメンテナンスにする
- 門柱を宅配ボックス付きにする
- アプローチを直線から曲線にする
- 夜景イメージにする
- 和モダン寄り、ナチュラル寄りに変更する

重要なのは、修正時にも保持条件を再適用すること。建物、道路境界、玄関、駐車寸法などを毎回プロンプトに入れる必要がある。

## そのまま使わない点

- 室内リノベーション向けで、外構工事特有の境界、高低差、排水、土留め、道路後退、建築確認、条例、近隣配慮には対応していない
- 費用や工期のルールは米国住宅・室内前提のため、日本の外構工事項目には合わない
- Google ADK と Gemini 前提の実装であり、Codex skill / MCP / ローカルCLI中心の初期構成には重い
- フォトリアルレンダリングを強く重視しているが、AI-exterior-planner ではまずラフ平面図、ヒアリング、提案資料を優先する
- コードを直接コピーする場合は Apache-2.0 の表示やNOTICEの要否を確認する必要がある

## AI-exterior-planner への反映候補

短期:

- `templates/image-prompt.md` を外構版 SLC 形式に更新する
- `working/hearing-state.json` の `plan_layout` に `locked` と `needs_confirmation` を追加する
- `scripts/export_proposal.py` の画像生成プロンプトに「保持条件」を必ず出す

中期:

- `scripts/run_pipeline.py` を追加し、提案書、SVG、画像プロンプトを一括生成する
- `working/artifacts.json` を追加し、成果物の版管理を始める
- 写真/図面/参考画像の分類結果を `working/image-index.json` に保存する

長期:

- MCP化して、外構案件フォルダ、参照DB、成果物生成をツールとして呼び出せるようにする
- Webアプリ化する場合は、Coordinator / Dispatcher パターンでヒアリング、現況整理、提案生成、修正依頼を分ける
- 日本外構向けの単価・植物・工事項目DBをMCPまたはJSON DBとして分離する

## 結論

このリポジトリは、外構用のコードとして直接流用するより、エージェント分割、画像種別判定、保持条件、SLCプロンプト、バージョン管理、反復修正フローの参考として有用。

AI-exterior-planner の現段階では、まず `plan_layout` と画像プロンプトに「保持条件」を明示し、成果物の版管理を追加するのが最も効果が大きい。
