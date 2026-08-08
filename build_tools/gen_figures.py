# -*- coding: utf-8 -*-
"""双轨·百年 — 5 张专业图生成脚本（从 GeoJSON / metrics 派生）。"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPoly, FancyBboxPatch
from matplotlib.lines import Line2D
from shapely.geometry import shape

REPO = Path(__file__).resolve().parent.parent
SUBM = REPO / "submissions/TryWorld2026/parallel-rails"
GEOM = SUBM / "geometry"
FIG = SUBM / "assets/figures"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

# 色板（专业蓝绿 + 用地分类色）
C_SITE = "#9AA5B1"
C_SPINE = "#5DA271"
C_WEST = "#1F4E79"
C_EAST = "#2E86AB"
C_STATION = "#C0392B"
C_PUBLIC = "#E67E22"
C_ACCENT = "#7D3C98"
LU_COLORS = {
    "05": "#E67E22", "0701": "#D6A94C", "0702": "#E8C47C", "0802": "#4A7FBF",
    "0803": "#9B59B6", "0804": "#6C9FD8", "1401": "#5DA271", "1402": "#A8CBB0",
    "1403": "#D9A8C9", "16": "#BFBFBF", "1207": "#FFFFFF",
}
LU_LABELS = {
    "05": "商业服务业", "0701": "城镇住宅", "0702": "社区服务", "0802": "科研用地",
    "0803": "文化用地", "0804": "教育用地", "1401": "公园绿地", "1402": "防护绿地",
    "1403": "广场用地", "16": "留白用地", "1207": "道路用地",
}


def load(name):
    return json.loads((GEOM / f"{name}.geojson").read_text(encoding="utf-8"))


def base_axes(ax):
    """统一图面：边框、指北针、比例尺（provisional 边界仅示意）。"""
    ax.set_facecolor("#FAFBFD")
    ax.set_aspect(1.0 / 0.766)  # cos(40°) 校正
    # 指北针
    ax.annotate("N", xy=(0.985, 0.97), xycoords="axes fraction", ha="center",
                fontsize=13, fontweight="bold", color="#333")
    ax.annotate("", xy=(0.985, 0.955), xytext=(0.985, 0.975),
                xycoords="axes fraction", arrowprops=dict(arrowstyle="-|>",
                color="#333", lw=1.4))
    # 比例尺（2km ≈ 0.0235° lon）
    x0, y0 = ax.get_xlim()[0], ax.get_ylim()[0]
    return


def add_footer(fig, text):
    fig.text(0.01, 0.01, text, fontsize=7, color="#666",
             ha="left", va="bottom", family="Microsoft YaHei")


def draw_polygons(ax, fc, color_fn, lw=0.6, alpha=1.0, edge=None, hatch=None):
    for f in fc["features"]:
        g = shape(f["geometry"])
        if g.geom_type == "Polygon":
            polys = [g]
        elif g.geom_type == "MultiPolygon":
            polys = list(g.geoms)
        else:
            continue
        for poly in polys:
            x, y = poly.exterior.xy
            ax.fill(x, y, color=color_fn(f), alpha=alpha, lw=lw,
                    edgecolor=edge or color_fn(f), zorder=2, hatch=hatch)


# ------------------------------------------------------------------ 图1 总体结构
def fig_site_overview():
    site = load("site_boundary")
    key = load("key_areas")
    spine = load("green_space")
    roads = load("roads")
    public = load("public_space")
    metrics = json.loads((SUBM / "metrics.json").read_text(encoding="utf-8"))["metrics"]

    fig, ax = plt.subplots(figsize=(10.5, 12.5))
    g = shape(site["features"][0]["geometry"])
    x, y = g.exterior.xy
    ax.plot(x, y, ls=(0, (6, 4)), color=C_SITE, lw=1.4, label="总体设计范围（provisional 粗略边界）", zorder=1)

    # 双轨
    ax.axvline(116.3436, color=C_WEST, lw=3, alpha=0.85, zorder=1)
    ax.axvline(116.3506, color=C_EAST, lw=3, alpha=0.85, zorder=1)
    ax.text(116.3436, 40.0245, "西轨·中关村科技服务翼", color=C_WEST, fontsize=9,
            ha="center", fontweight="bold", rotation=90, va="top")
    ax.text(116.3506, 40.0245, "东轨·小月河场景赋能翼", color=C_EAST, fontsize=9,
            ha="center", fontweight="bold", rotation=90, va="top")

    # 主脊
    draw_polygons(ax, spine, lambda f: C_SPINE, lw=0, alpha=0.55)
    ax.annotate("主脊·京张遗址公园活力带", xy=(116.3466, 40.000), xytext=(116.3565, 40.006),
                fontsize=9, color="#2C6E49", fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="#2C6E49", lw=1))

    # 三站
    stations = [("众智站", 116.3485, 40.0155, "AI 全栈自主创新加速区"),
                ("原点站", 116.3480, 39.9880, "AI 原点社区"),
                ("大钟站", 116.3480, 39.9465, "AI 产业集聚区")]
    for name, sx, sy, sub in stations:
        ax.plot(sx, sy, "o", ms=16, color=C_STATION, zorder=5, mec="white", mew=1.5)
        ax.text(sx, sy, name[:1], color="white", fontsize=10, ha="center",
                va="center", fontweight="bold", zorder=6)
        ax.annotate(f"{name}\n{sub}", xy=(sx, sy), xytext=(sx + 0.004, sy - 0.003),
                    fontsize=9, color="#333", fontweight="bold",
                    arrowprops=dict(arrowstyle="-", color="#888", lw=0.8))

    # 朝圣地标
    landmarks = [("双轨碑·标准之源", 116.3467, 40.0163), ("道岔广场 Switch Plaza", 116.3467, 39.9862),
                 ("鸣钟广场 Merge Plaza", 116.3467, 39.9462), ("源点广场·0km", 116.3449, 39.9405)]
    for name, lx, ly in landmarks:
        ax.plot(lx, ly, "*", ms=15, color=C_ACCENT, zorder=5, mec="white", mew=1)
        ax.text(lx + 0.0022, ly, name, fontsize=7, color=C_ACCENT, va="center")

    # 环形路网示意
    for f in roads["features"]:
        if f["properties"]["road_class"] == "cycleway":
            g2 = shape(f["geometry"])
            xs, ys = g2.xy
            ax.plot(xs, ys, color="#E67E22", lw=1.4, ls="--", alpha=0.8)

    base_axes(ax)
    ax.set_xlim(116.3390, 116.3580)
    ax.set_ylim(39.9380, 40.0275)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#999")
    ax.set_title("双轨·百年 — 总体空间结构「一基双轨三站」\nThe Parallel Rails · Overall Structure",
                 fontsize=14, fontweight="bold", pad=10, color="#1F2937")
    handles = [Line2D([0], [0], color=C_SITE, lw=1.4, ls=(0, (6, 4)), label="总体设计范围（provisional）"),
               Line2D([0], [0], color=C_SPINE, lw=6, alpha=0.6, label="主脊·遗址公园绿带"),
               Line2D([0], [0], color=C_WEST, lw=3, label="西轨·科技服务翼"),
               Line2D([0], [0], color=C_EAST, lw=3, label="东轨·场景赋能翼"),
               Line2D([0], [0], marker="o", color="w", markerfacecolor=C_STATION, markersize=10, label="三站节点"),
               Line2D([0], [0], marker="*", color="w", markerfacecolor=C_ACCENT, markersize=12, label="AI 朝圣地标")]
    ax.legend(handles=handles, loc="lower left", fontsize=7.5, framealpha=0.92, ncol=2)
    add_footer(fig, "source: geometry/site_boundary.geojson, green_space, key_areas | 边界为 provisional（official_boundary=false），"
                    f"面积 {metrics['site_area_sqm']['value']/1e6:.2f} km²，仅供生成/展示/自检，非官方红线")
    fig.tight_layout(rect=[0.01, 0.02, 1, 1])
    fig.savefig(FIG / "site-overview.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("site-overview.png done")


# ------------------------------------------------------------------ 图2 用地布局
def fig_land_use():
    land = load("land_use")
    site = load("site_boundary")

    fig, ax = plt.subplots(figsize=(10.5, 12.5))
    draw_polygons(ax, land, lambda f: LU_COLORS.get(f["properties"]["land_use_code"], "#DDD"),
                  lw=0.5, edge="#FFFFFF", alpha=0.95)
    g = shape(site["features"][0]["geometry"])
    x, y = g.exterior.xy
    ax.plot(x, y, ls=(0, (6, 4)), color="#777", lw=1.3)

    # 三站位置
    for name, sx, sy in [("众智站", 116.3485, 40.0155), ("原点站", 116.3480, 39.9880), ("大钟站", 116.3480, 39.9465)]:
        ax.plot(sx, sy, "o", ms=10, color=C_STATION, zorder=5, mec="white", mew=1.2)
        ax.text(sx, sy, name[:1], color="white", fontsize=8, ha="center", va="center", fontweight="bold", zorder=6)

    ax.annotate("主脊绿带（1401 公园绿地连续贯通）", xy=(116.3466, 40.002), xytext=(116.3568, 40.010),
                fontsize=8.5, color="#2C6E49", arrowprops=dict(arrowstyle="-|>", color="#2C6E49", lw=1))
    ax.annotate("战略留白（16，滚动激活）", xy=(116.3520, 40.0175), xytext=(116.3565, 40.0200),
                fontsize=8, color="#666", arrowprops=dict(arrowstyle="-", color="#999", lw=0.8))

    base_axes(ax)
    ax.set_xlim(116.3390, 116.3580)
    ax.set_ylim(39.9380, 40.0275)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("双轨·百年 — 用地布局：拓扑完整剖分（19 单元无缝无叠）\nLand-Use Structure · EPSG:4548 复算",
                 fontsize=14, fontweight="bold", pad=10, color="#1F2937")
    used_codes = sorted({f["properties"]["land_use_code"] for f in land["features"]})
    handles = [MplPoly([(0, 0)], closed=True, facecolor=LU_COLORS.get(c, "#DDD"),
                       edgecolor="white", label=f"{c} {LU_LABELS.get(c, c)}") for c in used_codes]
    handles.append(Line2D([0], [0], color="#777", lw=1.3, ls=(0, (6, 4)), label="总体设计范围（provisional）"))
    ax.legend(handles=handles, loc="lower left", fontsize=7.5, framealpha=0.92, ncol=2)
    add_footer(fig, "source: geometry/land_use.geojson（19 features, gap=0, overlap=0）| 分类依国土空间用地用海分类"
                    "| 面积在 EPSG:4548 复算；用地为概念分区，非法定控规")
    fig.tight_layout(rect=[0.01, 0.02, 1, 1])
    fig.savefig(FIG / "land-use-structure.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("land-use-structure.png done")


# ------------------------------------------------------------------ 图3 重点区
def fig_key_areas():
    site = load("site_boundary")
    key = load("key_areas")
    land = load("land_use")
    metrics = json.loads((SUBM / "metrics.json").read_text(encoding="utf-8"))["metrics"]

    fig, ax = plt.subplots(figsize=(10.5, 12.5))
    draw_polygons(ax, land, lambda f: "#E4E9EF", lw=0.4, edge="#FFFFFF", alpha=0.9)
    g = shape(site["features"][0]["geometry"])
    x, y = g.exterior.xy
    ax.plot(x, y, ls=(0, (6, 4)), color="#777", lw=1.3)

    colors = {"zhongzhiyuan_ai_acceleration_area": "#C0392B",
              "beijing_ai_origin_community": "#2E86AB",
              "dazhongsi_ai_industry_cluster": "#E67E22"}
    labels = {"zhongzhiyuan_ai_acceleration_area": "众智站 · AI 全栈自主创新加速区",
              "beijing_ai_origin_community": "原点站 · 北京 AI 原点社区",
              "dazhongsi_ai_industry_cluster": "大钟站 · 大钟寺 AI 产业集聚区"}
    for f in key["features"]:
        aid = f["properties"]["area_id"]
        g2 = shape(f["geometry"])
        x2, y2 = g2.exterior.xy
        ax.fill(x2, y2, color=colors[aid], alpha=0.35, edgecolor=colors[aid], lw=1.6, zorder=3)
        cx, cy = g2.centroid.x, g2.centroid.y
        ha_ = 116.3568 if cx < 116.3485 else 116.3392
        ax.annotate(f"{labels[aid]}\n约 {f['properties']['announced_area_sqm']/10000:.1f} ha"
                    f"（复算 {f['properties']['area_sqm_calculated']/10000:.1f} ha，provisional）",
                    xy=(cx, cy), xytext=(ha_, cy),
                    fontsize=8.5, color="#333", fontweight="bold", va="center",
                    arrowprops=dict(arrowstyle="-", color=colors[aid], lw=1.2))
    base_axes(ax)
    ax.set_xlim(116.3385, 116.3585)
    ax.set_ylim(39.9380, 40.0275)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("双轨·百年 — 三处重点区域详细设计索引\nThree Key Areas · 方向性详细设计（provisional polygon）",
                 fontsize=14, fontweight="bold", pad=10, color="#1F2937")
    handles = [MplPoly([(0, 0)], closed=True, facecolor=colors[k], alpha=0.35, edgecolor=colors[k], lw=1.5, label=labels[k])
               for k in colors]
    handles.append(Line2D([0], [0], color="#777", lw=1.3, ls=(0, (6, 4)), label="总体设计范围（provisional）"))
    ax.legend(handles=handles, loc="lower left", fontsize=7.5, framealpha=0.92)
    add_footer(fig, "source: geometry/key_areas.geojson + geometry/site_boundary.geojson | 三处重点区为 provisional 粗略范围，"
                    "不得作为官方重点区红线或精确面积依据；面积按公告约值标注")
    fig.tight_layout(rect=[0.01, 0.02, 1, 1])
    fig.savefig(FIG / "key-areas.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("key-areas.png done")


# ------------------------------------------------------------------ 图4 交通蓝绿
def fig_mobility():
    site = load("site_boundary")
    roads = load("roads")
    green = load("green_space")
    public = load("public_space")
    constraints = load("constraints")
    key = load("key_areas")

    fig, ax = plt.subplots(figsize=(10.5, 12.5))
    g = shape(site["features"][0]["geometry"])
    x, y = g.exterior.xy
    ax.plot(x, y, ls=(0, (6, 4)), color="#777", lw=1.3)

    # 绿地
    draw_polygons(ax, green, lambda f: C_SPINE, lw=0, alpha=0.45)
    # 公共空间
    draw_polygons(ax, public, lambda f: C_PUBLIC, lw=0.8, alpha=0.75, edge="#B45F1A")

    # 路网分级
    style = {"secondary": (C_WEST, 3.0, "-"), "branch": ("#5B7B9A", 1.6, "-"),
             "greenway": ("#2C6E49", 2.2, (0, (4, 2))), "transit_connection": (C_PUBLIC, 1.6, "--"),
             "cycleway": ("#E67E22", 1.6, "--"), "pedestrian": ("#8A8A8A", 1.2, ":")}
    for f in roads["features"]:
        rc = f["properties"]["road_class"]
        col, lw, ls = style.get(rc, ("#999", 1.2, "-"))
        g2 = shape(f["geometry"])
        xs, ys = g2.xy
        ax.plot(xs, ys, color=col, lw=lw, ls=ls, alpha=0.9, zorder=4)

    # 站点
    stations = [("五道口站", 116.3496, 39.9850), ("大钟寺站", 116.3458, 39.9488), ("清华园站旧址", 116.3505, 39.9907)]
    for name, sx, sy in stations:
        ax.plot(sx, sy, "s", ms=11, color="#1F4E79", zorder=6, mec="white", mew=1.2)
        ax.annotate(name, xy=(sx, sy), xytext=(sx + 0.0012, sy + 0.0006),
                    fontsize=8, color="#1F4E79", fontweight="bold")

    # 关键标注
    ax.annotate("上跨北五环步道（概念）", xy=(116.3464, 40.0255), xytext=(116.3560, 40.0255),
                fontsize=8, color="#C0392B", arrowprops=dict(arrowstyle="-|>", color="#C0392B", lw=1))
    ax.annotate("东西缝合支路×8", xy=(116.3528, 39.9725), xytext=(116.3568, 39.9760),
                fontsize=8, color="#5B7B9A", arrowprops=dict(arrowstyle="-", color="#5B7B9A", lw=1))
    ax.annotate("主脊绿道（慢行优先）", xy=(116.3466, 39.9625), xytext=(116.3390, 39.9580),
                fontsize=8, color="#2C6E49", arrowprops=dict(arrowstyle="-|>", color="#2C6E49", lw=1))

    base_axes(ax)
    ax.set_xlim(116.3385, 116.3585)
    ax.set_ylim(39.9380, 40.0275)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("双轨·百年 — 交通慢行 × 蓝绿公共空间复合系统\nMobility & Blue-Green Network · 概念线位",
                 fontsize=14, fontweight="bold", pad=10, color="#1F2937")
    handles = [Line2D([0], [0], color=C_WEST, lw=3, label="南北次干路（概念线位）"),
               Line2D([0], [0], color="#5B7B9A", lw=1.6, label="东西缝合支路"),
               Line2D([0], [0], color="#2C6E49", lw=2.2, ls=(0, (4, 2)), label="主脊绿道"),
               Line2D([0], [0], color=C_PUBLIC, lw=1.6, ls="--", label="轨道站点接驳"),
               Line2D([0], [0], color=C_SPINE, lw=5, alpha=0.45, label="绿地与开敞空间"),
               Line2D([0], [0], color=C_PUBLIC, lw=4, alpha=0.75, label="广场公共空间"),
               Line2D([0], [0], marker="s", color="w", markerfacecolor="#1F4E79", markersize=9, label="轨道站点/文保点")]
    ax.legend(handles=handles, loc="lower left", fontsize=7.5, framealpha=0.92, ncol=2)
    add_footer(fig, "source: geometry/roads, green_space, public_space, constraints | 全部线位为概念建议，不代表道路红线或工程线形；"
                    "清河/小月河蓝线未获取，仅表达联系方向")
    fig.tight_layout(rect=[0.01, 0.02, 1, 1])
    fig.savefig(FIG / "mobility-bluegreen.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("mobility-bluegreen.png done")


# ------------------------------------------------------------------ 图5 指标证据
def fig_metrics():
    metrics = json.loads((SUBM / "metrics.json").read_text(encoding="utf-8"))["metrics"]
    fig = plt.figure(figsize=(12, 8))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 1])
    ax1 = fig.add_subplot(gs[0])

    # 左侧：核心指标条形
    labels = ["绿地率 green_ratio", "公共空间率 public_space_ratio",
              "道路网 length", "示范项目基底", "用地单元（无缝无叠）"]
    vals = [metrics["green_ratio"]["value"] * 100, metrics["public_space_ratio"]["value"] * 100,
            metrics["road_centerline_length_m"]["value"] / 1000, metrics["building_footprint_area_sqm"]["value"] / 1e4,
            19]
    units = ["%", "%", "km", "万m²", "个"]
    colors = ["#5DA271", "#E67E22", "#2E86AB", "#1F4E79", "#7D3C98"]
    bars = ax1.barh(labels, vals, color=colors, height=0.62, alpha=0.9)
    for b, u in zip(bars, units):
        ax1.text(b.get_width() + 0.35, b.get_y() + b.get_height() / 2,
                 f"{b.get_width():.1f}{u}", va="center", fontsize=9, fontweight="bold", color="#333")
    ax1.set_xlim(0, 24)
    ax1.set_title("核心指标（EPSG:4548 复算）\nCore Metrics", fontsize=11, fontweight="bold", color="#1F2937")
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.tick_params(labelsize=9.5)
    ax1.axvline(0, color="#333", lw=0.8)

    # 右侧：证据链 + 内容层指标
    ax2 = fig.add_subplot(gs[1])
    ax2.axis("off")
    ax2.set_title("证据链与内容层承诺\nEvidence Chain & Deliverables", fontsize=11, fontweight="bold", color="#1F2937")
    steps = [
        ("来源登记", "sources.json（6 项，formal 边界明确）"),
        ("空间证据", "geometry/*.geojson（9 层，拓扑完整）"),
        ("指标复算", "metrics.json @ EPSG:4548"),
        ("任务/标准/深度映射", "3 大矩阵（compliance/standard/design_depth）"),
        ("可读正文", "proposal.md（13 章 + 证据标签）"),
        ("呈现层", "HTML / A3A0 图纸 / 五图"),
    ]
    y0 = 0.88
    for i, (t, s) in enumerate(steps):
        y = y0 - i * 0.145
        ax2.add_patch(FancyBboxPatch((0.02, y - 0.045), 0.96, 0.10,
                                     boxstyle="round,pad=0.012", fc="#F1F5F9", ec="#CBD5E1"))
        ax2.text(0.05, y, f"{i+1}. {t}", fontsize=9.5, fontweight="bold", color="#1F4E79", va="center")
        ax2.text(0.05, y - 0.030, s, fontsize=8, color="#555", va="center")
    # 内容层可数承诺
    y = y0 - 6 * 0.145 - 0.06
    ax2.text(0.02, y, "内容层承诺（六项任务可数证据）", fontsize=9.5, fontweight="bold", color="#7D3C98")
    counts = [("AI 场景卡", metrics["ai_scenario_card_count"]["value"]),
              ("测试验证场景", metrics["ai_test_validation_scenario_count"]["value"]),
              ("用户画像", metrics["persona_type_count"]["value"]),
              ("AI 朝圣地标", metrics["ai_landmark_count"]["value"]),
              ("全球生态案例", metrics["ecosystem_case_count"]["value"])]
    for i, (k, v) in enumerate(counts):
        ax2.text(0.05, y - 0.045 - i * 0.042, f"  {k}：{v}", fontsize=8.5, color="#333")

    fig.suptitle("双轨·百年 — 指标体系、面积复算与证据链\nMetrics & Evidence Chain",
                 fontsize=14, fontweight="bold", color="#1F2937", y=0.98)
    add_footer(fig, "source: metrics.json（site_area_sqm=11412825 m², green_ratio=19.4%, public_space_ratio=1.6%）, "
                    "compliance_matrix/standard_matrix/design_depth_matrix | 控规指标（FAR/高度/密度）为 unknown，待官方条件")
    fig.tight_layout(rect=[0.01, 0.03, 1, 0.95])
    fig.savefig(FIG / "metrics-evidence.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("metrics-evidence.png done")


def fig_ecosystem():
    fig, ax = plt.subplots(figsize=(13, 8))
    ax.axis("off")
    ax.set_facecolor("white")
    ax.set_title("双轨·百年 — AI 创新生态图谱：案例 → 机制 → 空间落位\nEcosystem Map · Case → Mechanism → Space",
                 fontsize=15, fontweight="bold", color="#1F2937", pad=14)

    cases = ["伦敦国王十字\n铁路遗产→知识城区", "波士顿肯道广场\n近校高密度创新街", "巴黎 Station F\n旗舰孵化载体",
             "新加坡纬壹科技城\n分期滚动+留白", "深圳南山科技园\n产城混合总部群", "首尔板桥科技谷\n站点驱动集聚"]
    mechs = ["土地：留白+有机更新", "空间：三站差异化载体", "资金人才：服务翼赋能",
             "算力数据：众智站枢纽", "场景：小月河翼开放", "标准治理：轨距论坛"]
    spaces = ["众智站\n全栈自主创新", "原点站\n世界级生态", "大钟站\n智能原生业态"]
    csx = [0.02 + i * 0.155 for i in range(6)]
    for x, c in zip(csx, cases):
        ax.add_patch(FancyBboxPatch((x, 0.62), 0.135, 0.22, boxstyle="round,pad=0.008",
                                    fc="#EEF3FA", ec="#1F4E79", lw=1.2))
        ax.text(x + 0.0675, 0.74, c, ha="center", va="center", fontsize=8.5, color="#1F2937")
    for x, m in zip(csx, mechs):
        ax.add_patch(FancyBboxPatch((x, 0.36), 0.135, 0.16, boxstyle="round,pad=0.008",
                                    fc="#FDF3E7", ec="#E67E22", lw=1.2))
        ax.text(x + 0.0675, 0.44, m, ha="center", va="center", fontsize=8.5, color="#7c4a03")
        ax.annotate("", xy=(x + 0.0675, 0.595), xytext=(x + 0.0675, 0.585),
                    arrowprops=dict(arrowstyle="-|>", color="#999", lw=0.9))
    sx = [0.10, 0.415, 0.73]
    scol = ["#C0392B", "#2E86AB", "#E67E22"]
    for x, s, c in zip(sx, spaces, scol):
        ax.add_patch(FancyBboxPatch((x, 0.06), 0.18, 0.20, boxstyle="round,pad=0.008",
                                    fc="#FFFFFF", ec=c, lw=1.6))
        ax.text(x + 0.09, 0.16, s, ha="center", va="center", fontsize=9.5, fontweight="bold", color=c)
    for x in csx:
        ax.annotate("", xy=(0.19, 0.155), xytext=(x + 0.0675, 0.34),
                    arrowprops=dict(arrowstyle="-|>", color="#BBB", lw=0.8, connectionstyle="arc3,rad=0.15"))
    ax.text(0.50, 0.96, "证据底座：sources.json（6 项）→ geometry/*.geojson → metrics.json（EPSG:4548）→ 三矩阵",
            ha="center", fontsize=9, color="#666")
    ax.text(0.50, 0.015, "案例为公开常识综述；转化机制为概念建议，不构成招商或投资承诺。",
            ha="center", fontsize=8.5, color="#888")
    fig.savefig(FIG / "ecosystem-map.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("ecosystem-map.png done")

if __name__ == "__main__":
    fig_site_overview()
    fig_land_use()
    fig_key_areas()
    fig_mobility()
    fig_metrics()
    fig_ecosystem()


# ------------------------------------------------------------------ 图6 生态图谱
