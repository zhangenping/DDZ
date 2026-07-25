# -*- coding: utf-8 -*-
"""Disable Canvas Widget (causes crop with wrong policy) on Lobby/TablePlay scenes."""
from __future__ import annotations

import json
from pathlib import Path

SCENES = [
    Path(r"E:\DDZ\DDZ\assets\scenes\Lobby.scene"),
    Path(r"E:\DDZ\DDZ\assets\scenes\TablePlay.scene"),
    Path(r"E:\DDZ\DDZ\assets\scenes\scene-2d.scene"),
]


def fix_scene(path: Path) -> None:
    if not path.exists():
        return
    scene = json.loads(path.read_text(encoding="utf-8"))
    changed = 0
    for o in scene:
        if o.get("__type__") == "cc.Widget":
            # disable full-stretch widget on canvas
            o["_enabled"] = False
            o["_alignFlags"] = 0
            changed += 1
        if o.get("__type__") == "cc.Canvas":
            o["_alignCanvasWithScreen"] = True
            changed += 1
        if o.get("__type__") == "cc.Camera" and o.get("_orthoHeight") in (540, 10, None):
            o["_orthoHeight"] = 540
            o["_projection"] = 0  # ortho
            changed += 1
        if o.get("__type__") == "cc.Node" and o.get("_name") == "Canvas":
            # Center of 1920x1080 design
            o["_lpos"] = {"__type__": "cc.Vec3", "x": 960, "y": 540, "z": 0}
    path.write_text(json.dumps(scene, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"fixed {path.name} touches={changed}")


def main():
    for p in SCENES:
        fix_scene(p)


if __name__ == "__main__":
    main()
