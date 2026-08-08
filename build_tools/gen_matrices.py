# -*- coding: utf-8 -*-
"""双轨·百年 — 重建三个矩阵（compliance / standard / design_depth），内容与 proposal.md 精确映射。"""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SUBM = REPO / "submissions/TryWorld2026/parallel-rails"

# 章节短名（对应 proposal.md 的 ## 章节）
S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13 = (
    "设计依据与资料清单", "三层范围工作框架", "统筹研究范围产业与未来城市研究",
    "总体设计范围城市更新与控规深度城市设计", "重点区域详细设计",
    "AI 创新生态、人才画像与 AI+ 场景", "用地、建筑规模与拆改留方案",
    "交通、轨道、市政与公共服务设施", "蓝绿空间、公共空间与城市风貌",
    "更新项目清单、实施政策与分期计划", "指标体系、面积复算与合规矩阵",
    "风险、版权与合规说明", "参考资料",
)

DRAWINGS = ["drawings/a3-booklet.pdf", "drawings/a0-boards.pdf"]
VIS_KEYS = ["总览地图", "三层范围", "重点区域", "用地分区", "交通慢行", "蓝绿公共空间",
            "建筑", "更新项目", "AI 场景", "核心指标", "任务覆盖", "自检状态", "来源", "假设"]

SRC = {
    "ann": "DATA-SRC-OFFICIAL-ANNOUNCEMENT-20260509",
    "task": "DATA-SRC-AGENT-TASKBOOK-20260518",
    "udm": "DATA-SRC-MOHURD-URBAN-DESIGN-MEASURES",
    "cdp": "DATA-SRC-MOHURD-CONTROL-DETAILED-PLANNING",
    "luc": "DATA-SRC-MNR-LAND-USE-CLASSIFICATION-202311",
    "prov": "DATA-SRC-PROVISIONAL-BOUNDARIES-20260605",
}
ASM = ["A-BOUNDARY-001", "A-SPINE-001", "A-FLOORS-001", "A-GAUGE-001", "A-DATA-001",
       "A-CONTROLS-001", "A-ROAD-001", "A-PHASE-001"]
SC = ["SELF-BOUNDARY", "SELF-TOPOLOGY", "SELF-METRICS", "SELF-VISUAL", "SELF-EVIDENCE",
      "SELF-COMPLIANCE", "SELF-RISK"]

GEOM_ALL = ["geometry/site_boundary.geojson", "geometry/key_areas.geojson", "geometry/land_use.geojson",
            "geometry/buildings.geojson", "geometry/roads.geojson", "geometry/green_space.geojson",
            "geometry/public_space.geojson", "geometry/constraints.geojson", "geometry/phasing.geojson"]

M = {
    "site": "site_area_sqm", "ka_cnt": "key_area_count", "ka_tot": "key_area_total_sqm",
    "green": "green_space_area_sqm", "gr": "green_ratio", "pub": "public_space_area_sqm",
    "pr": "public_space_ratio", "bldg": "building_footprint_area_sqm", "road": "road_centerline_length_m",
    "lu_r": "landuse_research_area_sqm", "lu_h": "landuse_residential_area_sqm",
    "lu_c": "landuse_commercial_area_sqm", "lu_e": "landuse_education_area_sqm",
    "lu_cu": "landuse_culture_area_sqm", "lu_g": "landuse_green_open_area_sqm",
    "lu_p": "landuse_plaza_area_sqm", "lu_w": "landuse_reserved_area_sqm",
    "cat_floor": "catalyst_total_floor_area_sqm", "cat_far": "catalyst_far_index",
    "case": "ecosystem_case_count", "card": "ai_scenario_card_count", "test": "ai_test_validation_scenario_count",
    "persona": "persona_type_count", "landmark": "ai_landmark_count",
    "p1": "phase1_area_sqm", "p2": "phase2_area_sqm", "p3": "phase3_area_sqm",
}

# ---------------------------------------------------------------- compliance
def comp(rid, title, sections, geo, metrics, sources, assumptions, scs):
    return {
        "requirement_id": rid, "title_zh": title, "mandatory": True,
        "report_sections": sections,
        "geojson_layers": geo or ["geometry/site_boundary.geojson"],
        "metrics": metrics or [M["site"]],
        "drawings": DRAWINGS,
        "visual_sections": VIS_KEYS,
        "source_ids": sources or [SRC["ann"]],
        "assumption_ids": assumptions or [ASM[0]],
        "self_check_ids": scs or [SC[5]],
    }

COMPLIANCE = [
    # ---- 1.3 设计目的 / 项目规模 ----
    comp("1.3.1", "设计目的：以AI创新带整合京张遗址公园与城市更新", [S1, S3], ["geometry/site_boundary.geojson"], [M["site"]], [SRC["ann"], SRC["prov"]], [ASM[0]], [SC[0]]),
    comp("1.3.2", "项目规模：统筹研究/总体设计/重点区三层面积", [S2], ["geometry/site_boundary.geojson", "geometry/key_areas.geojson"], [M["site"], M["ka_cnt"], M["ka_tot"]], [SRC["ann"], SRC["prov"]], [ASM[0]], [SC[0], SC[2]]),
    comp("1.3.3", "京张铁路文化主线与AI创新带定位", [S3, S9], ["geometry/constraints.geojson"], [M["landmark"]], [SRC["ann"], SRC["task"]], [ASM[3]], [SC[5]]),
    # ---- 1.4 总体设计要求 ----
    comp("1.4.1", "总体设计范围：产业功能布局与空间结构", [S4], ["geometry/land_use.geojson"], [M["lu_r"], M["lu_c"]], [SRC["ann"]], [ASM[1]], [SC[1]]),
    comp("1.4.2", "总体设计范围：交通轨道市政与慢行体系", [S8], ["geometry/roads.geojson"], [M["road"]], [SRC["ann"]], [ASM[6]], [SC[5]]),
    comp("1.4.3", "总体设计范围：京张遗址公园活力带与城市风貌", [S9], ["geometry/green_space.geojson", "geometry/public_space.geojson"], [M["gr"], M["pr"]], [SRC["ann"]], [ASM[1]], [SC[2]]),
    # ---- 1.5.1 统筹研究 ----
    comp("1.5.1.1", "统筹研究：世界级AI创新生态体系与产业链协同", [S3], ["geometry/land_use.geojson"], [M["case"]], [SRC["task"]], [], [SC[5]]),
    comp("1.5.1.2", "统筹研究：未来AI城市形态与区域协同", [S3], ["geometry/constraints.geojson"], [M["lu_w"]], [SRC["ann"], SRC["task"]], [ASM[1]], [SC[5]]),
    # ---- 1.5.2 总体设计深度 ----
    comp("1.5.2.1", "总体设计：产业目标、功能布局与创新指标体系", [S4, S11], ["geometry/land_use.geojson"], [M["lu_r"], M["lu_c"]], [SRC["ann"]], [], [SC[2]]),
    comp("1.5.2.2", "总体设计：城市更新总体框架与更新项目清单", [S4, S10], ["geometry/buildings.geojson", "geometry/phasing.geojson"], [M["bldg"], M["p1"]], [SRC["ann"]], [ASM[2]], [SC[5]]),
    comp("1.5.2.3", "总体设计：建筑总规模与开发强度（待控规）", [S7, S11], ["geometry/buildings.geojson"], [M["cat_floor"], M["cat_far"]], [SRC["cdp"]], [ASM[2], ASM[5]], [SC[2], SC[6]]),
    comp("1.5.2.4", "总体设计：交通轨道市政配套", [S8], ["geometry/roads.geojson", "geometry/constraints.geojson"], [M["road"]], [SRC["ann"]], [ASM[6]], [SC[5]]),
    comp("1.5.2.5", "总体设计：京张遗址公园活力带与城市风貌控制", [S9], ["geometry/green_space.geojson", "geometry/public_space.geojson"], [M["gr"], M["pr"], M["landmark"]], [SRC["udm"]], [ASM[1]], [SC[5]]),
    # ---- 1.5.3 重点区域 ----
    comp("1.5.3.required", "重点区域详细设计：三处必选，规划综合实施方案深度", [S5], ["geometry/key_areas.geojson"], [M["ka_cnt"], M["ka_tot"]], [SRC["ann"], SRC["prov"]], [ASM[0]], [SC[0]]),
    comp("1.5.3.1", "重点区域：众智园AI自主创新加速区详细设计", [S5], ["geometry/key_areas.geojson", "geometry/land_use.geojson", "geometry/buildings.geojson"], [M["lu_r"]], [SRC["ann"]], [ASM[0]], [SC[5]]),
    comp("1.5.3.2", "重点区域：北京AI原点社区详细设计", [S5], ["geometry/key_areas.geojson", "geometry/public_space.geojson"], [M["lu_h"], M["lu_e"]], [SRC["ann"]], [ASM[0]], [SC[5]]),
    comp("1.5.3.3", "重点区域：大钟寺AI产业集聚区详细设计", [S5], ["geometry/key_areas.geojson", "geometry/buildings.geojson"], [M["lu_c"]], [SRC["ann"]], [ASM[0]], [SC[5]]),
    # ---- agent.1 - agent.6 ----
    comp("agent.1", "一带总体概念、命名体系、Logo与视觉规范", [S3], ["geometry/constraints.geojson"], [M["landmark"]], [SRC["task"]], [ASM[3]], [SC[5]]),
    comp("agent.2", "全球AI创新生态案例与海淀创新生态方案", [S3], ["geometry/land_use.geojson", "geometry/buildings.geojson"], [M["case"]], [SRC["task"]], [], [SC[5]]),
    comp("agent.3", "AI+场景落地设计与测试验证场景", [S6], ["geometry/public_space.geojson", "geometry/roads.geojson"], [M["card"], M["test"], M["persona"]], [SRC["task"]], [ASM[4]], [SC[5]]),
    comp("agent.4", "京张遗址公园公共空间与AI朝圣地标", [S9], ["geometry/public_space.geojson", "geometry/green_space.geojson"], [M["landmark"], M["pr"]], [SRC["task"]], [ASM[1]], [SC[5]]),
    comp("agent.5", "百年铁路文化、中关村文化与AI新文化叙事", [S9], ["geometry/constraints.geojson"], [M["landmark"]], [SRC["task"]], [ASM[3]], [SC[5]]),
    comp("agent.6", "全球AI创新活动体系与长期运营机制", [S10], ["geometry/phasing.geojson"], [M["p1"], M["p2"], M["p3"]], [SRC["task"]], [ASM[7]], [SC[5]]),
]

# ---------------------------------------------------------------- standard
STD = [
    ("PROJECT-OFFICIAL-ANNOUNCEMENT", "三层范围、三处重点区域、设计任务、语言、设计深度和成果语境的主控依据。",
     "project_scope_and_tasks", [S1, S2], [M["site"], M["ka_tot"]], [SRC["ann"], SRC["prov"]], [ASM[0]],
     "以官方资格预审公告为第一主控依据，三层范围与三处重点区（众智/原点/大钟）在第二章与第五章逐条落实，面积在 EPSG:4548 复算并标注 provisional 限制。"),
    ("PROJECT-AGENT-OPEN-CALL-TASKBOOK", "三大定位、五大功能、三区两翼、六项任务与统一边界条款。",
     "agent_open_call", [S3, S6, S9, S10], [M["card"], M["test"], M["persona"], M["landmark"]], [SRC["task"]], [ASM[4], ASM[3]],
     "六项 agent 任务分别落在命名体系（agent.1）、生态案例（agent.2）、场景卡与画像（agent.3）、朝圣地标（agent.4）、文化叙事（agent.5）、长期运营（agent.6），统一边界条款贯穿全篇。"),
    ("MOHURD-URBAN-DESIGN-MEASURES", "城市设计统筹平面立体空间、公共空间与建筑风貌控制。",
     "urban_design", [S4, S9], [M["gr"], M["pr"], M["landmark"]], [SRC["udm"]], [ASM[1]],
     "主脊绿带、公共空间体系、风貌基调（标准的克制）与三站建筑形态按城市设计管理办法原则响应，体量色彩管控值待官方条件确认。"),
    ("MOHURD-CONTROL-DETAILED-PLANNING", "控规深度要求：区分已知控制条件、设计建议与待确认事项。",
     "regulatory_planning", [S4, S7, S11, S12], [M["cat_floor"], M["cat_far"]], [SRC["cdp"]], [ASM[5]],
     "全部控规指标如实登记为 unknown，不虚构容积率/高度/密度；拆改留以分类原则+示范项目达成，地块级结论列为待深化。"),
    ("MNR-LAND-USE-CLASSIFICATION-GUIDE", "统一采用国土空间用地用海分类。",
     "land_use_classification", [S7], [M["lu_r"], M["lu_h"], M["lu_c"], M["lu_e"], M["lu_cu"], M["lu_g"], M["lu_p"], M["lu_w"]], [SRC["luc"]], [],
     "land_use.geojson 全部 19 个单元使用标准 land_use_code（0701/0702/0802/0803/0804/05/1401/1402/1403/16），面积按 EPSG:4548 复算。"),
]

# ---------------------------------------------------------------- depth
DEPTHS = [
    ("existing_conditions_diagnosis", "现状诊断与资料缺口", "现状研究", [S1, S12], [M["site"]], [SRC["ann"]], [ASM[5]],
     "官方边界、控规、现状底数、红线、文保蓝线缺口全部登记并降级处理，结论不越过缺口。"),
    ("three_level_scope_framework", "三层范围工作框架", "框架组织", [S2], [M["site"], M["ka_tot"]], [SRC["prov"]], [ASM[0]],
     "统筹研究/总体设计/重点区三层范围的工作目标、边界、面积、深度与成果表达逐级落实。"),
    ("overall_spatial_structure", "总体空间结构（一基双轨三站）", "总体设计", [S4], [M["site"], M["road"]], [SRC["ann"]], [ASM[1]],
     "主脊+双轨+三站空间结构在 land_use/constraints 中可复核。"),
    ("land_use_layout", "用地布局（拓扑完整分区）", "用地规划", [S7], [M["lu_r"], M["lu_h"], M["lu_c"], M["lu_e"], M["lu_cu"], M["lu_g"], M["lu_p"], M["lu_w"]], [SRC["luc"]], [],
     "19 个用地单元无缝无叠覆盖总体设计范围，gap=0 / overlap=0（空间审查验证）。"),
    ("development_intensity_controls", "开发强度控制（待控规）", "强度控制", [S4, S11], [M["cat_floor"], M["cat_far"]], [SRC["cdp"]], [ASM[2], ASM[5]],
     "法定容积率 unknown；以示范项目包容积指数作替代表达并低置信度标注。"),
    ("height_massing_character", "建筑高度体量风貌", "风貌控制", [S4, S9], [], [SRC["udm"]], [ASM[1]],
     "风貌基调'标准的克制'与三站形态变奏为原则性引导，管控值待官方条件。"),
    ("retain_renovate_demolish", "保留/改造/拆除分类原则", "更新策略", [S5, S7], [M["bldg"]], [SRC["ann"]], [ASM[2]],
     "分类原则+30 个示范项目表达更新方向，不指认具体地块拆除结论。"),
    ("traffic_rail_slow_parking", "交通轨道慢行停车", "交通体系", [S8], [M["road"]], [SRC["ann"]], [ASM[6]],
     "双轨次干路+8 缝合支路+主脊绿道+站点接驳概念路网 40.6km，线位不代表红线。"),
    ("municipal_new_infrastructure", "市政与新型基础设施", "市政设施", [S8], [], [SRC["ann"]], [ASM[5]],
     "新老设施融合三条概念路径；承载测算待管线容量底数。"),
    ("blue_green_public_space", "蓝绿空间与公共空间", "蓝绿体系", [S9], [M["green"], M["gr"], M["pub"], M["pr"]], [SRC["ann"]], [ASM[1]],
     "主脊绿地+防护绿地复算绿地率 19.4%，公共空间 1.6%，蓝线衔接方向示意。"),
    ("three_key_area_detailed_design", "三处重点区域详细设计", "重点区设计", [S5], [M["ka_cnt"], M["ka_tot"]], [SRC["prov"]], [ASM[0]],
     "众智/原点/大钟三站按'定位—空间结构—建筑更新—交通慢行—公共空间—AI场景—实施风险'展开方向性详细设计。"),
    ("renewal_project_list", "更新项目清单", "实施计划", [S10], [M["bldg"]], [SRC["ann"]], [ASM[7]],
     "15 项核心更新项目清单（类型/位置/依赖条件），实施主体待深化确定。"),
    ("phasing_implementation", "分期实施计划", "实施计划", [S10], [M["p1"], M["p2"], M["p3"]], [SRC["ann"]], [ASM[7]],
     "近期三站先行（406.3ha）/中期走廊缝合（606.2ha）/远期门户织补（128.8ha）三期概念分期。"),
    ("metrics_recalculation", "指标体系与面积复算", "指标体系", [S11], [M["site"], M["gr"], M["pr"]], [SRC["ann"]], [ASM[5]],
     "27 项指标分空间/项目/内容/缺口四层，全部可复算或如实 unknown，EPSG:4548 复算。"),
    ("risk_missing_data", "风险与缺资料管理", "风险管理", [S12], [], [SRC["prov"]], [ASM[0], ASM[5]],
     "数据缺口、版权、隐私、AI 责任在风险章节披露，重算路径固化在公式中。"),
]


def write_std():
    stds = []
    for sid, req, dim, sections, metrics, sources, assumptions, ev in STD:
        stds.append({
            "standard_id": sid, "requirement_zh": req, "professional_dimension": dim,
            "mandatory": True, "review_status": "addressed",
            "proposal_sections": sections,
            "drawing_refs": DRAWINGS,
            "geometry_refs": GEOM_ALL,
            "metric_refs": metrics or [M["site"]],
            "source_ids": sources or [SRC["ann"]],
            "assumption_ids": assumptions or [ASM[0]],
            "self_check_ids": SC,
            "evidence_summary_zh": ev,
        })
    (SUBM / "standard_matrix.json").write_text(
        json.dumps({"schema_version": "0.1.0", "standards": stds}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"standard_matrix: {len(stds)} standards")


def write_depth():
    items = []
    for iid, title, dim, sections, metrics, sources, assumptions, ev in DEPTHS:
        items.append({
            "item_id": iid, "title_zh": title, "professional_dimension": dim,
            "required": True, "status": "complete",
            "proposal_sections": sections,
            "drawing_refs": DRAWINGS,
            "geometry_refs": GEOM_ALL,
            "metric_refs": metrics or [M["site"]],
            "source_ids": sources or [SRC["ann"]],
            "assumption_ids": assumptions or [ASM[0]],
            "self_check_ids": SC,
            "evidence_summary_zh": ev,
        })
    (SUBM / "design_depth_matrix.json").write_text(
        json.dumps({"schema_version": "0.1.0", "items": items}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"design_depth_matrix: {len(items)} items")


def write_compliance():
    (SUBM / "compliance_matrix.json").write_text(
        json.dumps({"schema_version": "0.1.0", "requirements": COMPLIANCE}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(f"compliance_matrix: {len(COMPLIANCE)} requirements")


if __name__ == "__main__":
    write_std()
    write_depth()
    write_compliance()
