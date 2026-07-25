# -*- coding: utf-8 -*-
"""Rebuild Lobby/TablePlay scenes with baked BG + script. Force editor to open Lobby."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(r"E:\DDZ\DDZ")
ASSETS = ROOT / "assets"
FIGMA = Path(r"E:\Figma")

UUID_LOBBY_VIEW = "7c3e1a20-1111-4b01-9c01-000000000001"
UUID_TABLE_VIEW = "7c3e1a20-1111-4b01-9c01-000000000002"
UUID_LOBBY_SCENE = "7c3e1a20-2222-4b01-9c01-000000000001"
UUID_TABLE_SCENE = "7c3e1a20-2222-4b01-9c01-000000000002"

SF_LOBBY_BG = "85e214c1-4d7e-4fa0-b961-4f323392fac6@f9941"
SF_TABLE_BG = "b30d3eb0-f99c-4129-853f-854a6d52d1a4@f9941"


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def make_scene(name: str, scene_uuid: str, script_uuid: str, bg_sf: str, bg_w: int, bg_h: int) -> list:
    """
    ids:
      0 SceneAsset
      1 Scene
      2 Canvas node
      3 Camera node
      4 Camera
      5 Canvas UITransform
      6 Canvas
      7 Widget
      8 BG node
      9 BG UITransform
      10 BG Sprite
      11 GameRoot
      12 GameRoot UITransform
      13 Script
      14 SceneGlobals
      15 Ambient … 20 Skin
    """
    return [
        {
            "__type__": "cc.SceneAsset",
            "_name": name,
            "_objFlags": 0,
            "__editorExtras__": {},
            "_native": "",
            "scene": {"__id__": 1},
        },
        {
            "__type__": "cc.Scene",
            "_name": name,
            "_objFlags": 0,
            "__editorExtras__": {},
            "_parent": None,
            "_children": [{"__id__": 2}],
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
            "_globals": {"__id__": 14},
            "_id": scene_uuid,
        },
        {
            "__type__": "cc.Node",
            "_name": "Canvas",
            "_objFlags": 0,
            "__editorExtras__": {},
            "_parent": {"__id__": 1},
            "_children": [{"__id__": 3}, {"__id__": 8}, {"__id__": 11}],
            "_active": True,
            "_components": [{"__id__": 5}, {"__id__": 6}, {"__id__": 7}],
            "_prefab": None,
            "_lpos": {"__type__": "cc.Vec3", "x": 960, "y": 540, "z": 0},
            "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
            "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
            "_mobility": 0,
            "_layer": 33554432,
            "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_id": f"{name}_canvas",
        },
        {
            "__type__": "cc.Node",
            "_name": "Camera",
            "_objFlags": 0,
            "__editorExtras__": {},
            "_parent": {"__id__": 2},
            "_children": [],
            "_active": True,
            "_components": [{"__id__": 4}],
            "_prefab": None,
            "_lpos": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 1000},
            "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
            "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
            "_mobility": 0,
            "_layer": 1073741824,
            "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_id": f"{name}_camera",
        },
        {
            "__type__": "cc.Camera",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": 3},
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
            "_postProcess": None,
            "_usePostProcess": False,
            "_cameraType": -1,
            "_trackingType": 0,
            "_id": f"{name}_camcomp",
        },
        {
            "__type__": "cc.UITransform",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": 2},
            "_enabled": True,
            "__prefab": None,
            "_contentSize": {"__type__": "cc.Size", "width": 1920, "height": 1080},
            "_anchorPoint": {"__type__": "cc.Vec2", "x": 0.5, "y": 0.5},
            "_id": f"{name}_cuit",
        },
        {
            "__type__": "cc.Canvas",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": 2},
            "_enabled": True,
            "__prefab": None,
            "_cameraComponent": {"__id__": 4},
            "_alignCanvasWithScreen": True,
            "_id": f"{name}_ccanvas",
        },
        {
            "__type__": "cc.Widget",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": 2},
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
            "_id": f"{name}_widget",
        },
        # ---- baked background (visible in editor before scripts run) ----
        {
            "__type__": "cc.Node",
            "_name": "BG",
            "_objFlags": 0,
            "__editorExtras__": {},
            "_parent": {"__id__": 2},
            "_children": [],
            "_active": True,
            "_components": [{"__id__": 9}, {"__id__": 10}],
            "_prefab": None,
            "_lpos": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
            "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
            "_mobility": 0,
            "_layer": 33554432,
            "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_id": f"{name}_bg",
        },
        {
            "__type__": "cc.UITransform",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": 8},
            "_enabled": True,
            "__prefab": None,
            "_contentSize": {"__type__": "cc.Size", "width": bg_w, "height": bg_h},
            "_anchorPoint": {"__type__": "cc.Vec2", "x": 0.5, "y": 0.5},
            "_id": f"{name}_bguit",
        },
        {
            "__type__": "cc.Sprite",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": 8},
            "_enabled": True,
            "__prefab": None,
            "_customMaterial": None,
            "_srcBlendFactor": 2,
            "_dstBlendFactor": 4,
            "_color": {"__type__": "cc.Color", "r": 255, "g": 255, "b": 255, "a": 255},
            "_spriteFrame": {
                "__uuid__": bg_sf,
                "__expectedType__": "cc.SpriteFrame",
            },
            "_type": 0,
            "_fillType": 0,
            "_sizeMode": 0,
            "_fillCenter": {"__type__": "cc.Vec2", "x": 0, "y": 0},
            "_fillStart": 0,
            "_fillRange": 0,
            "_isTrimmedMode": True,
            "_useGrayscale": False,
            "_atlas": None,
            "_id": f"{name}_bgsprite",
        },
        # ---- GameRoot + view script ----
        {
            "__type__": "cc.Node",
            "_name": "GameRoot",
            "_objFlags": 0,
            "__editorExtras__": {},
            "_parent": {"__id__": 2},
            "_children": [],
            "_active": True,
            "_components": [{"__id__": 12}, {"__id__": 13}],
            "_prefab": None,
            "_lpos": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
            "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
            "_mobility": 0,
            "_layer": 33554432,
            "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_id": f"{name}_gameroot",
        },
        {
            "__type__": "cc.UITransform",
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": 11},
            "_enabled": True,
            "__prefab": None,
            "_contentSize": {"__type__": "cc.Size", "width": 100, "height": 100},
            "_anchorPoint": {"__type__": "cc.Vec2", "x": 0.5, "y": 0.5},
            "_id": f"{name}_gruit",
        },
        {
            "__type__": script_uuid,
            "_name": "",
            "_objFlags": 0,
            "__editorExtras__": {},
            "node": {"__id__": 11},
            "_enabled": True,
            "__prefab": None,
            "_id": f"{name}_script",
        },
        {
            "__type__": "cc.SceneGlobals",
            "ambient": {"__id__": 15},
            "shadows": {"__id__": 16},
            "_skybox": {"__id__": 17},
            "fog": {"__id__": 18},
            "octree": {"__id__": 19},
            "skin": {"__id__": 20},
            "lightProbeInfo": {"__id__": 21},
            "postSettings": {"__id__": 22},
            "bakedWithStationaryMainLight": False,
            "bakedWithHighpLightmap": False,
        },
        {
            "__type__": "cc.AmbientInfo",
            "_skyColorHDR": {"__type__": "cc.Vec4", "x": 0, "y": 0, "z": 0, "w": 0.520833125},
            "_skyColor": {"__type__": "cc.Vec4", "x": 0, "y": 0, "z": 0, "w": 0.520833125},
            "_skyIllumHDR": 20000,
            "_skyIllum": 20000,
            "_groundAlbedoHDR": {"__type__": "cc.Vec4", "x": 0, "y": 0, "z": 0, "w": 0},
            "_groundAlbedo": {"__type__": "cc.Vec4", "x": 0, "y": 0, "z": 0, "w": 0},
            "_skyColorLDR": {"__type__": "cc.Vec4", "x": 0.2, "y": 0.5, "z": 0.8, "w": 1},
            "_skyIllumLDR": 20000,
            "_groundAlbedoLDR": {"__type__": "cc.Vec4", "x": 0.2, "y": 0.2, "z": 0.2, "w": 1},
        },
        {
            "__type__": "cc.ShadowsInfo",
            "_enabled": False,
            "_type": 0,
            "_normal": {"__type__": "cc.Vec3", "x": 0, "y": 1, "z": 0},
            "_distance": 0,
            "_shadowColor": {"__type__": "cc.Color", "r": 76, "g": 76, "b": 76, "a": 255},
            "_maxReceived": 4,
            "_size": {"__type__": "cc.Vec2", "x": 512, "y": 512},
        },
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
            "_editableMaterial": None,
            "_reflectionHDR": None,
            "_reflectionLDR": None,
            "_rotationAngle": 0,
        },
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
        },
        {
            "__type__": "cc.OctreeInfo",
            "_enabled": False,
            "_minPos": {"__type__": "cc.Vec3", "x": -1024, "y": -1024, "z": -1024},
            "_maxPos": {"__type__": "cc.Vec3", "x": 1024, "y": 1024, "z": 1024},
            "_depth": 8,
        },
        {
            "__type__": "cc.SkinInfo",
            "_enabled": False,
            "_blurRadius": 0.01,
            "_sssIntensity": 3,
        },
        {
            "__type__": "cc.LightProbeInfo",
            "_giScale": 1,
            "_giSamples": 1024,
            "_bounces": 2,
            "_reduceRinging": 0,
            "_showProbe": True,
            "_showWireframe": True,
            "_showConvex": False,
            "_data": None,
            "_lightProbeSphereVolume": 1,
        },
        {
            "__type__": "cc.PostSettingsInfo",
            "_toneMappingType": 0,
        },
    ]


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
    scenes = ASSETS / "scenes"
    lobby = make_scene("Lobby", UUID_LOBBY_SCENE, UUID_LOBBY_VIEW, SF_LOBBY_BG, 1920, 1080)
    table = make_scene("TablePlay", UUID_TABLE_SCENE, UUID_TABLE_VIEW, SF_TABLE_BG, 1920, 1080)

    for name, data, uid in [
        ("Lobby.scene", lobby, UUID_LOBBY_SCENE),
        ("TablePlay.scene", table, UUID_TABLE_SCENE),
    ]:
        p = scenes / name
        write_json(p, data)
        write_json(Path(str(p) + ".meta"), meta_scene(uid))
        print("wrote", p)

    # Also provide scene-2d.scene as alias of Lobby so mistaken open still works
    write_json(scenes / "scene-2d.scene", lobby)
    write_json(
        Path(str(scenes / "scene-2d.scene") + ".meta"),
        meta_scene("f221c3a3-72d1-421c-9b84-defcaa547120"),
    )
    # Keep scene asset internal id consistent for alias - update name inside copy
    alias = json.loads((scenes / "scene-2d.scene").read_text(encoding="utf-8"))
    alias[0]["_name"] = "scene-2d"
    alias[1]["_name"] = "Lobby"  # runtime scene name for nav still Lobby? better keep Lobby for loadScene
    alias[1]["_id"] = "f221c3a3-72d1-421c-9b84-defcaa547120"
    # Actually loadScene('Lobby') needs name Lobby - alias should also be named Lobby for logic,
    # but file is scene-2d for editor. Keep runtime _name as Lobby.
    alias[1]["_name"] = "Lobby"
    write_json(scenes / "scene-2d.scene", alias)
    print("wrote scene-2d.scene alias -> Lobby content")

    # Force editor current scene = Lobby
    scene_profile = ROOT / "profiles" / "v2" / "packages" / "scene.json"
    data = {}
    if scene_profile.exists():
        try:
            data = json.loads(scene_profile.read_text(encoding="utf-8"))
        except Exception:
            data = {}
    data["gizmos-infos"] = data.get("gizmos-infos") or {"is2D": True}
    data["gizmos-infos"]["is2D"] = True
    data["current-scene"] = "db://assets/scenes/Lobby.scene"
    write_json(scene_profile, data)

    ref = ROOT / "profiles" / "v2" / "packages" / "reference-image.json"
    write_json(
        ref,
        {
            "__version__": "1.0.0",
            "config": {
                "images": [],
                "sceneUUID": {},
                "scene": UUID_LOBBY_SCENE,
            },
        },
    )

    builder = ROOT / "profiles" / "v2" / "packages" / "builder.json"
    write_json(
        builder,
        {
            "__version__": "1.3.9",
            "common": {"startScene": UUID_LOBBY_SCENE},
            "log": {"level": 4},
        },
    )

    # Copy full artboards as fallback preview images
    preview = ASSETS / "resources" / "preview"
    preview.mkdir(parents=True, exist_ok=True)
    for src, dst in [
        (FIGMA / "figma" / "artboards" / "DDZ_Lobby_1920x1080.png", preview / "lobby_full.png"),
        (FIGMA / "figma" / "artboards" / "DDZ_Table_Play_1920x1080.png", preview / "table_full.png"),
    ]:
        if src.exists():
            shutil.copy2(src, dst)
            print("preview", dst.name)

    tip = ROOT / "docs" / "如何预览.md"
    tip.write_text(
        "\n".join(
            [
                "# 如何看到大厅内容",
                "",
                "1. 在 Creator 资源管理器打开 `assets/scenes/Lobby.scene`（双击）",
                "2. Hierarchy 应出现：Canvas → Camera / BG / GameRoot",
                "3. 再点上方 ▶ 预览",
                "",
                "不要预览空的未保存场景。若 Hierarchy 只有 Canvas、场景名是 scene-2d 且没有 BG，",
                "说明开错场景了——请双击 Lobby.scene。",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print("OK scenes fixed")


if __name__ == "__main__":
    main()
