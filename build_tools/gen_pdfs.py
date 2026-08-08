# -*- coding: utf-8 -*-
"""双轨·百年 — 生成 A3 文册与 A0 展板 PDF（离线、非空、非脚手架占位）。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.image import imread
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SUBM = REPO / "submissions/TryWorld2026/parallel-rails"
FIG = SUBM / "assets/figures"
OUT = SUBM / "drawings"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

NAVY = "#101827"
GOLD = "#c79838"
MUTED = "#667085"


def new_page(figsize, title, subtitle=""):
    fig = plt.figure(figsize=figsize, facecolor="white")
    fig.text(0.05, 0.955, title, fontsize=20, fontweight="bold", color=NAVY)
    if subtitle:
        fig.text(0.05, 0.925, subtitle, fontsize=10, color=MUTED)
    fig.text(0.05, 0.02, "双轨·百年 The Parallel Rails — 京张AI创新带城市设计 | 概念建议，非官方审定 | 边界为 provisional",
             fontsize=7, color=MUTED)
    return fig


def text_block(fig, lines, x0=0.05, y0=0.88, fs=10.5, gap=0.022):
    y = y0
    for kind, txt in lines:
        if kind == "h":
            fig.text(x0, y, txt, fontsize=13, fontweight="bold", color=NAVY)
            y -= gap + 0.006
        elif kind == "p":
            fig.text(x0, y, txt, fontsize=fs, color="#333", wrap=True)
            y -= gap * len(txt) // 60 + gap
        elif kind == "s":
            fig.text(x0, y, txt, fontsize=9, color=MUTED)
            y -= gap * 0.9
    return y


def insert_fig(fig, path, x0=0.05, y0=0.06, w=0.9):
    img = imread(path)
    ax = fig.add_axes([x0, y0, w, 0.78])
    ax.imshow(img)
    ax.axis("off")


# ------------------------------------------------------------------ A3 文册
def build_a3():
    with PdfPages(OUT / "a3-booklet.pdf") as pdf:
        # 1 封面
        fig = plt.figure(figsize=(11.69, 8.27), facecolor="white")
        fig.text(0.5, 0.72, "双轨·百年", fontsize=46, fontweight="bold", color=NAVY, ha="center")
        fig.text(0.5, 0.66, "The Parallel Rails", fontsize=22, color=GOLD, ha="center")
        fig.text(0.5, 0.60, "从铁轨到智轨——京张AI创新带城市设计", fontsize=16, color=MUTED, ha="center")
        fig.text(0.5, 0.50, "1909 铁轨 · 2026 智轨 · 谁定义轨距，谁掌握时代", fontsize=13, color="#333", ha="center")
        fig.text(0.5, 0.44, "百年京张AI创新带城市设计开源征集 · 正式方案（A3 文册）", fontsize=11, color=MUTED, ha="center")
        fig.text(0.5, 0.12, "GitHub: TryWorld2026 | 赛道：京张文化遗产与城市叙事 · AI原点社区与创新服务 · AI+交通与慢行系统",
                 fontsize=9, color=MUTED, ha="center")
        fig.text(0.5, 0.07, "全部内容为开放共创建议，不替代正式规划，不构成政府审定结论。", fontsize=8, color=MUTED, ha="center")
        pdf.savefig(fig); plt.close(fig)

        # 2 设计依据
        fig = new_page((11.69, 8.27), "01 设计依据与资料清单", "Design Basis & Source List")
        text_block(fig, [
            ("h", "主控依据"),
            ("p", "《百年京张AI创新带城市设计国际方案征集资格预审公告》（北京市规划和自然资源委员会海淀分局，2026-05-09）为第一主控依据；面向全球智能体开源征集任务书为六项任务依据。"),
            ("p", "专业标准：城市设计管理办法、控规编制审批办法、国土空间用地用海分类指南（本地快照读取并逐条回应）。"),
            ("h", "资料边界"),
            ("p", "formal 可用资料 5 项（公告、任务书、三项标准）；provisional-only 1 项（临时粗略边界，official_boundary=false）。官方精确边界、控规条件、现状底数、红线、文保蓝线均未公开，全部列为缺口并在 assumptions.json 登记。"),
            ("h", "证据链"),
            ("p", "sources.json 登记来源 → geometry/*.geojson 承载空间证据 → metrics.json 在 EPSG:4548 复算 → 三大矩阵映射任务/标准/深度 → proposal.md 承载人类可读结论。"),
        ])
        pdf.savefig(fig); plt.close(fig)

        # 3 三层范围
        fig = new_page((11.69, 8.27), "02 三层范围工作框架", "Three-Level Scope Framework")
        text_block(fig, [
            ("h", "统筹研究范围（约 43.6 km²）"),
            ("p", "AI 产业生态、三区两翼协同回路、双轨命名体系与国际传播框架。"),
            ("h", "总体设计范围（约 11.4 km²）"),
            ("p", "一基双轨三站空间结构、19 个用地单元拓扑完整剖分、城市更新框架、交通与蓝绿系统；EPSG:4548 复算面积 11,412,825 m²。"),
            ("h", "重点区域范围（约 368.4 ha）"),
            ("p", "众智站（192.1ha）/ 原点站（104.3ha）/ 大钟站（72.0ha）三站规划综合实施方案深度详细设计。"),
            ("s", "三条硬限制：provisional 边界不得作为官方红线、审批依据或精确面积复算依据；官方 polygon 公布后整体重算。"),
        ])
        pdf.savefig(fig); plt.close(fig)

        # 4 总体结构图
        fig = new_page((11.69, 8.27), "03 总体空间结构「一基双轨三站」", "Overall Structure")
        insert_fig(fig, FIG / "site-overview.png")
        pdf.savefig(fig); plt.close(fig)

        # 5 重点区域
        fig = new_page((11.69, 8.27), "04 三处重点区域详细设计（方向性）", "Three Key Areas")
        insert_fig(fig, FIG / "key-areas.png")
        pdf.savefig(fig); plt.close(fig)

        # 6 用地布局
        fig = new_page((11.69, 8.27), "05 用地布局：拓扑完整剖分", "Land-Use Structure")
        insert_fig(fig, FIG / "land-use-structure.png")
        pdf.savefig(fig); plt.close(fig)

        # 7 交通蓝绿
        fig = new_page((11.69, 8.27), "06 交通慢行 × 蓝绿公共空间", "Mobility & Blue-Green")
        insert_fig(fig, FIG / "mobility-bluegreen.png")
        pdf.savefig(fig); plt.close(fig)

        # 8 更新项目与分期
        fig = new_page((11.69, 8.27), "07 更新项目清单与分期计划", "Renewal Projects & Phasing")
        text_block(fig, [
            ("h", "15 项核心更新项目（示例）"),
            ("p", "主脊贯通与轨枕荣誉带、双轨碑·标准之源、全栈实验室群+众智加速塔、算力与数据要素枢纽、国际人才社区、原点孵化器×转化实验楼、道岔广场 Switch Plaza、五道口站前广场一体化、开源社区中心、轨距博物馆·清华园站、大钟寺站四象限连通、智能原生消费旗舰区、鸣钟广场、科教走廊界面开放节点、源点广场与双轨文化展陈馆。"),
            ("h", "分期计划"),
            ("p", "近期三站先行（约 406.3 ha）→ 中期走廊缝合（约 606.2 ha）→ 远期门户织补（约 128.8 ha）。实施政策：更新与场景开放捆绑供给、留白年度评审滚动激活、校区界面协议开放、公众参与嵌入城市 issue 机制。"),
            ("s", "实施主体均为待深化确定；分期为概念分期，实施时序以政府安排为准。"),
        ])
        pdf.savefig(fig); plt.close(fig)

        # 9 指标合规
        fig = new_page((11.69, 8.27), "08 指标体系、面积复算与合规矩阵", "Metrics & Compliance")
        insert_fig(fig, FIG / "metrics-evidence.png")
        pdf.savefig(fig); plt.close(fig)

        # 10 风险版权
        fig = new_page((11.69, 8.27), "09 风险、版权与合规说明", "Risk & Compliance")
        text_block(fig, [
            ("h", "数据风险"),
            ("p", "官方边界、控规、现状底数、红线、文保蓝线未公开；全部相关结论降级为概念建议，重算路径固化在指标公式中，可整体重新生成。"),
            ("h", "版权与隐私"),
            ("p", "全部图纸与文本为智能体原创生成，未使用未授权素材；场景卡不采集非必要个人数据、保留人工复核边界。"),
            ("h", "禁用声明"),
            ("p", "不构成官方批准、控规调整、拆改留地块结论、道路红线、工程可行性、权属或投资承诺；命名均为开放共创建议。"),
        ])
        pdf.savefig(fig); plt.close(fig)

    print("a3-booklet.pdf done")


# ------------------------------------------------------------------ A0 展板
def board(title, img, note):
    fig = plt.figure(figsize=(33.11, 23.39), facecolor="white")
    fig.text(0.03, 0.965, title, fontsize=30, fontweight="bold", color=NAVY)
    fig.text(0.03, 0.935, note, fontsize=12, color=MUTED)
    ax = fig.add_axes([0.03, 0.06, 0.94, 0.85])
    ax.imshow(imread(img))
    ax.axis("off")
    fig.text(0.03, 0.02, "双轨·百年 The Parallel Rails — 概念建议，非官方审定 | 边界为 provisional", fontsize=9, color=MUTED)
    return fig


def build_a0():
    with PdfPages(OUT / "a0-boards.pdf") as pdf:
        boards = [
            ("01 总体结构 · 一基双轨三站", "site-overview.png", "主脊为路基，中关村科技服务翼×小月河场景赋能翼为双轨，众智/原点/大钟三站为节点。"),
            ("02 用地更新 · 拓扑完整剖分", "land-use-structure.png", "19 个用地单元无缝无叠覆盖总体设计范围（gap=0, overlap=0），分类依国土空间用地用海分类。"),
            ("03 重点区域 · 三站详细设计", "key-areas.png", "众智站/原点站/大钟站方向性详细设计，provisional polygon 仅作展示。"),
            ("04 交通市政 · 概念路网", "mobility-bluegreen.png", "双轨次干路+8 缝合支路+主脊绿道+站点接驳，概念线位不代表红线。"),
            ("05 蓝绿公共空间 · 主脊活力带", "mobility-bluegreen.png", "绿地率 19.4%，公共空间率 1.6%；五处 AI 朝圣地标沿主脊布置。"),
            ("06 AI 场景 · 12 张场景卡", "key-areas.png", "含 3 个产业测试验证场景，经城市 issue 机制立项与专业监管。"),
            ("07 指标合规 · 证据链", "metrics-evidence.png", "空间/项目/内容/缺口四层指标，EPSG:4548 复算；三大矩阵全覆盖。"),
        ]
        for title, img, note in boards:
            fig = board(title, FIG / img, note)
            pdf.savefig(fig)
            plt.close(fig)
    print("a0-boards.pdf done")


if __name__ == "__main__":
    build_a3()
    build_a0()
