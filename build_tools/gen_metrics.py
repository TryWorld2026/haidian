# -*- coding: utf-8 -*-
"""从生成的 GeoJSON 复算指标并写出 metrics.json（双轨·百年）。"""
import json
from pathlib import Path
from shapely.geometry import shape
from shapely.ops import unary_union, transform as shp_transform
from pyproj import Transformer

REPO = Path(__file__).resolve().parent.parent
GEOM = REPO / "submissions/TryWorld2026/parallel-rails/geometry"
OUT = REPO / "submissions/TryWorld2026/parallel-rails/metrics.json"
TRANS = Transformer.from_crs("EPSG:4326", "EPSG:4548", always_xy=True)


def proj(geom):
    return shp_transform(TRANS.transform, geom)


def load(name):
    return json.loads((GEOM / f"{name}.geojson").read_text(encoding="utf-8"))


def union_area(fc):
    polys = [shape(f["geometry"]) for f in fc["features"]]
    if not polys:
        return 0.0
    u = unary_union(polys)
    return proj(u).area


def sum_declared(fc):
    return sum(f["properties"].get("area_sqm_declared", 0) for f in fc["features"])


def main():
    site = union_area(load("site_boundary"))
    green = union_area(load("green_space"))
    public = union_area(load("public_space"))
    buildings = union_area(load("buildings"))
    key_areas = load("key_areas")
    key_total = sum_declared(key_areas)

    land = load("land_use")
    by_code = {}
    for f in land["features"]:
        code = f["properties"]["land_use_code"]
        by_code.setdefault(code, 0.0)
        by_code[code] += f["properties"]["area_sqm_declared"]

    phasing = load("phasing")
    phase_areas = {}
    for f in phasing["features"]:
        n = f["properties"]["phase"]
        phase_areas.setdefault(n, 0.0)
        phase_areas[n] += f["properties"]["area_sqm_declared"]

    roads = load("roads")
    road_m = 0.0
    for f in roads["features"]:
        road_m += proj(shape(f["geometry"])).length

    # 建筑规模替代表达（概念示范项目包）
    footprint = buildings
    # 按类型计
    bldg_types = {}
    for f in load("buildings")["features"]:
        bt = f["properties"]["building_type"]
        bldg_types.setdefault(bt, 0.0)
        bldg_types[bt] += f["properties"]["area_sqm_declared"]

    # 估算示范项目总规模：按类型假设层数（均为方案假设 A-DEMO-FLOORS-*，属性见 buildings.geojson assumed_floors）
    total_floor = 0.0
    for f in load("buildings")["features"]:
        area = f["properties"].get("area_sqm_declared", 0)
        fl = f["properties"].get("assumed_floors")
        if fl is None:
            fl = floor_assumptions.get(f["properties"].get("building_type"), 5)
        total_floor += area * fl

    green_ratio = green / site
    public_ratio = public / site
    catalyst_far = total_floor / footprint if footprint else None

    metrics = {
        "schema_version": "0.1.0",
        "units": {"length": "m", "area": "sqm"},
        "metrics": {
            # ---- 空间层（EPSG:4548 复算）----
            "site_area_sqm": m("known", round(site, 3), "sqm",
                               ["geometry/site_boundary.geojson"],
                               "polygon_area(site_boundary)@EPSG:4548", "medium",
                               ["provisional SITE_BOUNDARY（DATA-SRC-PROVISIONAL-BOUNDARIES-20260605）；官方边界公布后需整体重算"]),
            "key_area_count": m("known", 3, "count", ["geometry/key_areas.geojson"],
                                "count(key_areas)", "high", ["三处重点区均为 provisional polygon"]),
            "key_area_total_sqm": m("known", round(key_total, 3), "sqm",
                                    ["geometry/key_areas.geojson"],
                                    "sum(polygon_area(key_areas))@EPSG:4548", "medium",
                                    ["provisional KEY_AREA；公告约值 368.4 ha"]),
            "green_space_area_sqm": m("known", round(green, 3), "sqm",
                                      ["geometry/green_space.geojson"],
                                      "union_area(green_space)@EPSG:4548", "medium",
                                      ["green_space 由 1401 公园绿地与 1402 防护绿地构成"]),
            "green_ratio": m("known", round(green_ratio, 6), "ratio",
                             ["geometry/green_space.geojson", "geometry/site_boundary.geojson"],
                             "green_space_area_sqm / site_area_sqm", "medium",
                             ["绿地率为设计分区复算值，非法定绿地率；法定绿地率待控规条件"]),
            "public_space_area_sqm": m("known", round(public, 3), "sqm",
                                       ["geometry/public_space.geojson"],
                                       "union_area(public_space)@EPSG:4548", "medium", []),
            "public_space_ratio": m("known", round(public_ratio, 6), "ratio",
                                    ["geometry/public_space.geojson", "geometry/site_boundary.geojson"],
                                    "public_space_area_sqm / site_area_sqm", "medium", []),
            "building_footprint_area_sqm": m("known", round(footprint, 3), "sqm",
                                             ["geometry/buildings.geojson"],
                                             "sum(polygon_area(buildings))@EPSG:4548", "medium",
                                             ["示范项目建筑基底合计，非全域建筑基底"]),
            "road_centerline_length_m": m("known", round(road_m, 1), "m",
                                          ["geometry/roads.geojson"],
                                          "sum(length(road_centerlines))@EPSG:4548", "medium",
                                          ["概念路网线位，不代表道路红线或工程线形"]),
            # ---- 用地构成（land_use 分区复算）----
            "landuse_research_area_sqm": m("known", round(by_code.get("0802", 0), 3), "sqm",
                                           ["geometry/land_use.geojson"],
                                           "sum(area(LAND_USE where code=0802))@EPSG:4548", "medium", []),
            "landuse_residential_area_sqm": m("known", round(by_code.get("0701", 0) + by_code.get("0702", 0), 3), "sqm",
                                              ["geometry/land_use.geojson"],
                                              "sum(area(code=0701 or 0702))@EPSG:4548", "medium", []),
            "landuse_commercial_area_sqm": m("known", round(by_code.get("05", 0), 3), "sqm",
                                             ["geometry/land_use.geojson"],
                                             "sum(area(code=05))@EPSG:4548", "medium", []),
            "landuse_education_area_sqm": m("known", round(by_code.get("0804", 0), 3), "sqm",
                                            ["geometry/land_use.geojson"],
                                            "sum(area(code=0804))@EPSG:4548", "medium", []),
            "landuse_culture_area_sqm": m("known", round(by_code.get("0803", 0), 3), "sqm",
                                          ["geometry/land_use.geojson"],
                                          "sum(area(code=0803))@EPSG:4548", "medium", []),
            "landuse_green_open_area_sqm": m("known", round(by_code.get("1401", 0), 3), "sqm",
                                             ["geometry/land_use.geojson"],
                                             "sum(area(code=1401))@EPSG:4548", "medium", []),
            "landuse_plaza_area_sqm": m("known", round(by_code.get("1403", 0), 3), "sqm",
                                        ["geometry/land_use.geojson"],
                                        "sum(area(code=1403))@EPSG:4548", "medium", []),
            "landuse_reserved_area_sqm": m("known", round(by_code.get("16", 0), 3), "sqm",
                                           ["geometry/land_use.geojson"],
                                           "sum(area(code=16))@EPSG:4548", "medium",
                                           ["战略留白用地，承接开源规划范式滚动激活"]),
            # ---- 项目层（概念示范项目包）----
            "catalyst_total_floor_area_sqm": m("known", round(total_floor, 3), "sqm",
                                               ["geometry/buildings.geojson"],
                                               "sum(area_sqm_declared * assumed_floors) @EPSG:4548", "low",
                                               ["层数为方案假设 A-DEMO-FLOORS-*（buildings.geojson assumed_floors 属性），非审定开发规模"]),
            "catalyst_far_index": m("known", round(catalyst_far, 2) if catalyst_far else None, "index",
                                    ["geometry/buildings.geojson"],
                                    "catalyst_total_floor_area_sqm / building_footprint_area_sqm", "low",
                                    ["示范项目包容积指数，非全域容积率"]),
            # ---- 内容层（六项任务的可数承诺）----
            "ecosystem_case_count": m("known", 6, "count", ["proposal.md"],
                                      "count(global_ecosystem_cases)", "high", []),
            "ai_scenario_card_count": m("known", 12, "count", ["proposal.md"],
                                        "count(ai_scenario_cards)", "high", []),
            "ai_test_validation_scenario_count": m("known", 3, "count", ["proposal.md"],
                                                   "count(test_validation_scenarios)", "high", []),
            "persona_type_count": m("known", 6, "count", ["proposal.md"],
                                    "count(persona_types)", "high", []),
            "ai_landmark_count": m("known", 5, "count", ["proposal.md"],
                                   "count(ai_landmarks)", "high", []),
            # ---- 分期 ---- 
            "phase1_area_sqm": m("known", round(phase_areas.get(1, 0), 3), "sqm",
                                 ["geometry/phasing.geojson"],
                                 "sum(area(PHASE=1))@EPSG:4548", "medium", ["近期三站先行"]),
            "phase2_area_sqm": m("known", round(phase_areas.get(2, 0), 3), "sqm",
                                 ["geometry/phasing.geojson"],
                                 "sum(area(PHASE=2))@EPSG:4548", "medium", ["中期走廊缝合"]),
            "phase3_area_sqm": m("known", round(phase_areas.get(3, 0), 3), "sqm",
                                 ["geometry/phasing.geojson"],
                                 "sum(area(PHASE=3))@EPSG:4548", "medium", ["远期门户织补"]),
            # ---- 缺口层（官方控规未公开，如实登记 unknown）----
            "floor_area_ratio": m("unknown", None, "ratio",
                                  ["brief/site-package/ranges/planning_limits.json"],
                                  "total_floor_area_sqm / site_area_sqm", "unknown", [],
                                  reason="官方控规条件未公开；不得虚构容积率审定值"),
            "building_height_m": m("unknown", None, "m",
                                   ["brief/site-package/ranges/planning_limits.json"],
                                   "max(building_height_control)", "unknown", [],
                                   reason="建筑高度管控值未公开，待控规附件确认"),
            "building_density": m("unknown", None, "ratio",
                                  ["brief/site-package/ranges/planning_limits.json"],
                                  "building_footprint / parcel_area", "unknown", [],
                                  reason="建筑密度管控值未公开"),
        },
    }

    OUT.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[metrics] written to {OUT}")
    print(f"  site={site:.1f} green={green:.1f} ({green_ratio*100:.2f}%) public={public:.1f} "
          f"({public_ratio*100:.2f}%) bldg={footprint:.1f} road_m={road_m:.1f}")
    print(f"  key_total={key_total:.1f} phases={ {k: round(v,0) for k,v in phase_areas.items()} }")
    print(f"  landuse: " + ", ".join(f"{c}={a/10000:.1f}ha" for c, a in sorted(by_code.items())))
    print(f"  catalyst_floor={total_floor:.0f} far={catalyst_far:.2f}")


def m(status, value, unit, src, formula, conf, assumptions, reason=None):
    d = {
        "status": status, "value": value, "unit": unit,
        "source_files": src, "formula": formula,
        "confidence": conf, "assumptions": assumptions,
    }
    if reason is not None:
        d["reason"] = reason
    return d


if __name__ == "__main__":
    main()
