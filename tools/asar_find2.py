from pathlib import Path

p = Path(r"C:\ProgramData\cocos\editors\Creator\3.8.8\resources\app.asar")
data = p.read_bytes()

# find storage key for custom devices
for key in [
    b"custom-devices",
    b"custom_devices",
    b"Custom Devices",
    b"device-list",
    b"deviceList",
    b"packages://device",
    b"preview.device",
    b'"device":',
    b"config.device",
]:
    print(key, data.find(key))

# Extract device array defaults
i = data.find(b'"name": "Apple iPhone 14 Pro Max"')
print("\n--- default devices block start ---")
print(data[i - 20 : i + 1200].decode("utf-8", errors="replace"))

# Find where config.device is written
i = data.find(b"config.device")
print("\nconfig.device contexts:")
idx = 0
for _ in range(8):
    j = data.find(b"config.device", idx)
    if j < 0:
        break
    print(data[j : j + 120])
    idx = j + 1
