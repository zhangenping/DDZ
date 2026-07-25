# -*- coding: utf-8 -*-
import json
from pathlib import Path

SCENE = Path(r"E:\DDZ\DDZ\assets\scenes\TablePlay.scene")
VIEW_META = Path(r"E:\DDZ\DDZ\assets\scripts\table\TablePlayView.ts.meta")


def main():
    scene = json.loads(SCENE.read_text(encoding="utf-8"))
    view_uuid = json.loads(VIEW_META.read_text(encoding="utf-8"))["uuid"]
    game_root_id = btn_id = node_id = None
    for i, o in enumerate(scene):
        if o.get("__type__") == "cc.Node" and o.get("_name") == "GameRoot":
            game_root_id = i
        if o.get("__type__") == "cc.Node" and o.get("_name") == "hud_btn_close":
            node_id = i
            for c in o.get("_components", []):
                if scene[c["__id__"]].get("__type__") == "cc.Button":
                    btn_id = c["__id__"]
    if game_root_id is None or btn_id is None:
        raise SystemExit("missing close button or GameRoot")
    scene[btn_id]["clickEvents"] = [
        {
            "__type__": "cc.ClickEvent",
            "target": {"__id__": game_root_id},
            "component": "TablePlayView",
            "_componentId": view_uuid,
            "handler": "onClose",
            "customEventData": "",
        }
    ]
    scene[btn_id]["_interactable"] = True
    if node_id is not None:
        scene[btn_id]["_target"] = {"__id__": node_id}
    SCENE.write_text(json.dumps(scene, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wired hud_btn_close → TablePlayView.onClose")


if __name__ == "__main__":
    main()
