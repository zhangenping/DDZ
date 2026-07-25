from pathlib import Path

p = Path(r"C:\ProgramData\cocos\editors\Creator\3.8.8\resources\app.asar")
data = p.read_bytes()
for key in [b"Desktop", b"iPhone X", b"customDevices", b"deviceManager", b'"devices"']:
    print(key, data.find(key))

i = data.find(b"iPhone 14")
print("iPhone14 snippet:", data[max(0, i - 40) : i + 200] if i >= 0 else None)

i = data.find(b"customDevices")
print("customDevices snippet:", data[i : i + 400] if i >= 0 else None)

i = data.find(b'"Desktop"')
print("Desktop snippet:", data[i : i + 250] if i >= 0 else None)

# find path-like device package
idx = 0
count = 0
while count < 10:
    j = data.find(b"builtin/device", idx)
    if j < 0:
        break
    print("path", data[j : j + 80])
    idx = j + 1
    count += 1
