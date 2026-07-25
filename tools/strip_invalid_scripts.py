# -*- coding: utf-8 -*-
"""
Remove broken script components (UUID __type__) from scenes.
Boot.ts will addComponent(LobbyView/AdaptDesign/TablePlayView) at runtime.
Also delete hand-written script metas so Creator regenerates clean UUIDs.
"""
from __future__ import annotations

import json
import re
import time
import uuid
from pathlib import Path

ROOT = Path(r"E:\DDZ\DDZ")
SCENES = ROOT / "assets" / "scenes"
SCRIPTS = ROOT / "assets" / "scripts"

# Any custom script UUID used as __type__ in scenes
HAND_UUIDS = {
    "a8f3c2d1-4e5b-4a6c-9d0e-1f2a3b4c5d6e",
    "c0f5e4d3-6a7b-4c8e-9f2a-3b4c5d6e7f80",
    "b9e4d3c2-5f6a-4b7d-8e1f-2a3b4c5d6e7f",
    "7c3e1a20-1111-4b01-9c01-000000000001",
    "7c3e1a20-1111-4b01-9c01-000000000002",
}


def strip_scene(path: Path) -> None:
    scene = json.loads(path.read_text(encoding="utf-8"))
    remove_ids: set[int] = set()

    for i, o in enumerate(scene):
        t = o.get("__type__")
        if isinstance(t, str) and t in HAND_UUIDS:
            remove_ids.add(i)

    if not remove_ids:
        print(path.name, "no script comps")
    else:
        print(path.name, "remove ids", sorted(remove_ids))

    # Drop component refs from nodes
    for o in scene:
        if o.get("__type__") != "cc.Node":
            continue
        comps = o.get("_components") or []
        o["_components"] = [c for c in comps if c.get("__id__") not in remove_ids]

    # Clear clickEvents that pointed at script handlers (Boot/runtime binds instead)
    for o in scene:
        if o.get("__type__") == "cc.Button":
            o["clickEvents"] = []

    # Null out removed objects (Creator allows holes poorly) — rebuild compact array
    # Safer: replace removed objects with dummy null markers by filtering and remapping ids
    if remove_ids:
        scene = remap_scene(scene, remove_ids)

    path.write_text(json.dumps(scene, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def remap_scene(scene: list, remove_ids: set[int]) -> list:
    """Remove objects and remap all __id__ references."""
    old_to_new: dict[int, int] = {}
    new_scene: list = []
    for old_i, obj in enumerate(scene):
        if old_i in remove_ids:
            continue
        old_to_new[old_i] = len(new_scene)
        new_scene.append(obj)

    def fix(o):
        if isinstance(o, dict):
            if set(o.keys()) <= {"__id__"} and "__id__" in o:
                oid = o["__id__"]
                if oid in old_to_new:
                    return {"__id__": old_to_new[oid]}
                return None  # dangling
            out = {}
            for k, v in o.items():
                fv = fix(v)
                if fv is None and k in ("node", "target", "scene", "asset"):
                    continue
                out[k] = fv
            # filter component lists / children
            if "_components" in out:
                out["_components"] = [c for c in out["_components"] if c is not None]
            if "_children" in out:
                out["_children"] = [c for c in out["_children"] if c is not None]
            if "clickEvents" in out and isinstance(out["clickEvents"], list):
                # already cleared
                pass
            return out
        if isinstance(o, list):
            return [x for x in (fix(i) for i in o) if x is not None]
        return o

    return fix(new_scene)


def regen_metas() -> None:
    """Replace all script metas with fresh Creator-style UUID4s (no hand-crafted patterns)."""
    for meta in SCRIPTS.rglob("*.ts.meta"):
        meta.unlink()
        print("deleted", meta.relative_to(ROOT))

    # Boot.ts may not have meta yet
    for ts in SCRIPTS.rglob("*.ts"):
        meta = Path(str(ts) + ".meta")
        if meta.exists():
            continue
        uid = str(uuid.uuid4())
        meta.write_text(
            json.dumps(
                {
                    "ver": "4.0.24",
                    "importer": "typescript",
                    "imported": True,
                    "uuid": uid,
                    "files": [],
                    "subMetas": {},
                    "userData": {},
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        print("new meta", ts.name, uid)


def clean_asset_db() -> None:
    data_path = ROOT / "library" / ".assets-data.json"
    if not data_path.exists():
        return
    data = json.loads(data_path.read_text(encoding="utf-8"))
    # Remove ALL script file uuid entries; Creator will rebuild
    drop = []
    for uid, entry in list(data.items()):
        if not isinstance(entry, dict):
            continue
        url = entry.get("url", "")
        if url.startswith("db://assets/scripts/") and url.endswith(".ts"):
            drop.append(uid)
            del data[uid]
        if uid in HAND_UUIDS and uid in data:
            del data[uid]
            drop.append(uid)
    data_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("dropped script db entries", len(drop))

    # Wipe library scene caches
    for uid in [
        "7c3e1a20-2222-4b01-9c01-000000000001",
        "7c3e1a20-2222-4b01-9c01-000000000002",
        "f221c3a3-72d1-421c-9b84-defcaa547120",
    ]:
        p = ROOT / "library" / uid[:2] / f"{uid}.json"
        if p.exists():
            p.unlink()


def main() -> None:
    for sn in ["Lobby.scene", "scene-2d.scene", "TablePlay.scene"]:
        p = SCENES / sn
        if p.exists():
            strip_scene(p)
    regen_metas()
    clean_asset_db()
    # touch Boot so it exists
    boot = SCRIPTS / "Boot.ts"
    assert boot.exists(), "Boot.ts missing"
    print("DONE — close Creator completely, reopen project, wait compile, then preview Lobby")


if __name__ == "__main__":
    main()
