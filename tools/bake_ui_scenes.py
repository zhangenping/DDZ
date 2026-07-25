# -*- coding: utf-8 -*-
"""Bake all lobby/table widgets into scenes as Sprite nodes + rebind scripts with fresh UUIDs."""
from __future__ import annotations

import json
import uuid
from pathlib import Path

ROOT = Path(r"E:\DDZ\DDZ")
ASSETS = ROOT / "assets"
RES = ASSETS / "resources"

# Fresh valid random UUIDs (avoid 000… compression issues)
UUID_LOBBY_VIEW = "a8f3c2d1-4e5b-4a6c-9d0e-1f2a3b4c5d6e"
UUID_TABLE_VIEW = "b9e4d3c2-5f6a-4b7d-8e1f-2a3b4c5d6e7f"
UUID_ADAPT = "c0f5e4d3-6a7b-4c8e-9f2a-3b4c5d6e7f80"
UUID_LOBBY_SCENE = "7c3e1a20-2222-4b01-9c01-000000000001"
UUID_TABLE_SCENE = "7c3e1a20-2222-4b01-9c01-000000000002"


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:16]}"


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def sprite_frame_uuid(png: Path) -> str | None:
    meta = Path(str(png) + ".meta")
    if not meta.exists():
        return None
    m = json.loads(meta.read_text(encoding="utf-8"))
    for v in m.get("subMetas", {}).values():
        if v.get("importer") == "sprite-frame":
            return v["uuid"]
    return None


def svg_to_cocos(sx, sy, w, h, dw=1920, dh=1080):
    return sx + w * 0.5 - dw * 0.5, dh * 0.5 - (sy + h * 0.5)


def make_scene(name: str, scene_uuid: str, script_uuid: str, widgets: list, tex_dir: Path) -> list:
    """Build full scene array with baked sprites + GameRoot script."""
    objs: list = []

    def add(obj) -> int:
        objs.append(obj)
        return len(objs) - 1

    # placeholders filled later
    id_asset = add(
        {
            "__type__": "cc.SceneAsset",
            "_name": name,
            "_objFlags": 0,
            "__editorExtras__": {},
            "_native": "",
            "scene": {"__id__": 1},
        }
    )
    id_scene = add(
        {
            "__type__": "cc.Scene",
            "_name": name,
            "_objFlags": 0,
            "__editorExtras__": {},
            "_parent": None,
            "_children": [],  # fill
            "_active": True,
            "_components": [],
            "_prefab": None,
            "_lpos": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
            "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
            "_mobility": 0,
            "_layer": 1073741824,
            "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "autoReleaseAssets": False,
            "_globals": None,  # fill
            "_id": scene_uuid,
        }
    )

    id_canvas = add(
        {
            "__type__": "cc.Node",
            "_name": "Canvas",
            "_objFlags": 0,
            "__editorExtras__": {},
            "_parent": {"__id__": id_scene},
            "_children": [],  # fill
            "_active": True,
            "_components": [],  # fill
            "_prefab": None,
            "_lpos": {"__type__": "cc.Vec3", "x": 960, "y": 540, "z": 0},
            "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
            "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
            "_mobility": 0,
            "_layer": 33554432,
            "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_id": new_id(f"{name}_canvas"),
        }
    )
    objs[id_scene]["_children"] = [{"__id__": id_canvas}]

    id_cam_node = add(
        {
            "__type__": "cc.Node",
            "_name": "Camera",
            "_objFlags": 0,
            "__editorExtras__": {},
            "_parent": {"__id__": id_canvas},
            "_children": [],
            "_active": True,
            "_components": [],
            "_prefab": None,
            "_lpos": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 1000},
            "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
            "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
            "_mobility": 0,
            "_layer": 1073741824,
            "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_id": new_id(f"{name}_cam"),
        }
    )
    id_cam = add(
        {
            "__type__": "cc.Camera",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": id_cam_node},
            "_enabled": True,
            "__prefab": None,
            "_projection": 0,
            "_priority": 0,
            "_fov": 45,
            "_fovAxis": 0,
            "_orthoHeight": 540,
            "_near": 1,
            "_far": 2000,
            "_color": {"__type__": "cc.Color", "r": 0, "g": 0, "b": 0, "a": 255},
            "_depth": 1,
            "_stencil": 0,
            "_clearFlags": 7,
            "_rect": {"__type__": "cc.Rect", "x": 0, "y": 0, "width": 1, "height": 1},
            "_aperture": 19,
            "_shutter": 7,
            "_iso": 0,
            "_screenScale": 1,
            "_visibility": 1108344832,
            "_targetTexture": None,
            "_id": new_id(f"{name}_camc"),
        }
    )
    objs[id_cam_node]["_components"] = [{"__id__": id_cam}]

    id_cuit = add(
        {
            "__type__": "cc.UITransform",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": id_canvas},
            "_enabled": True,
            "__prefab": None,
            "_contentSize": {"__type__": "cc.Size", "width": 1920, "height": 1080},
            "_anchorPoint": {"__type__": "cc.Vec2", "x": 0.5, "y": 0.5},
            "_id": new_id(f"{name}_cuit"),
        }
    )
    id_ccanvas = add(
        {
            "__type__": "cc.Canvas",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": id_canvas},
            "_enabled": True,
            "__prefab": None,
            "_cameraComponent": {"__id__": id_cam},
            "_alignCanvasWithScreen": True,
            "_id": new_id(f"{name}_cc"),
        }
    )
    id_widget = add(
        {
            "__type__": "cc.Widget",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": id_canvas},
            "_enabled": True,
            "__prefab": None,
            "_alignFlags": 45,
            "_target": None,
            "_left": 0,
            "_right": 0,
            "_top": 0,
            "_bottom": 0,
            "_horizontalCenter": 0,
            "_verticalCenter": 0,
            "_isAbsLeft": True,
            "_isAbsRight": True,
            "_isAbsTop": True,
            "_isAbsBottom": True,
            "_isAbsHorizontalCenter": True,
            "_isAbsVerticalCenter": True,
            "_originalWidth": 1920,
            "_originalHeight": 1080,
            "_alignMode": 2,
            "_lockFlags": 0,
            "_id": new_id(f"{name}_w"),
        }
    )
    objs[id_canvas]["_components"] = [
        {"__id__": id_cuit},
        {"__id__": id_ccanvas},
        {"__id__": id_widget},
    ]

    canvas_children = [{"__id__": id_cam_node}]
    missing = []
    for w in widgets:
        sf = sprite_frame_uuid(tex_dir / f"{w['name']}.png")
        if not sf:
            missing.append(w["name"])
            continue
        cx, cy = svg_to_cocos(w["x"], w["y"], w["w"], w["h"])
        id_node = add(
            {
                "__type__": "cc.Node",
                "_name": w["name"],
                "_objFlags": 0,
                "__editorExtras__": {},
                "_parent": {"__id__": id_canvas},
                "_children": [],
                "_active": True,
                "_components": [],
                "_prefab": None,
                "_lpos": {"__type__": "cc.Vec3", "x": cx, "y": cy, "z": 0},
                "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
                "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
                "_mobility": 0,
                "_layer": 33554432,
                "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
                "_id": new_id(w["name"]),
            }
        )
        id_uit = add(
            {
                "__type__": "cc.UITransform",
                "_name": "",
                "_objFlags": 0,
                "__editorExtras__": {},
                "node": {"__id__": id_node},
                "_enabled": True,
                "__prefab": None,
                "_contentSize": {"__type__": "cc.Size", "width": w["w"], "height": w["h"]},
                "_anchorPoint": {"__type__": "cc.Vec2", "x": 0.5, "y": 0.5},
                "_id": new_id(w["name"] + "_uit"),
            }
        )
        id_sp = add(
            {
                "__type__": "cc.Sprite",
                "_name": "",
                "_objFlags": 0,
                "__editorExtras__": {},
                "node": {"__id__": id_node},
                "_enabled": True,
                "__prefab": None,
                "_customMaterial": None,
                "_srcBlendFactor": 2,
                "_dstBlendFactor": 4,
                "_color": {"__type__": "cc.Color", "r": 255, "g": 255, "b": 255, "a": 255},
                "_spriteFrame": {"__uuid__": sf, "__expectedType__": "cc.SpriteFrame"},
                "_type": 0,
                "_fillType": 0,
                # CUSTOM + untrimmed = exact SVG pixel box, no trim-stretch
                "_sizeMode": 0,
                "_fillCenter": {"__type__": "cc.Vec2", "x": 0, "y": 0},
                "_fillStart": 0,
                "_fillRange": 0,
                "_isTrimmedMode": False,
                "_useGrayscale": False,
                "_atlas": None,
                "_id": new_id(w["name"] + "_sp"),
            }
        )
        comps = [{"__id__": id_uit}, {"__id__": id_sp}]
        # clickable modes / buttons get Button
        clickable = {
            "lobby_mode_classic",
            "lobby_mode_happy",
            "lobby_mode_lai",
            "lobby_mode_flash",
            "lobby_btn_menu",
            "hud_btn_close",
            "hud_btn_chat",
            "btn_hint",
            "btn_pass",
            "btn_play",
            "dock_menu",
            "dock_undo",
            "dock_play",
            "dock_ff",
            "dock_setting",
        }
        if w["name"] in clickable:
            id_btn = add(
                {
                    "__type__": "cc.Button",
                    "_name": "",
                    "_objFlags": 0,
                    "__editorExtras__": {},
                    "node": {"__id__": id_node},
                    "_enabled": True,
                    "__prefab": None,
                    "clickEvents": [],
                    "_interactable": True,
                    "_transition": 0,
                    "_normalColor": {"__type__": "cc.Color", "r": 255, "g": 255, "b": 255, "a": 255},
                    "_hoverColor": {"__type__": "cc.Color", "r": 255, "g": 255, "b": 255, "a": 255},
                    "_pressedColor": {"__type__": "cc.Color", "r": 211, "g": 211, "b": 211, "a": 255},
                    "_disabledColor": {"__type__": "cc.Color", "r": 124, "g": 124, "b": 124, "a": 255},
                    "_normalSprite": None,
                    "_hoverSprite": None,
                    "_pressedSprite": None,
                    "_disabledSprite": None,
                    "_duration": 0.1,
                    "_zoomScale": 1.05,
                    "_target": {"__id__": id_node},
                    "_id": new_id(w["name"] + "_btn"),
                }
            )
            comps.append({"__id__": id_btn})
        objs[id_node]["_components"] = comps
        canvas_children.append({"__id__": id_node})

    # GameRoot + script
    id_gr = add(
        {
            "__type__": "cc.Node",
            "_name": "GameRoot",
            "_objFlags": 0,
            "__editorExtras__": {},
            "_parent": {"__id__": id_canvas},
            "_children": [],
            "_active": True,
            "_components": [],
            "_prefab": None,
            "_lpos": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
            "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
            "_mobility": 0,
            "_layer": 33554432,
            "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_id": new_id(f"{name}_gr"),
        }
    )
    id_gr_uit = add(
        {
            "__type__": "cc.UITransform",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": id_gr},
            "_enabled": True,
            "__prefab": None,
            "_contentSize": {"__type__": "cc.Size", "width": 100, "height": 100},
            "_anchorPoint": {"__type__": "cc.Vec2", "x": 0.5, "y": 0.5},
            "_id": new_id(f"{name}_gruit"),
        }
    )
    id_adapt = add(
        {
            "__type__": UUID_ADAPT,
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": id_gr},
            "_enabled": True,
            "__prefab": None,
            "_id": new_id(f"{name}_adapt"),
        }
    )
    id_script = add(
        {
            "__type__": script_uuid,
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": id_gr},
            "_enabled": True,
            "__prefab": None,
            "_id": new_id(f"{name}_script"),
        }
    )
    objs[id_gr]["_components"] = [
        {"__id__": id_gr_uit},
        {"__id__": id_adapt},
        {"__id__": id_script},
    ]
    canvas_children.append({"__id__": id_gr})
    objs[id_canvas]["_children"] = canvas_children

    # globals
    id_ambient = add(
        {
            "__type__": "cc.AmbientInfo",
            "_skyColorHDR": {"__type__": "cc.Vec4", "x": 0, "y": 0, "z": 0, "w": 0.52},
            "_skyColor": {"__type__": "cc.Vec4", "x": 0, "y": 0, "z": 0, "w": 0.52},
            "_skyIllumHDR": 20000,
            "_skyIllum": 20000,
            "_groundAlbedoHDR": {"__type__": "cc.Vec4", "x": 0, "y": 0, "z": 0, "w": 0},
            "_groundAlbedo": {"__type__": "cc.Vec4", "x": 0, "y": 0, "z": 0, "w": 0},
            "_skyColorLDR": {"__type__": "cc.Vec4", "x": 0.2, "y": 0.5, "z": 0.8, "w": 1},
            "_skyIllumLDR": 20000,
            "_groundAlbedoLDR": {"__type__": "cc.Vec4", "x": 0.2, "y": 0.2, "z": 0.2, "w": 1},
        }
    )
    id_shadows = add(
        {
            "__type__": "cc.ShadowsInfo",
            "_enabled": False,
            "_type": 0,
            "_normal": {"__type__": "cc.Vec3", "x": 0, "y": 1, "z": 0},
            "_distance": 0,
            "_shadowColor": {"__type__": "cc.Color", "r": 76, "g": 76, "b": 76, "a": 255},
            "_maxReceived": 4,
            "_size": {"__type__": "cc.Vec2", "x": 512, "y": 512},
        }
    )
    id_sky = add(
        {
            "__type__": "cc.SkyboxInfo",
            "_envLightingType": 0,
            "_envmapHDR": None,
            "_envmap": None,
            "_envmapLDR": None,
            "_diffuseMapHDR": None,
            "_diffuseMapLDR": None,
            "_enabled": False,
            "_useHDR": True,
        }
    )
    id_fog = add(
        {
            "__type__": "cc.FogInfo",
            "_type": 0,
            "_fogColor": {"__type__": "cc.Color", "r": 200, "g": 200, "b": 200, "a": 255},
            "_enabled": False,
            "_fogDensity": 0.3,
            "_fogStart": 0.5,
            "_fogEnd": 300,
            "_fogAtten": 5,
            "_fogTop": 1.5,
            "_fogRange": 1.2,
            "_accurate": False,
        }
    )
    id_octree = add(
        {
            "__type__": "cc.OctreeInfo",
            "_enabled": False,
            "_minPos": {"__type__": "cc.Vec3", "x": -1024, "y": -1024, "z": -1024},
            "_maxPos": {"__type__": "cc.Vec3", "x": 1024, "y": 1024, "z": 1024},
            "_depth": 8,
        }
    )
    id_skin = add({"__type__": "cc.SkinInfo", "_enabled": False})
    id_globals = add(
        {
            "__type__": "cc.SceneGlobals",
            "ambient": {"__id__": id_ambient},
            "shadows": {"__id__": id_shadows},
            "_skybox": {"__id__": id_sky},
            "fog": {"__id__": id_fog},
            "octree": {"__id__": id_octree},
            "skin": {"__id__": id_skin},
        }
    )
    objs[id_scene]["_globals"] = {"__id__": id_globals}

    print(f"{name}: baked {len(widgets) - len(missing)}/{len(widgets)} widgets, missing={missing}")
    return objs


def meta_ts(uid: str) -> dict:
    return {
        "ver": "4.0.24",
        "importer": "typescript",
        "imported": True,
        "uuid": uid,
        "files": [],
        "subMetas": {},
        "userData": {},
    }


def meta_scene(uid: str) -> dict:
    return {
        "ver": "1.1.50",
        "importer": "scene",
        "imported": True,
        "uuid": uid,
        "files": [".json"],
        "subMetas": {},
        "userData": {},
    }


def main():
    lobby_widgets = json.loads((RES / "layout" / "lobby_widgets.json").read_text(encoding="utf-8"))
    table_widgets = json.loads((RES / "layout" / "table_play_widgets.json").read_text(encoding="utf-8"))

    # update script metas to fresh UUIDs
    write_json(ASSETS / "scripts" / "lobby" / "LobbyView.ts.meta", meta_ts(UUID_LOBBY_VIEW))
    write_json(ASSETS / "scripts" / "table" / "TablePlayView.ts.meta", meta_ts(UUID_TABLE_VIEW))
    write_json(ASSETS / "scripts" / "core" / "AdaptDesign.ts.meta", meta_ts(UUID_ADAPT))

    lobby = make_scene("Lobby", UUID_LOBBY_SCENE, UUID_LOBBY_VIEW, lobby_widgets, RES / "lobby")
    table = make_scene("TablePlay", UUID_TABLE_SCENE, UUID_TABLE_VIEW, table_widgets, RES / "table")

    scenes = ASSETS / "scenes"
    write_json(scenes / "Lobby.scene", lobby)
    write_json(Path(str(scenes / "Lobby.scene") + ".meta"), meta_scene(UUID_LOBBY_SCENE))
    write_json(scenes / "TablePlay.scene", table)
    write_json(Path(str(scenes / "TablePlay.scene") + ".meta"), meta_scene(UUID_TABLE_SCENE))

    # scene-2d alias = lobby content (keep editor UUID if used)
    alias = json.loads(json.dumps(lobby))
    alias[0]["_name"] = "scene-2d"
    alias[1]["_name"] = "Lobby"
    alias[1]["_id"] = "f221c3a3-72d1-421c-9b84-defcaa547120"
    write_json(scenes / "scene-2d.scene", alias)
    write_json(
        Path(str(scenes / "scene-2d.scene") + ".meta"),
        meta_scene("f221c3a3-72d1-421c-9b84-defcaa547120"),
    )
    print("OK baked scenes")


if __name__ == "__main__":
    main()
