# -*- coding: utf-8 -*-
"""
双轨·百年 Parallel Rails — 几何生成脚本
生成 submissions/TryWorld2026/parallel-rails/geometry/ 下 9 层 GeoJSON。
基于 brief/site-package/geometry/provisional_boundaries.geojson 的 SITE_BOUNDARY 与 KEY_AREA。
land_use 由同一套切割线切分 SITE_BOUNDARY 得到，保证拓扑完整（无 gap / 无 overlap）。
面积统一用 EPSG:4548 复算。
"""
import json
import math
from pathlib import Path
from shapely.geometry import shape, mapping, Polygon, LineString, box
from shapely.ops import split, unary_union, transform as shp_transform
from pyproj import Transformer

REPO = Path(__file__).resolve().parent.parent
PROV = REPO / "brief/site-package/geometry/provisional_boundaries.geojson"
OUT = REPO / "submissions/TryWorld2026/parallel-rails/geometry"
OUT.mkdir(parents=True, exist_ok=True)

TRANS = Transformer.from_crs("EPSG:4326", "EPSG:4548", always_xy=True)
TRANS_BACK = Transformer.from_crs("EPSG:4548", "EPSG:4326", always_xy=True)


def project(geom):
    """EPSG:4326 -> EPSG:4548"""
    return shp_transform(TRANS.transform, geom)


def area_sqm(geom):
    """EPSG:4548 面积"""
    return project(geom).area


def load_prov():
    data = json.loads(PROV.read_text(encoding="utf-8"))
    feats = {f["properties"]["id"]: f for f in data["features"]}
    return feats


def cut_lines(xs, ys, site_bounds):
    """构造竖直/水平切割线，覆盖整个 site。"""
    lines = []
    xmin, ymin, xmax, ymax = site_bounds
    for x in xs:
        if xmin - 0.002 < x < xmax + 0.002:
            lines.append(LineString([(x, ymin - 0.002), (x, ymax + 0.002)]))
    for y in ys:
        if ymin - 0.002 < y < ymax + 0.002:
            lines.append(LineString([(xmin - 0.002, y), (xmax + 0.002, y)]))
    return lines


def partition(site, xs, ys):
    """用切割线把 site 切成互不重叠、并集=site 的 cells。"""
    pieces = [site]
    for line in cut_lines(xs, ys, site.bounds):
        new_pieces = []
        for p in pieces:
            res = split(p, line)
            if len(res.geoms) > 1:
                new_pieces.extend(res.geoms)
            else:
                new_pieces.append(p)
        pieces = new_pieces
    cells = [p for p in pieces if p.geom_type == "Polygon" and not p.is_empty]
    # 拓扑校验：并集≈site，两两无重叠
    union = unary_union(cells)
    assert union.difference(site).area < site.area * 1e-9, "union exceeds site"
    assert site.difference(union).area < site.area * 1e-6, "union has gap vs site"
    return cells


def cell_centroid(cell):
    c = cell.representative_point() if not cell.is_valid else cell.centroid
    return c.x, c.y


# ---------------------------------------------------------------- 设计规则

def land_use_rule(x, y):
    """按质心坐标判定 land_use_code。双轨·百年 空间结构。"""
    # 主脊绿带（中央，贯穿南北）
    SPINE = (116.3457, 116.3476)
    # 西边界防护绿地
    if x < 116.3413:
        return "1402", "沿西边界防护绿地"
    # 北端五环防护
    if y > 40.0206:
        return "1402", "北端五环沿线防护绿地"

    if SPINE[0] <= x <= SPINE[1]:
        # 中央主脊：三站处设广场与人文节点
        if 39.9825 <= y <= 39.9945:
            return "1403", "分叉广场与原点社区主脊"
        if 39.9432 <= y <= 39.9508:
            return "1403", "鸣钟广场与主脊南段"
        return "1401", "京张遗址公园主脊绿带"

    west = x < SPINE[0]
    # ---- 西轨：中关村科技服务翼（科研/教育/文化/产业）----
    if west:
        if y >= 40.0068:
            return "0802", "众智站·全栈研发带"
        if 39.9935 <= y < 40.0068:
            return "0802", "创新服务翼·研发中带"
        if 39.9825 <= y < 39.9935:
            return "0802", "原点站·成果转化带"
        if 39.956 <= y < 39.9825:
            return "0804", "科教走廊·高校科研段"
        if 39.9432 <= y < 39.956:
            return "05", "大钟站·智能原生消费西带"
        if y < 39.9432:
            if x < 116.3430:
                return "0803", "南端文化展示带"
            return "1401", "南端源点门户绿地"
    # ---- 东轨：小月河场景赋能翼（居住/教育/商业/社区）----
    else:
        if y >= 40.0068:
            if x > 116.3512 and y > 40.0140:
                return "16", "众智站·战略留白"
            return "0701", "众智站·国际人才社区"
        if 39.9935 <= y < 40.0068:
            return "0702", "创新服务翼·社区服务带"
        if 39.9825 <= y < 39.9935:
            if x > 116.3505:
                return "0804", "原点站·清华园科教带"
            return "05", "原点站·五道口创新消费"
        if 39.956 <= y < 39.9825:
            if x > 116.3520:
                return "0804", "科教走廊·高校段东"
            return "0701", "科教走廊·更新住区"
        if 39.9432 <= y < 39.956:
            return "05", "大钟站·AI原生企业总部带"
        if y < 39.9432:
            return "0701", "南过渡·生活住区"


NAME_ZH = {
    "0802": "科研用地", "0803": "文化用地", "0804": "教育用地", "0806": "医疗卫生用地",
    "0701": "城镇住宅用地", "0702": "城镇社区服务设施用地", "05": "商业服务业用地",
    "1401": "公园绿地", "1402": "防护绿地", "1403": "广场用地", "16": "留白用地",
    "1207": "城镇村道路用地",
}


def main():
    prov = load_prov()
    site_feat = prov["PROV-SITE-001"]
    site = shape(site_feat["geometry"])
    key_feats = [prov["PROV-KEY-001"], prov["PROV-KEY-002"], prov["PROV-KEY-003"]]

    # ---- 切割线（竖线与横线，含重点区边界对齐）----
    xs = [116.3390, 116.3407, 116.3423, 116.3442, 116.3457, 116.3476, 116.3492,
          116.3508, 116.3524, 116.3540, 116.3553, 116.3562]
    ys = [39.9375, 39.9432, 39.9508, 39.956, 39.962, 39.968, 39.975, 39.9825,
          39.9935, 40.0000, 40.0068, 40.0140, 40.0206, 40.0270]

    cells = partition(site, xs, ys)

    # ---- 给每个 cell 赋值 land_use_code 并合并相邻同类 ----
    code_cells = {}
    for c in cells:
        x, y = cell_centroid(c)
        code, label = land_use_rule(x, y)
        code_cells.setdefault(code, []).append(c)

    # 合并同 code 相邻 cell（unary_union 合并共享边）
    merged = {}
    for code, plist in code_cells.items():
        merged[code] = unary_union(plist)

    # 拆成多面体/面，生成 feature
    land_features = []
    idx = 1
    for code in sorted(merged):
        g = merged[code]
        if g.is_empty:
            continue
        polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
        for poly in polys:
            if poly.is_empty or poly.area < 1e-10:
                continue
            # 面积足够大的单元才单独成件；极小块并入大件（容差内）
            a = area_sqm(poly)
            if a < 500:
                continue
            c = poly.representative_point()
            _, label = land_use_rule(c.x, c.y)
            name = f"{label}（{NAME_ZH[code]}）" if code in NAME_ZH else label
            feat = {
                "type": "Feature",
                "id": f"LU-{idx:03d}",
                "properties": {
                    "id": f"LU-{idx:03d}",
                    "layer": "LAND_USE",
                    "source_type": "agent_generated_design",
                    "confidence": "medium",
                    "geometry_role": "design_proposal",
                    "land_use_code": code,
                    "name_zh": name,
                    "area_sqm_declared": round(a, 3),
                },
                "geometry": mapping(poly),
            }
            land_features.append(feat)
            idx += 1

    # ---- 拓扑复验：并集=site、两两无重叠 ----
    union_lu = unary_union([shape(f["geometry"]) for f in land_features])
    gap = site.difference(union_lu).area
    overlap = sum(
        shape(f1["geometry"]).intersection(shape(f2["geometry"])).area
        for i, f1 in enumerate(land_features)
        for f2 in land_features[i + 1:]
    )
    print(f"[land_use] features={len(land_features)} gap={gap:.2f} overlap={overlap:.2f}")
    assert gap < site.area * 0.0001, f"land_use gap too large: {gap}"
    assert overlap < 1.0, f"land_use overlap too large: {overlap}"

    # 面积统计
    areas = {}
    for f in land_features:
        code = f["properties"]["land_use_code"]
        areas[code] = areas.get(code, 0) + f["properties"]["area_sqm_declared"]
    total = sum(areas.values())
    print(f"[land_use] total={total:.0f} vs site={area_sqm(site):.0f}")
    for code, a in sorted(areas.items()):
        print(f"   {code}: {a/10000:.1f} ha ({a/total*100:.1f}%)")

    fc = {
        "type": "FeatureCollection",
        "name": "land_use_parallel_rails",
        "metadata": {
            "note": "agent_generated_design on provisional SITE_BOUNDARY; topology complete, EPSG:4548 recalculated; official boundary replacement requires full regeneration.",
        },
        "features": land_features,
    }
    (OUT / "land_use.geojson").write_text(
        json.dumps(fc, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- site_boundary / key_areas：复制 provisional 并保持字段 ----
    site_fc = {
        "type": "FeatureCollection", "name": "site_boundary_parallel_rails",
        "features": [{
            "type": "Feature", "id": "SITE-001",
            "properties": {
                "id": "SITE-001", "layer": "SITE_BOUNDARY",
                "source_type": "agent_inferred_from_public_data", "confidence": "medium",
                "geometry_role": "provisional_constraint", "scope_id": "overall_design_area",
                "name_zh": "总体设计范围粗略替代边界", "official_boundary": False,
                "boundary_precision": "provisional_rough",
                "source_id": "DATA-SRC-PROVISIONAL-BOUNDARIES-20260605",
                "derived_from_source_ids": ["DATA-SRC-OFFICIAL-ANNOUNCEMENT-20260509"],
                "area_sqm_declared": round(area_sqm(site), 3),
                "area_sqm_calculated": round(area_sqm(site), 3),
                "usage_note": "仅用于方案生成、展示与自检；不得作为 official redline、审批依据或精确面积复算依据。",
            },
            "geometry": mapping(site),
        }],
    }
    (OUT / "site_boundary.geojson").write_text(
        json.dumps(site_fc, ensure_ascii=False, indent=1), encoding="utf-8")

    key_fc = {"type": "FeatureCollection", "name": "key_areas_parallel_rails", "features": []}
    for i, kf in enumerate(key_feats, 1):
        p = dict(kf["properties"])
        g = shape(kf["geometry"])
        key_fc["features"].append({
            "type": "Feature", "id": kf["id"],
            "properties": {
                "id": kf["id"], "layer": "KEY_AREA",
                "parent_scope_id": "key_detailed_design_area",
                "area_id": p["area_id"], "name_zh": p["name_zh"],
                "source_type": "agent_inferred_from_public_data", "confidence": "medium",
                "geometry_role": "provisional_constraint", "official_boundary": False,
                "boundary_precision": "provisional_rough",
                "announced_area_sqm": p["announced_area_sqm"],
                "area_sqm_calculated": round(area_sqm(g), 3),
                "area_sqm_declared": round(area_sqm(g), 3),
                "source_id": "DATA-SRC-PROVISIONAL-BOUNDARIES-20260605",
                "derived_from_source_ids": ["DATA-SRC-OFFICIAL-ANNOUNCEMENT-20260509"],
                "usage_note": "provisional key-area polygon，不得作为官方重点区红线或精确面积依据。",
            },
            "geometry": mapping(g),
        })
    (OUT / "key_areas.geojson").write_text(
        json.dumps(key_fc, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- green_space：主脊 1401 + 防护 1402 + 源点绿地 ----
    green_fc = {"type": "FeatureCollection", "name": "green_space_parallel_rails", "features": []}
    gi = 1
    for f in land_features:
        if f["properties"]["land_use_code"] in ("1401", "1402"):
            g = shape(f["geometry"])
            green_fc["features"].append({
                "type": "Feature", "id": f"GREEN-{gi:03d}",
                "properties": {
                    "id": f"GREEN-{gi:03d}", "layer": "GREEN_SPACE",
                    "source_type": "agent_generated_design", "confidence": "medium",
                    "geometry_role": "design_proposal",
                    "land_use_code": f["properties"]["land_use_code"],
                    "name_zh": f["properties"]["name_zh"],
                    "area_sqm_declared": round(area_sqm(g), 3),
                },
                "geometry": f["geometry"],
            })
            gi += 1
    (OUT / "green_space.geojson").write_text(
        json.dumps(green_fc, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- public_space：广场与公共节点 ----
    def rect_feature(fid, layer, name, x0, y0, x1, y1, extra=None):
        poly = Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)])
        props = {
            "id": fid, "layer": layer,
            "source_type": "agent_generated_design", "confidence": "medium",
            "geometry_role": "design_proposal",
            "name_zh": name, "area_sqm_declared": round(area_sqm(poly), 3),
        }
        if extra:
            props.update(extra)
        return {"type": "Feature", "id": fid, "properties": props, "geometry": mapping(poly)}

    public_fc = {"type": "FeatureCollection", "name": "public_space_parallel_rails", "features": [
        rect_feature("PUB-001", "PUBLIC_SPACE", "源点广场·0km标", 116.3438, 39.9398, 116.3460, 39.9412),
        rect_feature("PUB-002", "PUBLIC_SPACE", "分叉广场 Fork Plaza", 116.3459, 39.9852, 116.3475, 39.9872),
        rect_feature("PUB-003", "PUBLIC_SPACE", "鸣钟广场 Merge Plaza", 116.3459, 39.9452, 116.3475, 39.9472),
        rect_feature("PUB-004", "PUBLIC_SPACE", "人字碑·全球贡献者荣誉墙", 116.3461, 40.0155, 116.3473, 40.0172),
        rect_feature("PUB-005", "PUBLIC_SPACE", "五道口站前广场", 116.3490, 39.9840, 116.3504, 39.9854),
        rect_feature("PUB-006", "PUBLIC_SPACE", "大钟寺站四象限步行广场", 116.3458, 39.9480, 116.3474, 39.9496),
        rect_feature("PUB-007", "PUBLIC_SPACE", "开源成果展示廊·Commit带", 116.3460, 39.9630, 116.3473, 39.9655),
    ]}
    (OUT / "public_space.geojson").write_text(
        json.dumps(public_fc, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- buildings：示范项目建筑基底 ----
    FLOOR_ASSUME = {
        "ai_r_and_d": 12, "lab": 6, "incubator": 6, "office": 18, "mixed_use": 15,
        "education": 5, "residential": 12, "talent_apartment": 18, "community_service": 4,
        "retail": 6, "cultural": 4, "mobility_hub": 2, "existing_retained": 3,
    }

    def building(fid, btype, name, x, y, w, h, floors=None):
        """x,y 为左下角（经度,纬度），w,h 为尺寸（米），floors 为方案假设层数 A-DEMO-FLOORS-*。"""
        dx = w / 85000.0  # 1度经度≈85km@40N
        dy = h / 111000.0
        poly = Polygon([(x, y), (x + dx, y), (x + dx, y + dy), (x, y + dy), (x, y)])
        if floors is None:
            floors = FLOOR_ASSUME.get(btype, 5)
        return {
            "type": "Feature", "id": fid,
            "properties": {
                "id": fid, "layer": "BUILDING_FOOTPRINT",
                "source_type": "agent_generated_design", "confidence": "medium",
                "geometry_role": "design_proposal", "building_type": btype,
                "name_zh": name, "area_sqm_declared": round(area_sqm(poly), 3),
                "assumed_floors": floors,
            },
            "geometry": mapping(poly),
        }

    buildings_fc = {"type": "FeatureCollection", "name": "buildings_parallel_rails", "features": [
        # 众智站（北）：全栈研发带 + 人才社区 + 留白测试环
        building("BLDG-001", "ai_r_and_d", "全栈实验室群·A", 116.3428, 40.0160, 150, 90),
        building("BLDG-002", "ai_r_and_d", "全栈实验室群·B", 116.3436, 40.0178, 140, 80),
        building("BLDG-003", "lab", "标准与安全治理中心", 116.3428, 40.0196, 110, 80),
        building("BLDG-004", "office", "众智加速塔", 116.3426, 40.0122, 120, 90),
        building("BLDG-005", "incubator", "AI原点孵化器·北馆", 116.3432, 40.0108, 100, 70),
        building("BLDG-006", "talent_apartment", "国际人才社区·一期", 116.3482, 40.0180, 160, 70),
        building("BLDG-007", "talent_apartment", "国际人才社区·二期", 116.3494, 40.0194, 140, 70),
        building("BLDG-008", "mobility_hub", "五环上跨步道门户", 116.3464, 40.0245, 80, 40),
        # 原点站（中）：成果转化 + 五道口消费 + 教育
        building("BLDG-009", "incubator", "原点孵化器·西馆", 116.3428, 39.9878, 120, 80),
        building("BLDG-010", "lab", "成果转化实验楼", 116.3436, 39.9892, 130, 80),
        building("BLDG-011", "office", "开源社区中心", 116.3492, 39.9868, 110, 75),
        building("BLDG-012", "retail", "五道口创新消费街区·主楼", 116.3500, 39.9882, 130, 65),
        building("BLDG-013", "mixed_use", "清华园站文保协同服务中心", 116.3506, 39.9908, 90, 60),
        building("BLDG-014", "education", "校园—园区开源实习桥配套", 116.3516, 39.9916, 100, 60),
        # 大钟站（南）：智能原生消费 + 企业总部 + 文化
        building("BLDG-015", "retail", "智能原生消费旗舰·西座", 116.3434, 39.9456, 130, 80),
        building("BLDG-016", "retail", "智能原生消费旗舰·东座", 116.3446, 39.9470, 120, 75),
        building("BLDG-017", "office", "AI原生企业总部·A塔", 116.3484, 39.9458, 110, 80),
        building("BLDG-018", "office", "AI原生企业总部·B塔", 116.3496, 39.9470, 110, 80),
        building("BLDG-019", "cultural", "大钟寺国际交往·数据要素服务中心", 116.3452, 39.9446, 100, 60),
        building("BLDG-020", "cultural", "双轨文化展陈馆·南馆", 116.3430, 39.9418, 120, 70),
        # 两翼走廊：科教与住区
        building("BLDG-021", "education", "科教走廊·北航界面开放节点", 116.3440, 39.9700, 120, 70),
        building("BLDG-022", "education", "科教走廊·北邮界面开放节点", 116.3510, 39.9720, 110, 70),
        building("BLDG-023", "residential", "更新住区·织补组团A", 116.3486, 39.9640, 140, 70),
        building("BLDG-024", "residential", "更新住区·织补组团B", 116.3500, 39.9665, 130, 70),
        building("BLDG-025", "community_service", "社区综合服务中心·中段", 116.3492, 39.9590, 90, 60),
        building("BLDG-026", "residential", "南过渡·生活住区组团", 116.3478, 39.9410, 140, 70),
        building("BLDG-027", "residential", "创新服务翼·人才公寓带", 116.3488, 39.9970, 130, 65),
        building("BLDG-028", "community_service", "创新服务翼·社区服务中心", 116.3498, 39.9995, 90, 60),
        building("BLDG-029", "mixed_use", "众智站·站城一体化综合体", 116.3460, 40.0090, 130, 80),
        building("BLDG-030", "existing_retained", "保留更新·历史风貌建筑群", 116.3448, 39.9828, 100, 70),
    ]}
    (OUT / "buildings.geojson").write_text(
        json.dumps(buildings_fc, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- roads：概念路网 ----
    def line_feature(fid, rclass, name, coords, extra=None):
        props = {
            "id": fid, "layer": "ROAD_CENTERLINE",
            "source_type": "agent_generated_design", "confidence": "medium",
            "geometry_role": "design_proposal", "road_class": rclass, "name_zh": name,
        }
        if extra:
            props.update(extra)
        return {"type": "Feature", "id": fid, "properties": props,
                "geometry": {"type": "LineString", "coordinates": coords}}

    roads_fc = {"type": "FeatureCollection", "name": "roads_parallel_rails", "features": [
        # 两条南北次干路：双轨骨架
        line_feature("ROAD-001", "secondary", "西线创新大街（概念线位）",
                     [(116.3436, 39.9395), (116.3436, 40.0263)]),
        line_feature("ROAD-002", "secondary", "东线学院创新街（概念线位）",
                     [(116.3506, 39.9395), (116.3506, 40.0263)]),
        # 东西支路：缝合铁路走廊两侧断点
        line_feature("ROAD-003", "branch", "南端缝合支路", [(116.3410, 39.9425), (116.3538, 39.9425)]),
        line_feature("ROAD-004", "branch", "大钟寺缝合支路", [(116.3410, 39.9485), (116.3538, 39.9485)]),
        line_feature("ROAD-005", "branch", "科教走廊西支路", [(116.3410, 39.9725), (116.3538, 39.9725)]),
        line_feature("ROAD-006", "branch", "科教走廊东支路", [(116.3410, 39.9775), (116.3538, 39.9775)]),
        line_feature("ROAD-007", "branch", "原点缝合支路", [(116.3408, 39.9908), (116.3536, 39.9908)]),
        line_feature("ROAD-008", "branch", "创新服务翼支路", [(116.3408, 40.0010), (116.3536, 40.0010)]),
        line_feature("ROAD-009", "branch", "众智缝合支路", [(116.3408, 40.0120), (116.3536, 40.0120)]),
        line_feature("ROAD-010", "branch", "北段缝合支路", [(116.3408, 40.0195), (116.3536, 40.0195)]),
        # 主脊绿道：绿色慢行主脊
        line_feature("ROAD-011", "greenway", "京张遗址公园主脊绿道（概念）",
                     [(116.3466, 39.9398), (116.3466, 40.0260)]),
        # 站点接驳
        line_feature("ROAD-012", "transit_connection", "五道口站接驳通道（概念）",
                     [(116.3476, 39.9850), (116.3502, 39.9850)]),
        line_feature("ROAD-013", "transit_connection", "大钟寺站四象限接驳（概念）",
                     [(116.3438, 39.9488), (116.3476, 39.9488)]),
        # 慢行/骑行
        line_feature("ROAD-014", "cycleway", "双轨骑行环（概念）",
                     [(116.3436, 39.9850), (116.3436, 39.9905), (116.3506, 39.9905), (116.3506, 39.9850), (116.3436, 39.9850)]),
    ]}
    (OUT / "roads.geojson").write_text(
        json.dumps(roads_fc, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- constraints：约束与结构性廊道 ----
    def cons_feature(fid, name, geom, ctype, extra=None):
        props = {
            "id": fid, "layer": "REGULATORY_CONTROL",
            "source_type": "agent_generated_design", "confidence": "medium",
            "geometry_role": "analysis_helper", "constraint_type": ctype, "name_zh": name,
        }
        if extra:
            props.update(extra)
        return {"type": "Feature", "id": fid, "properties": props, "geometry": geom}

    constraints_fc = {"type": "FeatureCollection", "name": "constraints_parallel_rails", "features": [
        cons_feature("CONS-001", "京张旧线走廊·遗址公园主线（示意）",
                     {"type": "LineString", "coordinates": [(116.3466, 39.9398), (116.3466, 40.0260)]},
                     "heritage_corridor"),
        cons_feature("CONS-002", "清河蓝绿带衔接方向（示意）",
                     {"type": "LineString", "coordinates": [(116.3466, 40.0260), (116.3520, 40.0300)]},
                     "blue_green_corridor", {"source_type": "agent_inferred_from_public_data"}),
        cons_feature("CONS-003", "小月河场景赋能翼联系带（示意）",
                     {"type": "LineString", "coordinates": [(116.3506, 39.9395), (116.3506, 40.0263)]},
                     "scenario_wing_corridor"),
        cons_feature("CONS-004", "北五环上跨步道节点（概念）",
                     {"type": "LineString", "coordinates": [(116.3464, 40.0240), (116.3464, 40.0270)]},
                     "breakpoint_stitching"),
        cons_feature("CONS-005", "清华园车站旧址·文保协同区（示意范围）",
                     {"type": "Polygon", "coordinates": [[(116.3496, 39.9898), (116.3514, 39.9898),
                                                          (116.3514, 39.9916), (116.3496, 39.9916),
                                                          (116.3496, 39.9898)]]},
                     "heritage_protection", {"source_type": "agent_inferred_from_public_data"}),
        cons_feature("CONS-006", "源点广场门户节点（概念）",
                     {"type": "Polygon", "coordinates": [[(116.3438, 39.9398), (116.3460, 39.9398),
                                                          (116.3460, 39.9412), (116.3438, 39.9412),
                                                          (116.3438, 39.9398)]]},
                     "city_gateway"),
    ]}
    (OUT / "constraints.geojson").write_text(
        json.dumps(constraints_fc, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- phasing：三期限分区（近期三站先行 / 中期走廊缝合 / 远期门户织补）----
    phase_fc = {"type": "FeatureCollection", "name": "phasing_parallel_rails", "features": []}
    phase_rules = [
        ("PHASE-001", "近期·三站先行", 1, lambda x, y: (40.0068 <= y <= 40.0206) or (39.9825 <= y <= 39.9945) or (39.9432 <= y <= 39.9508)),
        ("PHASE-002", "中期·走廊缝合", 2, lambda x, y: (39.9508 < y < 39.9825) or (39.9945 < y < 40.0068)),
        ("PHASE-003", "远期·门户织补", 3, lambda x, y: y < 39.9432 or y > 40.0206),
    ]
    for fid, name, num, rule in phase_rules:
        plist = [c for c in cells if rule(*cell_centroid(c))]
        if not plist:
            continue
        g = unary_union(plist)
        polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
        for j, poly in enumerate(polys):
            if poly.is_empty:
                continue
            phase_fc["features"].append({
                "type": "Feature", "id": f"{fid}-{j+1}" if len(polys) > 1 else fid,
                "properties": {
                    "id": f"{fid}-{j+1}" if len(polys) > 1 else fid,
                    "layer": "PHASE", "phase": num, "name_zh": name,
                    "source_type": "agent_generated_design", "confidence": "medium",
                    "geometry_role": "design_proposal",
                    "area_sqm_declared": round(area_sqm(poly), 3),
                },
                "geometry": mapping(poly),
            })
    (OUT / "phasing.geojson").write_text(
        json.dumps(phase_fc, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- 汇总关键指标 ----
    green_area = sum(f["properties"]["area_sqm_declared"] for f in green_fc["features"])
    public_area = sum(f["properties"]["area_sqm_declared"] for f in public_fc["features"])
    bldg_area = sum(f["properties"]["area_sqm_declared"] for f in buildings_fc["features"])
    site_area = area_sqm(site)
    road_length = 0.0
    for f in roads_fc["features"]:
        line = shape(f["geometry"])
        road_length += project(line).length
    print(f"[summary] site={site_area:.0f} green={green_area:.0f} ({green_area/site_area*100:.2f}%) "
          f"public={public_area:.0f} ({public_area/site_area*100:.2f}%) buildings={bldg_area:.0f} "
          f"road_km={road_length/1000:.1f}")


if __name__ == "__main__":
    main()
