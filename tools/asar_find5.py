from pathlib import Path

data = Path(r"C:\ProgramData\cocos\editors\Creator\3.8.8\resources\app.asar").read_bytes()
out = []

def dump(label, b):
    out.append(label)
    out.append(b.decode("utf-8", errors="replace"))
    out.append("")

j = data.find(b"FullScreen")
dump("FullScreen", data[j - 100 : j + 500])

j = data.find(b"WebpageFullScreen")
dump("WebpageFullScreen", data[j - 50 : j + 300])

j = data.find(b'"Default"')
dump("Default", data[j - 80 : j + 200])

for key in [b"GameDiv.style", b"gameDiv.style", b"#GameDiv", b"devices[device]", b"currentDevice"]:
    j = data.find(key)
    dump(str(key), data[max(0, j - 60) : j + 250] if j >= 0 else b"NOT FOUND")

Path(r"E:\DDZ\DDZ\tools\_asar_out.txt").write_text("\n".join(out), encoding="utf-8")
print("wrote _asar_out.txt")
