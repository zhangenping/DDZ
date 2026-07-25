# -*- coding: utf-8 -*-
"""Phase A: copy UI assets + generate metas/scenes for Cocos Creator 3.8.8."""
from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path

ROOT = Path(r"E:\DDZ\DDZ")
FIGMA = Path(r"E:\Figma")
ASSETS = ROOT / "assets"
RES = ASSETS / "resources"
SCENES = ASSETS / "scenes"
SCRIPTS = ASSETS / "scripts"

# Stable UUIDs (do not change once project opened)
UUID = {
    "LobbyView": "7c3e1a20-1111-4b01-9c01-000000000001",
    "TablePlayView": "7c3e1a20-1111-4b01-9c01-000000000002",
    "LobbyScene": "7c3e1a20-2222-4b01-9c01-000000000001",
    "TablePlayScene": "7c3e1a20-2222-4b01-9c01-000000000002",
    "dir_assets": "7c3e1a20-3333-4b01-9c01-000000000001",
    "dir_scenes": "7c3e1a20-3333-4b01-9c01-000000000002",
    "dir_scripts": "7c3e1a20-3333-4b01-9c01-000000000003",
    "dir_resources": "7c3e1a20-3333-4b01-9c01-000000000004",
    "dir_lobby_tex": "7c3e1a20-3333-4b01-9c01-000000000005",
    "dir_table_tex": "7c3e1a20-3333-4b01-9c01-000000000006",
    "dir_layout": "7c3e1a20-3333-4b01-9c01-000000000007",
    "dir_core": "7c3e1a20-3333-4b01-9c01-000000000008",
    "dir_lobby_s": "7c3e1a20-3333-4b01-9c01-000000000009",
    "dir_table_s": "7c3e1a20-3333-4b01-9c01-00000000000a",
    "dir_ui_s": "7c3e1a20-3333-4b01-9c01-00000000000b",
    "ts_Constants": "7c3e1a20-4444-4b01-9c01-000000000001",
    "ts_Coord": "7c3e1a20-4444-4b01-9c01-000000000002",
    "ts_SceneNav": "7c3e1a20-4444-4b01-9c01-000000000003",
    "ts_Toast": "7c3e1a20-4444-4b01-9c01-000000000004",
    "ts_LayoutBuilder": "7c3e1a20-4444-4b01-9c01-000000000005",
}


def new_uuid() -> str:
    return str(uuid.uuid4())


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def meta_dir(uid: str) -> dict:
    return {
        "ver": "1.2.0",
        "importer": "directory",
        "imported": true_bool(),
        "uuid": uid,
        "files": [],
        "subMetas": {},
        "userData": {},
    }


def true_bool():
    return True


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


def meta_json(uid: str) -> dict:
    return {
        "ver": "1.0.1",
        "importer": "json",
        "imported": True,
        "uuid": uid,
        "files": [".json"],
        "subMetas": {},
        "userData": {},
    }


def meta_image(uid: str, w: int, h: int) -> dict:
    sf = f"{uid}@f9941"
    return {
        "ver": "1.0.27",
        "importer": "image",
        "imported": True,
        "uuid": uid,
        "files": [".json", ".png"],
        "subMetas": {
            "f9941": {
                "importer": "sprite-frame",
                "uuid": sf,
                "displayName": "",
                "id": "f9941",
                "name": "spriteFrame",
                "userData": {
                    "trimType": "auto",
                    "trimThreshold": 1,
                    "rotated": False,
                    "offsetX": 0,
                    "offsetY": 0,
                    "trimX": 0,
                    "trimY": 0,
                    "width": w,
                    "height": h,
                    "rawWidth": w,
                    "rawHeight": h,
                    "borderTop": 0,
                    "borderBottom": 0,
                    "borderLeft": 0,
                    "borderRight": 0,
                    "packable": True,
                    "pixelsToUnit": 100,
                    "pivotX": 0.5,
                    "pivotY": 0.5,
                    "meshType": 0,
                },
                "ver": "1.0.22",
                "imported": True,
                "files": [".json"],
                "subMetas": {},
            }
        },
        "userData": {
            "type": "sprite-frame",
            "hasAlpha": True,
            "fixType": "raw",
            "redirect": sf,
        },
    }


def copy_pngs(src: Path, dst: Path) -> int:
    dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for p in sorted(src.glob("*.png")):
        target = dst / p.name
        shutil.copy2(p, target)
        # meta generated with unique uuid; size from pillow if available
        try:
            from PIL import Image

            im = Image.open(p)
            w, h = im.size
        except Exception:
            w, h = 100, 100
        write_json(Path(str(target) + ".meta"), meta_image(new_uuid(), w, h))
        n += 1
    return n


def make_scene(name: str, scene_uuid: str, script_uuid: str) -> list:
    """Minimal 2D Canvas scene 1920×1080 + GameRoot script."""
    # ids:
    # 0 SceneAsset, 1 Scene, 2 Canvas, 3 CameraNode, 4 Camera,
    # 5 UITransform, 6 CanvasComp, 7 Widget,
    # 8 GameRoot, 9 GameRoot UIT, 10 Script,
    # 11 SceneGlobals, 12 Ambient, 13 Shadows, 14 Skybox, 15 Fog, 16 Octree, 17 Skin
    return [
        {
            "__type__": "cc.SceneAsset",
            "_name": name,
            "_objFlags": 0,
            "_native": "",
            "scene": {"__id__": 1},
        },
        {
            "__type__": "cc.Scene",
            "_name": name,
            "_objFlags": 0,
            "_parent": None,
            "_children": [{"__id__": 2}],
            "_active": True,
            "_components": [],
            "_prefab": None,
            "autoReleaseAssets": False,
            "_globals": {"__id__": 11},
            "_id": scene_uuid,
        },
        {
            "__type__": "cc.Node",
            "_name": "Canvas",
            "_objFlags": 0,
            "_parent": {"__id__": 1},
            "_children": [{"__id__": 3}, {"__id__": 8}],
            "_active": True,
            "_components": [{"__id__": 5}, {"__id__": 6}, {"__id__": 7}],
            "_prefab": None,
            "_lpos": {"__type__": "cc.Vec3", "x": 960, "y": 540, "z": 0},
            "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
            "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
            "_layer": 33554432,
            "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_id": f"{name}-canvas",
        },
        {
            "__type__": "cc.Node",
            "_name": "Camera",
            "_objFlags": 0,
            "_parent": {"__id__": 2},
            "_children": [],
            "_active": True,
            "_components": [{"__id__": 4}],
            "_prefab": None,
            "_lpos": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 1000},
            "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
            "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
            "_layer": 1073741824,
            "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_id": f"{name}-camera",
        },
        {
            "__type__": "cc.Camera",
            "_name": "",
            "_objFlags": 0,
            "node": {"__id__": 3},
            "_enabled": True,
            "__prefab": None,
            "_projection": 0,
            "_priority": 0,
            "_fov": 45,
            "_fovAxis": 0,
            "_orthoHeight": 540,
            "_near": 0,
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
            "_id": f"{name}-camcomp",
        },
        {
            "__type__": "cc.UITransform",
            "_name": "",
            "_objFlags": 0,
            "node": {"__id__": 2},
            "_enabled": True,
            "__prefab": None,
            "_contentSize": {"__type__": "cc.Size", "width": 1920, "height": 1080},
            "_anchorPoint": {"__type__": "cc.Vec2", "x": 0.5, "y": 0.5},
            "_id": f"{name}-cuit",
        },
        {
            "__type__": "cc.Canvas",
            "_name": "",
            "_objFlags": 0,
            "node": {"__id__": 2},
            "_enabled": True,
            "__prefab": None,
            "_cameraComponent": {"__id__": 4},
            "_alignCanvasWithScreen": True,
            "_id": f"{name}-ccanvas",
        },
        {
            "__type__": "cc.Widget",
            "_name": "",
            "_objFlags": 0,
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
            "_id": f"{name}-widget",
        },
        {
            "__type__": "cc.Node",
            "_name": "GameRoot",
            "_objFlags": 0,
            "_parent": {"__id__": 2},
            "_children": [],
            "_active": True,
            "_components": [{"__id__": 9}, {"__id__": 10}],
            "_prefab": None,
            "_lpos": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_lrot": {"__type__": "cc.Quat", "x": 0, "y": 0, "z": 0, "w": 1},
            "_lscale": {"__type__": "cc.Vec3", "x": 1, "y": 1, "z": 1},
            "_layer": 33554432,
            "_euler": {"__type__": "cc.Vec3", "x": 0, "y": 0, "z": 0},
            "_id": f"{name}-gameroot",
        },
        {
            "__type__": "cc.UITransform",
            "_name": "",
            "_objFlags": 0,
            "node": {"__id__": 8},
            "_enabled": True,
            "__prefab": None,
            "_contentSize": {"__type__": "cc.Size", "width": 100, "height": 100},
            "_anchorPoint": {"__type__": "cc.Vec2", "x": 0.5, "y": 0.5},
            "_id": f"{name}-gruit",
        },
        {
            "__type__": script_uuid,
            "_name": "",
            "_objFlags": 0,
            "node": {"__id__": 8},
            "_enabled": True,
            "__prefab": None,
            "_id": f"{name}-script",
        },
        {
            "__type__": "cc.SceneGlobals",
            "ambient": {"__id__": 12},
            "shadows": {"__id__": 13},
            "_skybox": {"__id__": 14},
            "fog": {"__id__": 15},
            "octree": {"__id__": 16},
            "skin": {"__id__": 17},
        },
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
        },
        {
            "__type__": "cc.FogInfo",
            "_type": 0,
            "_fogColor": {"__type__": "cc.Color", "r": 200, "g": 200, "b": 200, "a": 255},
            "_enabled": False,
            "_fogDensity": 0.3,
            "_fogStart": 10,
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
            "_scale": 5,
        },
    ]


def main():
    print("== Phase A setup ==")

    # dirs + metas
    for d, uid in [
        (ASSETS, UUID["dir_assets"]),
        (SCENES, UUID["dir_scenes"]),
        (SCRIPTS, UUID["dir_scripts"]),
        (RES, UUID["dir_resources"]),
        (RES / "lobby", UUID["dir_lobby_tex"]),
        (RES / "table", UUID["dir_table_tex"]),
        (RES / "layout", UUID["dir_layout"]),
        (SCRIPTS / "core", UUID["dir_core"]),
        (SCRIPTS / "lobby", UUID["dir_lobby_s"]),
        (SCRIPTS / "table", UUID["dir_table_s"]),
        (SCRIPTS / "ui", UUID["dir_ui_s"]),
    ]:
        d.mkdir(parents=True, exist_ok=True)
        write_json(Path(str(d) + ".meta"), meta_dir(uid))

    # copy textures
    n1 = copy_pngs(FIGMA / "figma" / "import_pack" / "lobby_widgets", RES / "lobby")
    n2 = copy_pngs(FIGMA / "figma" / "import_pack" / "widgets", RES / "table")
    print(f"copied lobby={n1} table={n2}")

    # layout json
    for src_name, dst_name in [
        ("lobby_widgets.json", "lobby_widgets.json"),
        ("table_play_widgets.json", "table_play_widgets.json"),
    ]:
        src = ROOT / "docs" / "layout" / src_name
        if not src.exists():
            # fallback figma
            alt = {
                "lobby_widgets.json": FIGMA / "figma" / "import_pack" / "lobby_widgets.json",
                "table_play_widgets.json": FIGMA / "figma" / "import_pack" / "widgets.json",
            }[src_name]
            src = alt
        dst = RES / "layout" / dst_name
        shutil.copy2(src, dst)
        write_json(Path(str(dst) + ".meta"), meta_json(new_uuid()))
        print("layout", dst_name)

    # script metas (stable uuids for scene binding)
    script_metas = {
        SCRIPTS / "lobby" / "LobbyView.ts": UUID["LobbyView"],
        SCRIPTS / "table" / "TablePlayView.ts": UUID["TablePlayView"],
        SCRIPTS / "core" / "Constants.ts": UUID["ts_Constants"],
        SCRIPTS / "core" / "Coord.ts": UUID["ts_Coord"],
        SCRIPTS / "core" / "SceneNav.ts": UUID["ts_SceneNav"],
        SCRIPTS / "core" / "Toast.ts": UUID["ts_Toast"],
        SCRIPTS / "ui" / "LayoutBuilder.ts": UUID["ts_LayoutBuilder"],
    }
    for path, uid in script_metas.items():
        if not path.exists():
            raise SystemExit(f"missing script: {path}")
        write_json(Path(str(path) + ".meta"), meta_ts(uid))

    # scenes
    lobby = make_scene("Lobby", UUID["LobbyScene"], UUID["LobbyView"])
    table = make_scene("TablePlay", UUID["TablePlayScene"], UUID["TablePlayView"])
    for name, data, uid in [
        ("Lobby.scene", lobby, UUID["LobbyScene"]),
        ("TablePlay.scene", table, UUID["TablePlayScene"]),
    ]:
        p = SCENES / name
        write_json(p, data)
        write_json(Path(str(p) + ".meta"), meta_scene(uid))
        print("scene", name)

    # project design resolution + start scene
    proj = ROOT / "settings" / "v2" / "packages" / "project.json"
    write_json(
        proj,
        {
            "__version__": "1.0.6",
            "general": {
                "designResolution": {
                    "width": 1920,
                    "height": 1080,
                    "fitWidth": False,
                    "fitHeight": True,
                }
            },
        },
    )

    # builder start scene
    builder = ROOT / "settings" / "v2" / "packages" / "builder.json"
    builder_data = {"__version__": "1.3.9"}
    if builder.exists():
        try:
            builder_data = json.loads(builder.read_text(encoding="utf-8"))
        except Exception:
            pass
    builder_data.setdefault("splash-setting", {})
    # launch scene lives in profiles; also write scene package tip
    write_json(builder, builder_data)

    profiles_scene = ROOT / "profiles" / "v2" / "packages" / "scene.json"
    profiles_scene.parent.mkdir(parents=True, exist_ok=True)
    write_json(
        profiles_scene,
        {
            "gizmos-infos": {"is2D": True},
            "current-scene": f"db://assets/scenes/Lobby.scene",
        },
    )

    # program start scene (Creator 3.8)
    program = ROOT / "settings" / "v2" / "packages" / "program.json"
    write_json(
        program,
        {
            "__version__": "1.0.4",
        },
    )

    # Also write .scene launch into project tip file
    tip = ROOT / "docs" / "PHASE_A_READY.md"
    tip.write_text(
        "\n".join(
            [
                "# Phase A 已生成",
                "",
                "1. 用 Cocos Creator **3.8.8** 打开 `E:\\DDZ\\DDZ`",
                "2. 菜单 **项目 → 项目设置 → 功能裁剪** 保持 2D/UI",
                "3. **项目设置 → 项目数据**：设计分辨率 1920×1080（脚本已写入）",
                "4. **构建发布 / 项目设置** 里把启动场景设为 `scenes/Lobby`",
                "5. 预览：点大厅「经典斗」进对局；点右上角关闭回大厅",
                "",
                "资源：`assets/resources/lobby|table|layout`",
                "脚本：`assets/scripts/...`",
                "场景：`assets/scenes/Lobby.scene` / `TablePlay.scene`",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print("OK Phase A assets ready")


if __name__ == "__main__":
    main()
