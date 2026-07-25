# -*- coding: utf-8 -*-
"""Wire lobby_mode_classic Button.clickEvents -> LobbyView.onClassic in Lobby.scene"""
from __future__ import annotations

import json
from pathlib import Path

SCENE = Path(r"E:\DDZ\DDZ\assets\scenes\Lobby.scene")
VIEW_META = Path(r"E:\DDZ\DDZ\assets\scripts\lobby\LobbyView.ts.meta")


def main():
    scene = json.loads(SCENE.read_text(encoding="utf-8"))
    view_uuid = json.loads(VIEW_META.read_text(encoding="utf-8"))["uuid"]

    # find GameRoot node id and LobbyView component id
    game_root_id = None
    view_comp_id = None
    classic_btn_id = None
    classic_node_id = None

    for i, o in enumerate(scene):
        if o.get("__type__") == "cc.Node" and o.get("_name") == "GameRoot":
            game_root_id = i
            for c in o.get("_components", []):
                cid = c["__id__"]
                if scene[cid].get("__type__") == view_uuid:
                    view_comp_id = cid
        if o.get("__type__") == "cc.Node" and o.get("_name") == "lobby_mode_classic":
            classic_node_id = i
            for c in o.get("_components", []):
                cid = c["__id__"]
                if scene[cid].get("__type__") == "cc.Button":
                    classic_btn_id = cid

    if game_root_id is None or classic_btn_id is None:
        raise SystemExit(f"missing nodes game_root={game_root_id} btn={classic_btn_id}")

    # If LobbyView component missing (uuid mismatch), still set clickEvents with component name
    click = {
        "__type__": "cc.ClickEvent",
        "target": {"__id__": game_root_id},
        "component": "LobbyView",
        "_componentId": view_uuid,
        "handler": "onClassic",
        "customEventData": "",
    }
    scene[classic_btn_id]["clickEvents"] = [click]
    scene[classic_btn_id]["_interactable"] = True
    scene[classic_btn_id]["_transition"] = 0
    if classic_node_id is not None:
        scene[classic_btn_id]["_target"] = {"__id__": classic_node_id}

    SCENE.write_text(json.dumps(scene, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wired classic → LobbyView.onClassic")
    print("game_root", game_root_id, "btn", classic_btn_id, "view_uuid", view_uuid, "view_comp", view_comp_id)

    # same for scene-2d alias if present
    alias = Path(r"E:\DDZ\DDZ\assets\scenes\scene-2d.scene")
    if alias.exists():
        alias.write_text(SCENE.read_text(encoding="utf-8"), encoding="utf-8")
        # keep alias meta id / names
        data = json.loads(alias.read_text(encoding="utf-8"))
        data[0]["_name"] = "scene-2d"
        data[1]["_name"] = "Lobby"
        meta = json.loads(Path(str(alias) + ".meta").read_text(encoding="utf-8"))
        data[1]["_id"] = meta["uuid"]
        alias.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print("updated scene-2d.scene alias")


if __name__ == "__main__":
    main()
