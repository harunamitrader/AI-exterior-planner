# 外構・ランドスケープAIツール調査メモ

作成日: 2026-06-09

調査対象:

- Hadaa
  - https://hadaa.app/
- mnml.ai Landscape AI
  - https://mnml.ai/app/landscape-ai
  - https://mnml.ai/
- Archivinci AI Landscape
  - https://www.archivinci.com/
  - https://www.archivinci.com/architecture-ai-tools/ai-landscape-design
  - https://www.archivinci.com/pricing

## 概要

3サービスとも「外構・ランドスケープの初回提案やビジュアル化を高速化する」方向では共通しているが、重心は異なる。

- Hadaa
  - 外構専用色が最も強い
  - 写真からの自動提案、植栽ガイド、Blueprint、BOQ まで含めた一気通貫型
- mnml.ai Landscape AI
  - 建築ビジュアライゼーション基盤の中の Landscape モジュール
  - レンダリング条件の細かな制御や周辺ツール群の厚さが強み
- Archivinci
  - 建築・外構を横断する archviz 系プラットフォーム
  - 複数案生成、選択的編集、動画化、マスタープラン可視化などの表現系が強い

AI-exterior-planner の観点では、3サービスとも「提案内容をAIに寄せ、プログラムは入力整理・整形・出力・履歴管理に徹する」という設計と相性がよい。ただし、商用サービス側で強いのは主にフォトリアル表現と提案パッケージングであり、境界、高低差、排水、法規、構造安全性を確定できるわけではない点は共通している。

## 比較サマリー

| 項目 | Hadaa | mnml.ai Landscape AI | Archivinci AI Landscape |
| --- | --- | --- | --- |
| 位置づけ | 外構専用に寄せた AI landscape design platform | 建築AIレンダリング基盤の landscape モジュール | 建築 visualization 基盤の landscape/exterior 含むモジュール |
| 主な入力 | 庭写真、複数写真、スケッチ、CAD | 実景写真、スケッチ、3Dモデルのキャプチャ、参照画像 | 写真、スケッチ、3Dモデルのスクリーンショット |
| 主な出力 | フォトリアル案、複数視点案、植栽ガイド、Blueprint、BOQ | フォトリアル外構レンダリング、複数スタイル案 | フォトリアル案、Before/After、選択編集、動画、マスタープラン着彩 |
| 強み | 外構専用ワークフロー、Autopilot、植栽/数量系の付加価値 | レンダリング制御の細かさ、周辺ツール群、参照画像活用 | 変形・比較・動画など表現系の広さ、価格の柔軟性 |
| 注意点 | 植栽ロジックは米国の USDA zone 前提が強い | 提案内容そのものより visual exploration 寄り | 公式の landscape 固有仕様はやや抽象的で、専門ロジックは読み取りづらい |
| AI-exterior-planner への示唆 | 画像分類、SLC、保持条件、提案パック化 | カメラ/天候/密度などの明示パラメータ化 | Before/After、差分修正、動画や複数案比較の流れ |

## 1. Hadaa

## 1.1 どういうツールか

Hadaa は、外構・庭・エクステリア向けに特化した AI landscape design platform。

公式説明では、単なる汎用画像生成ではなく、

- 敷地の見え方
- 植物の気候適合
- ランドスケープデザインの視覚ルール

をまとめて扱う「purpose-built」な外構向けサービスとして位置づけている。

対象ユーザーは二層ある。

- 一般施主、DIY ユーザー
- ランドスケープ設計者、施工会社、営業・提案担当

## 1.2 何ができるか

公開説明から読み取れる主要機能:

- 1枚の庭写真からフォトリアルな外構案を短時間で生成
- 48+ 以上のスタイルプリセット適用
- Smart Fix による自然言語差分修正
- Quick Actions による yard issue 検出と一括改善
- 昼景、夜景、季節違いなどの雰囲気変更
- 4-12枚の写真から aerial map 的な見方を作り、別視点へ転写
- 手描きスケッチや CAD から 3D 風レンダリングを生成
- Garden Autopilot による 22 render の自動生成
- Planting Guide、Blueprint、BOQ の自動出力
- マスキングブラシによる部分編集

特に特徴的なのは、単に画像を作るだけでなく、

- 植栽ガイド
- contractor 向け Blueprint
- bill of quantities

まで一緒に出す「提案パック化」が強い点。

## 1.3 強いポイント

### 1. 外構専用のワークフロー設計

Hadaa は exterior/landscape 専用色が強く、写真アップロード -> 提案案生成 -> 差分修正 -> 図面/植物/数量の補助資料出力、という流れが明確。

### 2. Autopilot と Studio の二層構成

- Garden Autopilot: 少入力で一気に複数案と補助資料を出す
- Pro Studio: 部分編集や細かな制御を行う

この二層構成は、初回提案の速度と、後からの修正性を両立している。

### 3. 気候適合を売りにした植栽ロジック

USDA hardiness zone、降雨、霜日などを前提に植物選定を補助する説明があり、少なくとも「見た目だけで植物を出す」こととの差別化を強く打ち出している。

## 1.4 注意点

- 植栽適合ロジックは米国市場前提の説明が多く、日本向けの植物DBや施工慣習にはそのまま乗らない
- Blueprint や BOQ があっても、施工図・正確な数量・法規適合を確定するものではない
- 出力がリッチな分、AI-exterior-planner にそのまま取り込むと「プログラム側が提案を作る」方向に寄りやすいので、役割分担を守る必要がある

## 1.5 AI-exterior-planner に活かせる点

短期で活かしやすいもの:

- `image-index.json` を使って、現況写真と参考画像を分離した上で画像プロンプトを生成する
- `templates/image-prompt.md` を SLC + 保持条件 + 雰囲気指定付きへ拡張する
- 初回提案時に「複数視点で使えるショット案」を AI に書かせる
- 提案資料の中で `current_photo` を根拠、`reference_image` をテイスト参照として明示する

中期で活かしやすいもの:

- 植栽候補DBを AI の判断材料として提示するが、最終選定は AI に任せる
- 画像プロンプトに「残す要素」「変える要素」「変えてはいけない要素」を必須化する
- 修正指示時に「前回との差分」だけでなく「保持条件の再掲」を自動整形する

ただし、Blueprint や BOQ を真似る場合も、

- 施工用確定図にはしない
- 正確見積にはしない
- 現地確認前提の注意を強く残す

の3点は崩さない方がよい。

## 2. mnml.ai Landscape AI

## 2.1 どういうツールか

mnml.ai は、建築・インテリア・外構向けの AI rendering platform。

Landscape AI はその中の 1 モジュールで、単独の外構業務支援システムというより、

- Exterior AI
- Interior AI
- Sketch to Image
- Masterplan AI
- Style Transfer
- Design Assistant

などと並ぶ「可視化・レンダリング系ツール群」の一部として提供されている。

対象は、建築設計、CG、インテリア、ランドスケープの実務者や学生。

## 2.2 何ができるか

Landscape AI ページから読み取れる主要機能:

- 写真、スケッチ、3D モデルのキャプチャを入力にできる
- 短い自然言語プロンプトで景観案を作れる
- render style を RAW / Photoreal / CGI / CAD / Sketch / Watercolor などから選べる
- geometry を precise / creative で調整できる
- landscape style を modern / tropical / mediterranean / japanese / natural などから選べる
- vegetation の密度を sparse から dense まで指定できる
- water feature、hardscape、furniture、lighting、people を明示制御できる
- time of day、weather、ground 状態を指定できる
- 最大4枚の reference images を使える
- 参照画像と主画像の役割を分けたプロンプトが使える

mnml.ai 全体としては、Landscape AI の周辺に

- 8K upscaler
- style transfer
- concept generator
- video
- masterplan visualization

があるので、外構単体ではなく「建築提案ビジュアル基盤」として見るのが正しい。

## 2.3 強いポイント

### 1. 制御パラメータの明示性

Hadaa よりも「何をどの程度変えるか」の UI パラメータが見えやすい。

特に外構向けには、

- 植栽密度
- 水景
- ハードスケープ量
- ライティング量
- 時間帯
- 天候

を明示的に切り替えられる点が参考になる。

### 2. 参照画像の使い分け

Landscape AI は主画像と参照画像を分けて扱う。

これは AI-exterior-planner の

- 現況写真
- 参考イメージ
- 商品写真

の分離と非常に相性がよい。

### 3. 周辺ツール群の厚さ

外構単体で完結させず、

- masterplan 的な俯瞰表現
- concept text
- style transfer
- video

まで横断できるため、提案資料パックの設計思想として参考になる。

## 2.4 注意点

- 主眼は「設計内容の推論」よりも「ビジュアル化と variation 生成」にある
- 植栽適合や施工妥当性より、表現コントロールの比重が大きい
- 画像として魅力的でも、敷地条件や保持条件が崩れるリスクは残る

## 2.5 AI-exterior-planner に活かせる点

最も活かしやすいのは、Landscape AI の UI に見える制御軸を、AI-exterior-planner では「AIが書く中間成果物の項目」として取り込むこと。

例えば `ai-image-prompts.md` に次を明示できる。

- Subject
- Lighting
- Camera
- Landscape style
- Vegetation density
- Water feature
- Hardscape level
- Outdoor furniture level
- Lighting mood
- Time of day
- Weather

重要なのは、これをプログラムの固定選択で決めるのではなく、AI が案件ごとに埋める構造にすること。

また、mnml.ai の reference image の考え方は、

- `current_photo`: 根拠画像
- `reference_image`: テイスト参照
- `product_photo`: 材料・商品参照

という image-index の使い分け強化に直結する。

## 3. Archivinci AI Landscape

## 3.1 どういうツールか

Archivinci は、architecture visualization を中心に、

- interior
- exterior
- landscape
- masterplan coloring
- video
- selective edit

などを扱う AI platform。

公式の landscape 説明は、「ランドスケープ設計そのものを完全自動化する」というより、

- 入力整理
- 複数案生成
- 表現の一貫性維持
- 競合条件の見落としの表面化
- before / after 可視化
- preliminary quantity takeoff

を早い段階で支援する、というトーンが強い。

## 3.2 何ができるか

公開情報から整理すると、次の用途が中心。

- 写真、スケッチ、3D モデルキャプチャから景観ビジュアルを生成
- 複数デザイン案の生成と比較
- 特定エリアの選択的修正
- style transfer 的な見た目変更
- before / after 比較
- masterplan の着彩・可視化
- 静止画から動画への展開
- 予備的な quantity takeoff や phasing scenario の支援

価格ページの公開情報では、

- monthly / yearly / pass 型
- team plan
- advanced modules 向けの coin

という構成が見える。つまり、「通常レンダリング」と「追加モジュール」が分かれているプラットフォーム型に近い。

## 3.3 強いポイント

### 1. 提案比較と反復修正の流れ

Archivinci は、1枚の完成図を出して終わりではなく、

- 複数案
- 差分編集
- 動画化

までつなぎやすい。

これは AI-exterior-planner の revision workflow と噛み合う。

### 2. 表現の一貫性

公式 landscape 説明では「scale and material logic aligned across views」が強調されている。

外構提案では、

- 正面イメージ
- 玄関側
- 駐車場側
- 夜景

を別々に作ると一貫性が崩れやすいので、この視点は有用。

### 3. Masterplan 系との接続

平面図・俯瞰図・ビジュアルの接続を強める発想は、AI-exterior-planner の SVG ラフ図との相性がよい。

## 3.4 注意点

- 公式 landscape ページは概念説明が中心で、外構専用の詳細 UI や植栽知識の深さは読み取りづらい
- 設計支援より archviz 寄りのサービスとして捉えた方がズレが少ない
- quantity takeoff があっても、正確数量や施工判断を担うものではない

## 3.5 AI-exterior-planner に活かせる点

活かしやすいのは、

- 複数視点の整合
- 差分修正の継続性
- before / after 比較
- ラフ図とビジュアルの往復

の4点。

具体的には、

- `working/revision-diff-vN.md` を画像系にも拡張しやすい
- `ai-layout-plan.json` の要素ごとに「どの視点で見せるか」を AI が付記できる
- proposal 本文の中に「比較軸」を AI に明示させる

などが考えられる。

## 4. AI-exterior-planner への総合分析

## 4.1 活かすべき方向

3サービスを比較すると、AI-exterior-planner で伸ばす価値が高いのは次の方向。

### 1. 提案パックの密度を上げる

現状でも提案資料、SVG、画像プロンプト、工事項目はあるが、商用品は「最初の打ち合わせで話を進めやすいパック」に強い。

AI-exterior-planner でも、AI が書く成果物として次を厚くできる。

- 複数視点用の画像生成プロンプト
- before / after 用の説明文
- 残す要素と変える要素の要約
- 案ごとの見せ場
- 施主説明用の短い narrative

ここで重要なのは、内容自体は AI に作らせ、プログラムはファイル整形と出力だけを担うこと。

### 2. `image-index.json` の役割を強める

3サービスとも、入力画像の役割整理が事実上重要になっている。

AI-exterior-planner では既に `image-index.json` があるため、

- 根拠として使う画像
- テイスト参照として使う画像
- 商品や素材参照として使う画像

を明示し、それを AI の中間成果物に反映させる方がよい。

これは現在の方針と完全に整合する。

### 3. SLC + 保持条件を中核にする

特に Hadaa と mnml.ai から学べるのは、「何を変えるか」だけでなく「何を保持するか」「どの視点・時間帯で見せるか」を明示することの重要性。

AI-exterior-planner では、画像生成関連を次の構造に寄せる価値が高い。

- Subject
- Lighting
- Camera
- Keep
- Change
- Do not change
- Evidence images
- Style references

これはプログラムロジックの追加ではなく、AI 中間成果物の記述構造を整えるだけなので、AI-first 方針を壊さない。

### 4. 修正指示フローを画像側まで一貫化する

Archivinci や Hadaa は差分修正の UX が強い。

AI-exterior-planner でも、既存の `apply_revision.py` と `revision-diff-vN.md` があるため、

- 画像プロンプト改訂
- 視点追加
- 夜景版追加
- 植栽量変更

などを次版 AI 中間成果物へ自然につなげやすい。

## 4.2 活かさない方がよい方向

次は魅力的だが、現時点では寄せすぎない方がよい。

### 1. プログラム側で提案をスコアリングして決めること

商用サービスの UI では、自動 preset や quick action が目立つが、AI-exterior-planner は提案内容を AI に考えさせる方針。

そのため、

- ルールベースで A/B/C 案を固定生成する
- 単純スコアで植栽や工事項目を決定する
- 数量や施工方法をプログラムで確定する

方向には戻さない方がよい。

### 2. CAD/施工図/正確見積の方向へ広げること

Hadaa の Blueprint や Archivinci の takeoff は魅力的だが、AI-exterior-planner の現スコープは初回提案支援。

ここで無理に

- CAD 互換
- 正確数量拾い
- 見積自動化
- 施工可否判定

へ広げると、方針が崩れやすい。

### 3. 海外前提の植栽知識をそのまま流用すること

Hadaa の植物適合ロジックは参考になるが、そのまま日本向け外構提案に使うと危険。

使うなら、

- 日本向け地域区分
- 日照
- 管理負荷
- 成長サイズ
- 落葉/常緑
- 毒性や近隣配慮

などを持つ参考DBとして整え、AI が参照する形が安全。

## 4.3 推奨する反映優先度

### 優先度 高

- `templates/image-prompt.md` を外構版 SLC + 保持条件 + 根拠画像/参照画像明記型へ更新
- `scripts/export_proposal.py` の画像プロンプト整形を上記構造に合わせる
- `image-index.json` の画像種別を proposal / image prompt 側で使い分ける

### 優先度 中

- 複数視点ショット案を AI 中間成果物に追加する
- revision 時に画像差分と保持条件を再出力する
- proposal 内に before / after 用の説明文セクションを持たせる

### 優先度 低

- 植栽候補DBの強化
- preliminary quantity note のような参考数量メモ
- 将来の Web アプリ向けに autopilot / manual の操作モードを設計

## 結論

3サービスの中で、AI-exterior-planner に最も直接効く学びは次の3点。

1. Hadaa の「外構専用の提案パック化」
2. mnml.ai の「制御軸と参照画像の明示」
3. Archivinci の「差分修正と複数視点の整合」

ただし、取り込むべきなのは商用品の UI や自動化の強さそのものではなく、

- AI が考えた内容をどう構造化して残すか
- どう根拠画像と参照画像を分けるか
- どう保持条件を明示するか
- どう revision を継続可能にするか

という設計思想の方。

AI-exterior-planner は引き続き、

- 提案内容は生成AI主導
- プログラムは保存、検証、整形、描画、出力、履歴管理

の役割分担を守ったまま、画像プロンプト構造、画像台帳活用、差分修正フローを強化していくのがよい。

## 参考URL

- Hadaa
  - https://hadaa.app/
  - https://hadaa.app/blog/best-ai-landscape-design-software-professionals-2026
- mnml.ai
  - https://mnml.ai/
  - https://mnml.ai/app/landscape-ai
  - https://mnml.ai/pricing
- Archivinci
  - https://www.archivinci.com/
  - https://www.archivinci.com/architecture-ai-tools/ai-landscape-design
  - https://www.archivinci.com/pricing
