from pathlib import Path

data = Path(r"C:\ProgramData\cocos\editors\Creator\3.8.8\resources\app.asar").read_bytes()

# Find schema around preview.device and custom devices storage
keys = [
    b"preview.device",
    b"custom_devices",
    b"resolution_size",
    b"general.custom",
    b'"customDevices"',
    b"CustomDevices",
    b"addDevice",
    b"saveDevice",
]
for key in keys:
    idx = 0
    print("====", key)
    for n in range(5):
        j = data.find(key, idx)
        if j < 0:
            break
        snippet = data[max(0, j - 120) : j + 300]
        if b"default" in snippet or b"profile" in snippet or b"schema" in snippet or b"width" in snippet:
            print(snippet.decode("utf-8", errors="replace"))
            print("---")
        idx = j + 1

# Search for pattern that saves custom device array
j = data.find(b'"width":1920')
print("width1920", j)
j = data.find(b"width\": 1920")
print("width 1920", j, data[j - 80 : j + 120] if j >= 0 else None)
