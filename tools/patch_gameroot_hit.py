# -*- coding: utf-8 -*-
"""GameRoot size 0; move under siblings; ensure classic Button wired."""
import json
from pathlib import Path

SCENE = Path(r"E:\DDZ\DDZ\assets\scenes\Lobby.scene")
VIEW_UUID = json.loads(Path(r"E:\DDZ\DDZ\assets\scripts\lobby\LobbyView.ts.meta").read_text(encoding="utf-8"))["uuid"]


def main():
    scene = json.loads(SCENE.read_text(encoding="utf-8"))
    canvas_id = None
    gr_id = None
    classic_btn = None
    classic_node = None

    for i, o in enumerate(scene):
        if o.get("__type__") == "cc.Node" and o.get("_name") == "Canvas":
            canvas_id = i
        if o.get("__type__") == "cc.Node" and o.get("_name") == "GameRoot":
            gr_id = i
        if o.get("__type__") == "cc.Node" and o.get("_name") == "lobby_mode_classic":
            classic_node = i
            for c in o.get("_components", []):
                if scene[c["__id__"]].get("__type__") == "cc.Button":
                    classic_btn = c["__id__"]
        if o.get("__type__") == "cc.UITransform" and o.get("node", {}).get("__id__") == gr_id:
            o["_contentSize"] = {"__type__": "cc.Size", "width": 0, "height": 0}

    # Second pass for GameRoot UIT once gr_id known
    for o in scene:
        if o.get("__type__") == "cc.UITransform" and o.get("node", {}).get("__id__") == gr_id:
            o["_contentSize"] = {"__type__": "cc.Size", "width": 0, "height": 0}

    if canvas_id is not None and gr_id is not None:
        kids = scene[canvas_id]["_children"]
        # put GameRoot first (under all UI)
        kids = [c for c in kids if c["__id__"] != gr_id]
        scene[canvas_id]["_children"] = [{"__id__": gr_id}] + kids

    if classic_btn is not None and gr_id is not None:
        scene[classic_btn]["clickEvents"] = [
            {
                "__type__": "cc.ClickEvent",
                "target": {"__id__": gr_id},
                "component": "LobbyView",
                "_componentId": VIEW_UUID,
                "handler": "onClassic",
                "customEventData": "",
            }
        ]
        scene[classic_btn]["_interactable"] = True
        if classic_node is not None:
            scene[classic_btn]["_target"] = {"__id__": classic_node}

    SCENE.write_text(json.dumps(scene, ensure_ascii=False, indent=2), encoding="utf-8")

    # sync scene-2d alias
    alias = Path(r"E:\DDZ\DDZ\assets\scenes\scene-2d.scene")
    if alias.exists():
        data = json.loads(SCENE.read_text(encoding="utf-8"))
        data[0]["_name"] = "scene-2d"
        data[1]["_name"] = "Lobby"
        meta = json.loads(Path(str(alias) + ".meta").read_text(encoding="utf-8"))
        data[1]["_id"] = meta["uuid"]
        alias.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    print("patched GameRoot hit + classic click; gr", gr_id, "btn", classic_btn)


if __name__ == "__main__":
    main()
