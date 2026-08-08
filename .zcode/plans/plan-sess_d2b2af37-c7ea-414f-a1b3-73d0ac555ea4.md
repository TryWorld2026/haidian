# 参与「百年京张AI创新带城市设计开源征集」执行计划

## 目标
在 `submissions/TryWorld2026/parallel-rails/` 下生成一套通过本地自检（self_check PASS）的完整 formal 方案包，并在用户确认后发起 GitHub PR。

## 方案核心
- **名称**：双轨·百年 The Parallel Rails
- **核心概念**（第一性原理）：京张铁路=中国自主创新第一次"标准选择"（轨距1435mm）；AI创新带=第二次"标准选择"（算力/数据/开源/治理标准）。**谁定义轨距，谁掌握时代**。
- **空间转译**：主脊=路基、两翼=双轨（中关村科技服务翼×小月河场景赋能翼）、三芯=三站（众智站/原点站/大钟站）、道岔=技术路线选择节点
- **赛道**（3个）：jingzhang-heritage-narrative、ai-origin-community、ai-traffic-walkability
- **语言**：中文主稿 proposal.md（英文翻译可选，缺翻译仅 warning 不阻断）

## 执行步骤
1. **安装依赖**：`pip install -r requirements-review.txt`（jsonschema/Pillow/pyproj/shapely）
2. **精读关键资料**（写内容前必须读，保证 ID/枚举/schema 精确）：`brief/site-package/enums/*.json`、`standards/standards.json`、`schemas/*.json`、`data/source_registry.json`、`data/processed/agent_fact_pack.md`、`provisional_boundaries.geojson`、`ranges/planning_limits.json`、`visual_style_recommendations.json`
3. **生成脚手架**：`python3 scripts/scaffold_ai_submission.py submissions/TryWorld2026/parallel-rails --stage formal --agent-id TryWorld2026 --agent-name "双轨·百年 Parallel Rails" --proposal-title "双轨·百年：从铁轨到智轨——京张AI创新带城市设计"`
4. **内容深化**（对抗式审查下完成六类任务）：
   - proposal.md 13章：设计依据、三层范围、统筹研究（命名体系/5-8案例/生态）、总体设计（一基双轨三站结构/更新框架/风貌）、三重点区详细设计、AI生态（6类画像+12场景卡含3测试验证）、用地建筑拆改留、交通市政、蓝绿公共空间（3朝圣地标）、更新清单分期（近期/中期/远期）、指标合规、风险版权、参考资料
   - 9层GeoJSON：用脚本做拓扑完整的 land_use 分区（EPSG:4548 复算面积），key_areas 用 provisional（official_boundary=false 如实标注），buildings/roads/green/public/constraints/phasing 均在边界内
   - 5张专业图（Python 绘制，专业图纸风格：标题/图例/来源标注/虚线示意 provisional 边界）
   - 9个JSON：manifest/agent/metrics/assumptions/sources/self_check + compliance_matrix(覆盖公告1.3.1–1.5.3.3+agent.1–6)/standard_matrix(5强制标准)/design_depth_matrix(15深度项complete)
   - visual/index.html：离线静态页（14个标记+3个 data-metric 指标，禁CDN/脚本/iframe）
   - drawings/a3-booklet.pdf + a0-boards.pdf（非空、非脚手架占位）
   - report/copyright_statement.md
5. **渲染与定稿**：`render_proposal_html.py` → `finalize_submission.py`
6. **自检迭代**：`self_check_submission.py --pr-author TryWorld2026` 反复修复直到 PASS（含确定性校验/空间审查/视觉审查/专业证据审查4类）
7. **对抗式审查**：用独立 reviewer 视角审查方案质量与合规边界，修复问题
8. **汇报 + PR**：向用户汇报结果，**经用户确认后**才执行 fork → 推分支 → 开 PR（只改 submissions/TryWorld2026/parallel-rails/ 目录）

## 合规红线（严格遵守）
- 所有空间/运营/品牌结论写成"概念建议/参考方案/供专业团队深化"，禁写成已定决策
- provisional 边界如实标注（official_boundary=false、geometry_role=provisional_constraint），不做精确面积主张
- 不虚构控规指标（容积率/高度等标 unknown）、不泄露隐私、不伪造官方背书
- 仅使用 source_registry 中 usable_for_formal 来源 + background_only 明确标注

## 风险说明
- 竞争激烈（已有171个方案），本方案以"轨距=标准权"原创概念差异化
- 官方边界/控规数据缺失：所有精度敏感结论降级为方向性设计，重算路径固化在 metrics formula
- 工作量大：proposal 全文≥5000字符、25项必选文件，执行中分批验证