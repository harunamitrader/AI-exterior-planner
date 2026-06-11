# 参考資料・参考OSS

AI-exterior-planner は、既存の庭・植栽・AI設計支援系OSSやskill構成を参考にしつつ、日本の外構工事・造園工事向けに独自仕様として整理している。

## 参考OSS

### fancy-yard-landscaper

- URL: https://github.com/curiositech/some_claude_skills
- 形式: Claude skill
- ライセンス: MIT

参考にする点:

- 庭写真をもとにした現況理解
- 植栽、目隠し、段階施工、メンテナンスの考え方
- AIレンダリング用プロンプト生成
- skillとして専門領域の判断手順をまとめる構成

そのまま使わない点:

- 米国住宅・米国植栽前提
- 日本の外構実務で重要な土間コンクリート、カーポート、門柱、フェンス、境界、排水などは弱い

### plant-database MCP

- URL: https://github.com/curiositech/some_claude_skills/tree/main/mcp-servers/plant-database
- 形式: MCP
- ライセンス: MIT

参考にする点:

- AI本体と植物DBを分離する構成
- 条件から植物候補を検索する考え方
- 将来的な日本向けPlant DB MCPの参考

### Garden Layout Planner

- URL: https://clawhub.ai/johstracke/garden-layout-planner
- 形式: AI skill + Python CLI
- ライセンス: MIT-0

参考にする点:

- skillとCLIを組み合わせた小さな構成
- ローカルデータを使った計画支援
- Markdown出力

### ai_home_renovation_agent

- URL: https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent
- 形式: Google ADK multi-agent app
- ライセンス: Apache-2.0
- 調査メモ: `docs/REFERENCE_HOME_RENOVATION_AGENT.md`

参考にする点:

- Coordinator / Dispatcher と Sequential Pipeline を組み合わせる構成
- 現況写真と参考画像を分けて扱う画像判定フロー
- 画像生成時に既存レイアウトを保持する指示
- 生成物のバージョン管理と反復修正フロー
- SLC Formula による画像生成プロンプト整理

そのまま使わない点:

- 室内リノベーション向けで、日本の外構工事に必要な境界、高低差、排水、法規、近隣配慮には未対応
- Google ADK / Gemini 前提のため、初期の Codex skill / ローカルCLI構成には重い

### ComfyUI

- URL: https://github.com/comfyanonymous/ComfyUI

参考にする点:

- 現況写真をもとにしたイメージ生成ワークフロー
- img2img / inpainting / ControlNet的な構成

注意:

- 本プロジェクトでは、画像生成結果を寸法や施工可否の根拠として扱わない。

### SmartHopper

- URL: https://github.com/architects-toolkit/SmartHopper
- 形式: Rhino/Grasshopper向けAI支援ツール
- ライセンス: LGPL-3.0

参考にする点:

- プロ向け設計環境とAIを接続する考え方
- 将来的なCAD/パラメトリック設計連携の参考

## ライセンス方針

参考OSSのアイデアや構成は参照するが、コードを直接コピーする場合は個別にライセンスを確認する。

現時点のAI-exterior-planner本体はMIT Licenseで公開する。
