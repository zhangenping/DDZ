from pathlib import Path

root = Path(r"C:\ProgramData\cocos\editors\Creator\3.8.8\resources")
hits = []
for p in root.rglob("*"):
    if not p.is_file():
        continue
    if p.suffix.lower() not in {".js", ".json", ".ts", ".mjs", ".cjs", ".ejs", ".html"}:
        continue
    if p.stat().st_size > 5_000_000:
        continue
    try:
        data = p.read_bytes()
    except Exception:
        continue
    if b"iPhone" in data and b"width" in data and b"height" in data:
        hits.append(p)
        if len(hits) >= 20:
            break
print("hits", len(hits))
for h in hits:
    print(h)
