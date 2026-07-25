from pathlib import Path

data = Path(r"C:\ProgramData\cocos\editors\Creator\3.8.8\resources\app.asar").read_bytes()

for key in [b"custom_devices", b"preview.device", b"deviceList"]:
    i = data.find(key)
    print("====", key, i)
    print(data[max(0, i - 200) : i + 500].decode("utf-8", errors="replace"))
    print()

# Also search for contributions.profile of device package
i = data.find(b'"device"')
# find package name device contributions
i = data.find(b"name:\"device\"")
print("name:device", i)
if i < 0:
    i = data.find(b'"name":"device"')
print("name device", i, data[i : i + 800] if i >= 0 else None)
