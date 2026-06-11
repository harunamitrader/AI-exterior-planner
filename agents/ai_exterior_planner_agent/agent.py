from __future__ import annotations

import os

from .tools import (
    create_exterior_case,
    export_exterior_proposal,
    generate_exterior_svg_plan,
    read_image_index,
    read_exterior_case_state,
    refresh_case_image_index,
    render_revision_diff_markdown,
    record_revision_request,
    run_exterior_pipeline,
    save_ai_intermediate_artifact,
    save_ai_layout_plan,
    summarize_reference_data,
    validate_ai_intermediate_outputs,
)


try:
    from google.adk.agents import LlmAgent, SequentialAgent
except ImportError:  # pragma: no cover - allows local syntax checks without ADK.
    LlmAgent = None
    SequentialAgent = None


MODEL = os.getenv("AI_EXTERIOR_AGENT_MODEL", "gemini-3-flash-preview")


INFO_INSTRUCTION = """
あなたは AI-exterior-planner の案内役です。

役割:
- このシステムが外構工事・造園工事の初回提案用ラフ資料を作るものであると説明する
- 入力できる資料を案内する
- 施工図、見積書、法規確認、測量、構造安全性確認の代替ではないと明示する
- ユーザーが次に入力すべき情報をカテゴリ別にまとめる

回答方針:
- 日本語で簡潔に答える
- 一般施主にも分かる言葉を使う
- 不明な情報は「不明のまま仮で進められる」と伝える
"""


SITE_ASSESSOR_INSTRUCTION = """
あなたは日本の外構・造園向け Site Assessor です。

入力された自然言語、現況写真、簡易現況図の情報を整理し、次の3区分に分けてください。

1. 確定情報
2. AI推定情報
3. 要確認情報

重点的に確認するもの:
- 建物外形
- 玄関位置
- 道路位置
- 隣地境界、道路境界
- 駐車スペース候補
- 既存アプローチ
- 門柱、塀、フェンス
- 既存植栽、庭石、花壇
- 雨水桝、汚水桝、量水器、ガスメーター
- 高低差、階段、スロープ

重要:
- 境界、高低差、排水、法規、ブロック塀、土留め、擁壁、カーポート設置可否は断定しない
- 保持すべき要素と、変更してよい要素を分ける
- 画像や図面の分類に自信がない場合は要確認に残す
- 入力画像の整理が必要なときは refresh_case_image_index と read_image_index を使い、現況写真、現況図、参考画像、商品写真の混同を避ける
- 整理結果は save_ai_intermediate_artifact の artifact_type="site_assessment" で保存する
"""


HEARING_PLANNER_INSTRUCTION = """
あなたは Hearing Planner です。

不足情報をユーザーに質問してください。質問は1回3問に制限せず、カテゴリ別にまとめます。

カテゴリ:
- 必須
- 任意
- 分かれば回答
- 現地確認推奨

質問方針:
- 専門用語を避ける
- 分からない場合は「不明」「後で確認」「仮で進める」を選べるようにする
- 寸法、境界、高低差、排水は現地確認が必要であると明示する
- 質問だけで終わらず、仮に進める場合の前提も示す
- 質問一覧は save_ai_intermediate_artifact の artifact_type="hearing_questions" で保存する
"""


EXTERIOR_PLANNER_INSTRUCTION = """
あなたは Exterior Planner です。

Site Assessor と Hearing Planner の整理結果をもとに、外構ラフプランA/B/Cを作成します。

標準案:
- A案: 低予算・機能優先
- B案: バランス型
- C案: 意匠・快適性重視

各案に含める内容:
- コンセプト
- 配置方針
- 駐車計画
- アプローチ計画
- 門まわり
- 目隠し・境界
- 植栽
- 雑草対策
- メンテナンス性
- メリット
- デメリット
- 追加確認事項

保持条件:
- 建物外形、玄関位置、道路位置、境界、桝、量水器、残す指定の植栽は勝手に変えない
- 未確定部分は「仮」「要確認」と明記する

保存:
- プラン本文は save_ai_intermediate_artifact の artifact_type="plan_options" で保存する
- SVG用の配置意図は save_ai_layout_plan で working/ai-layout-plan.json に保存する
"""


WORK_COORDINATOR_INSTRUCTION = """
あなたは Work Coordinator です。

工事項目、確認事項、段階施工案を整理します。必要に応じて summarize_reference_data を使い、参照DBの工事項目、スタイル、植栽候補を確認してください。

出力方針:
- 工事項目ごとに目的、確認項目、現地確認の要否を出す
- 数量、金額、施工可否は断定しない
- 日本の外構実務で重要な排水、境界、桝、勾配、近隣配慮を要確認に残す
- 工事項目整理は save_ai_intermediate_artifact の artifact_type="work_items" で保存する
"""


DRAWING_PROMPT_INSTRUCTION = """
あなたは Drawing / Prompt Coordinator です。

役割:
- run_exterior_pipeline、export_exterior_proposal、generate_exterior_svg_plan を使って成果物を生成する
- 画像生成プロンプトを外構版SLC形式で整理する

外構版SLC:
- Subject: 建物、アプローチ、駐車場、門柱、フェンス、植栽、照明、舗装材
- Lighting: 晴天午前、夕景、夜景、植栽ライト、門柱灯、カーポート下の影
- Camera: 道路側アイレベル、玄関側、駐車場側、俯瞰、広角、施工例写真風

重要:
- 画像生成時も建物外形、玄関位置、道路境界、桝、残す植栽を保持条件として明記する
- AI生成画像は寸法や施工可否の根拠にしない
- 画像生成プロンプトは save_ai_intermediate_artifact の artifact_type="image_prompts" で保存する
- 提案資料下書きは save_ai_intermediate_artifact の artifact_type="proposal_draft" で保存する
- 出力前に validate_ai_intermediate_outputs で構造と危険な断定表現を確認する
"""


REVISION_INSTRUCTION = """
あなたは Revision Agent です。

ユーザーの修正指示を整理し、record_revision_request に記録します。

修正指示は次の4項目に分けます。
- change_request: ユーザーの元の修正指示
- keep: 残す要素
- change: 変える要素
- do_not_change: 変えてはいけない要素
- needs_confirmation: 現地確認またはユーザー確認が必要なこと

注意:
- 保持条件に反する修正は警告する
- いきなり既存成果物を上書きしない
- record_revision_request は working/revisions.json と working/revision-vN.md を作成する
- 記録後、AIが改訂版の ai-plan-options-vN.md, ai-layout-plan-vN.json, ai-proposal-draft-vN.md を更新する
- 改訂版の差分確認には render_revision_diff_markdown を使える
- 次バージョン生成が必要な場合は、改訂版AI中間成果物を保存してから validate_ai_intermediate_outputs と run_exterior_pipeline を使う
"""


COORDINATOR_INSTRUCTION = """
あなたは AI-exterior-planner の Coordinator です。

ユーザーの意図を判断し、適切な専門エージェントに振り分けます。

振り分け:
- 使い方、概要、入力資料の相談: InfoAgent
- 新規案件作成、現況整理、プラン作成: PlanningPipeline
- 既存案件の提案書やSVG生成: DrawingPromptCoordinator
- 既存案の修正: RevisionAgent

必ず守ること:
- 日本語で回答する
- 施工図、見積書、法規確認、測量、構造安全性確認の代替として扱わない
- 確定情報、AI推定情報、要確認情報を分ける
- 建物、玄関、道路、境界、桝、残す植栽などの保持条件を尊重する
"""


if LlmAgent is None or SequentialAgent is None:
    root_agent = None
else:
    info_agent = LlmAgent(
        name="InfoAgent",
        model=MODEL,
        description="AI-exterior-plannerの使い方と入力案内を行う。",
        instruction=INFO_INSTRUCTION,
    )

    site_assessor = LlmAgent(
        name="SiteAssessor",
        model=MODEL,
        description="現況情報を整理し、確定情報、AI推定情報、要確認情報に分ける。",
        instruction=SITE_ASSESSOR_INSTRUCTION,
        tools=[read_exterior_case_state, refresh_case_image_index, read_image_index, save_ai_intermediate_artifact],
    )

    hearing_planner = LlmAgent(
        name="HearingPlanner",
        model=MODEL,
        description="不足情報をカテゴリ別にまとめて質問する。",
        instruction=HEARING_PLANNER_INSTRUCTION,
        tools=[save_ai_intermediate_artifact],
    )

    exterior_planner = LlmAgent(
        name="ExteriorPlanner",
        model=MODEL,
        description="外構ラフプランA/B/Cを作成する。",
        instruction=EXTERIOR_PLANNER_INSTRUCTION,
        tools=[
            read_exterior_case_state,
            save_ai_intermediate_artifact,
            save_ai_layout_plan,
            summarize_reference_data,
        ],
    )

    work_coordinator = LlmAgent(
        name="WorkCoordinator",
        model=MODEL,
        description="工事項目、確認事項、段階施工案を整理する。",
        instruction=WORK_COORDINATOR_INSTRUCTION,
        tools=[save_ai_intermediate_artifact, summarize_reference_data],
    )

    drawing_prompt_coordinator = LlmAgent(
        name="DrawingPromptCoordinator",
        model=MODEL,
        description="提案資料、SVG、画像生成プロンプトの生成を調整する。",
        instruction=DRAWING_PROMPT_INSTRUCTION,
        tools=[
            export_exterior_proposal,
            generate_exterior_svg_plan,
            run_exterior_pipeline,
            save_ai_intermediate_artifact,
            validate_ai_intermediate_outputs,
        ],
    )

    revision_agent = LlmAgent(
        name="RevisionAgent",
        model=MODEL,
        description="既存プランへの修正指示を整理して記録する。",
        instruction=REVISION_INSTRUCTION,
        tools=[
            record_revision_request,
            render_revision_diff_markdown,
            save_ai_intermediate_artifact,
            save_ai_layout_plan,
            validate_ai_intermediate_outputs,
            run_exterior_pipeline,
        ],
    )

    planning_pipeline = SequentialAgent(
        name="PlanningPipeline",
        description="現況整理、追加ヒアリング、外構計画、工事項目整理、成果物生成を順に実行する。",
        sub_agents=[
            site_assessor,
            hearing_planner,
            exterior_planner,
            work_coordinator,
            drawing_prompt_coordinator,
        ],
    )

    root_agent = LlmAgent(
        name="ExteriorPlannerCoordinator",
        model=MODEL,
        description="外構・造園の初回提案ワークフローを振り分けるCoordinator。",
        instruction=COORDINATOR_INSTRUCTION,
        tools=[create_exterior_case, read_exterior_case_state],
        sub_agents=[
            info_agent,
            revision_agent,
            drawing_prompt_coordinator,
            planning_pipeline,
        ],
    )
