# -*- coding: utf-8 -*-
"""
Fix 'Script attached to GameRoot is missing or invalid'.

Cause: hand-edited .meta UUIDs left orphan entries in library/.assets-data.json
(same file mapped to two UUIDs). Editor still resolves the dead UUID → missing script.
"""
from __future__ import annotations

import json
import uuid
from pathlib import Path

ROOT = Path(r"E:\DDZ\DDZ")
SCRIPTS = ROOT / "assets" / "scripts"
SCENES = ROOT / "assets" / "scenes"
LIB_DATA = ROOT / "library" / ".assets-data.json"
LIB_INFO = ROOT / "library" / ".assets-info.json"

# Stable new UUIDs (v4-shaped, unique). Keep these once written.
SCRIPT_UUIDS = {
    "lobby/LobbyView.ts": "a8f3c2d1-4e5b-4a6c-9d0e-1f2a3b4c5d6e",
    "core/AdaptDesign.ts": "c0f5e4d3-6a7b-4c8e-9f2a-3b4c5d6e7f80",
    "table/TablePlayView.ts": "b9e4d3c2-5f6a-4b7d-8e1f-2a3b4c5d6e7f",
    "core/Constants.ts": "7c3e1a20-4444-4b01-9c01-000000000001",
    "core/Coord.ts": "7c3e1a20-4444-4b01-9c01-000000000002",
    "core/SceneNav.ts": "7c3e1a20-4444-4b01-9c01-000000000003",
    "core/Toast.ts": "7c3e1a20-4444-4b01-9c01-000000000004",
    "ui/LayoutBuilder.ts": "7c3e1a20-4444-4b01-9c01-000000000005",
    "net/NetClient.ts": "7c3e1a20-4444-4b01-9c01-000000000006",
}

# Dead UUIDs that must be purged from asset DB
ORPHANS = {
    "7c3e1a20-1111-4b01-9c01-000000000001",  # old LobbyView
    "7c3e1a20-1111-4b01-9c01-000000000002",  # old TablePlayView
}


def write_meta(rel: str, uid: str) -> None:
    meta = SCRIPTS / f"{rel}.meta"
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
    # touch source so Creator reimports
    src = SCRIPTS / rel
    src.write_bytes(src.read_bytes())


def rewire_scenes() -> None:
    lobby_view = SCRIPT_UUIDS["lobby/LobbyView.ts"]
    adapt = SCRIPT_UUIDS["core/AdaptDesign.ts"]
    table_view = SCRIPT_UUIDS["table/TablePlayView.ts"]

    for scene_name, replacements in [
        ("Lobby.scene", {}),
        ("scene-2d.scene", {}),
        ("TablePlay.scene", {}),
    ]:
        path = SCENES / scene_name
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for old in ORPHANS:
            if old in text:
                # old LobbyView → new; old TablePlayView → new
                if old.endswith("0001"):
                    text = text.replace(old, lobby_view)
                elif old.endswith("0002"):
                    text = text.replace(old, table_view)
        path.write_text(text, encoding="utf-8")
        print("scene ok", scene_name)

    # Ensure GameRoot components use current UUIDs (already should)
    for scene_name, view_uuid in [("Lobby.scene", lobby_view), ("scene-2d.scene", lobby_view)]:
        path = SCENES / scene_name
        scene = json.loads(path.read_text(encoding="utf-8"))
        # fix clickEvents componentId
        for o in scene:
            if o.get("__type__") == "cc.Button" and o.get("clickEvents"):
                for ev in o["clickEvents"]:
                    if ev.get("handler") == "onClassic":
                        ev["component"] = "LobbyView"
                        ev["_componentId"] = lobby_view
            if o.get("__type__") in ORPHANS:
                # shouldn't remain
                pass
        # ensure GameRoot has AdaptDesign + LobbyView
        gr = next(i for i, o in enumerate(scene) if o.get("_name") == "GameRoot")
        comp_ids = [c["__id__"] for c in scene[gr]["_components"]]
        types = {scene[i].get("__type__") for i in comp_ids}
        if adapt not in types or lobby_view not in types:
            print("WARN GameRoot missing script comps in", scene_name, types)
        path.write_text(json.dumps(scene, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    path = SCENES / "TablePlay.scene"
    if path.exists():
        scene = json.loads(path.read_text(encoding="utf-8"))
        for o in scene:
            if o.get("__type__") == "cc.Button" and o.get("clickEvents"):
                for ev in o["clickEvents"]:
                    if ev.get("handler") == "onClose":
                        ev["component"] = "TablePlayView"
                        ev["_componentId"] = table_view
        path.write_text(json.dumps(scene, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def clean_asset_db() -> None:
    if not LIB_DATA.exists():
        print("no assets-data, skip")
        return
    data = json.loads(LIB_DATA.read_text(encoding="utf-8"))
    removed = []
    for oid in list(ORPHANS):
        if oid in data:
            del data[oid]
            removed.append(oid)

    # Also remove any uuid pointing to script url that doesn't match meta uuid
    url_to_meta = {
        f"db://assets/scripts/{rel}": uid for rel, uid in SCRIPT_UUIDS.items()
    }
    for uid, entry in list(data.items()):
        if not isinstance(entry, dict):
            continue
        url = entry.get("url", "")
        if url in url_to_meta and uid != url_to_meta[url] and uid not in SCRIPT_UUIDS.values():
            del data[uid]
            removed.append(uid)

    # Ensure canonical entries exist
    for rel, uid in SCRIPT_UUIDS.items():
        url = f"db://assets/scripts/{rel}"
        data[uid] = {"url": url, "value": {}, "versionCode": 1}

    LIB_DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("purged orphans:", removed)

    # Sync assets-info map uuids
    if LIB_INFO.exists():
        info = json.loads(LIB_INFO.read_text(encoding="utf-8"))
        m = info.get("map", {})
        for rel, uid in SCRIPT_UUIDS.items():
            key = "scripts\\" + rel.replace("/", "\\")
            if key in m:
                m[key]["uuid"] = uid
            else:
                m[key] = {"time": 0, "uuid": uid}
        LIB_INFO.write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("assets-info synced")


def wipe_stale_library_scenes() -> None:
    # Force reimport of scenes from assets/
    for uid in [
        "7c3e1a20-2222-4b01-9c01-000000000001",
        "7c3e1a20-2222-4b01-9c01-000000000002",
        "f221c3a3-72d1-421c-9b84-defcaa547120",
    ]:
        p = ROOT / "library" / uid[:2] / f"{uid}.json"
        if p.exists():
            p.unlink()
            print("removed library scene cache", p.name)


def main() -> None:
    for rel, uid in SCRIPT_UUIDS.items():
        write_meta(rel, uid)
        print("meta", rel, uid)
    rewire_scenes()
    clean_asset_db()
    wipe_stale_library_scenes()
    print("DONE — restart Cocos Creator / re-open project")


if __name__ == "__main__":
    main()
