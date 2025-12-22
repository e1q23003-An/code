import asyncio
from bleak import BleakScanner
import trimesh
import time

TARGET_MODELS = {
    "AC:23:3F:AC:63:9A": "Osaka.glb",
    "AC:23:3F:AC:63:8A": "k_mon.glb",
    "AC:23:3F:AC:63:73": "merged.glb"
}

TIMEOUT = 1.0
RSSI_THRESHOLD = -70

model_loaded = {}
last_seen = {}
viewers = {}


# ---------------------------------------
# 3Dモデル表示（1つだけ）
# ---------------------------------------
def show_3d_model(mac):
    if model_loaded:
        return

    model_file = TARGET_MODELS[mac]
    mesh = trimesh.load(model_file)

    viewer = mesh.show()
    viewers[mac] = viewer
    model_loaded[mac] = True


# ---------------------------------------
# BLE 検出コールバック（★デバッグ出力追加）
# ---------------------------------------
def detection_callback(device, advertisement_data):
    mac = device.address.upper()
    rssi = advertisement_data.rssi

    # --- デバッグ表示 ---
    if mac in TARGET_MODELS:
        print(f"[DEBUG] 検出: {mac}  RSSI={rssi}")
    else:
        print(f"[DEBUG] 無関係: {mac}  RSSI={rssi}")

    if mac not in TARGET_MODELS:
        return

    if rssi < RSSI_THRESHOLD:
        print(f"        -> 距離が遠いため無視")
        return

    print(f"        -> 表示対象")

    last_seen[mac] = time.time()
    show_3d_model(mac)


# ---------------------------------------
# 自動消去監視
# ---------------------------------------
async def cleanup_task():
    while True:
        now = time.time()
        for mac in list(last_seen.keys()):
            if now - last_seen[mac] > TIMEOUT:
                print(f"[DEBUG] 消去: {mac}")
                viewer = viewers.get(mac)
                if viewer:
                    viewer.close()
                model_loaded.clear()
                last_seen.pop(mac, None)
                viewers.pop(mac, None)
        await asyncio.sleep(0.2)


# ---------------------------------------
# メイン処理
# ---------------------------------------
async def main():
    print("=== BLE スキャン開始 ===")
    scanner = BleakScanner(detection_callback)
    await scanner.start()

    asyncio.create_task(cleanup_task())

    try:
        await asyncio.sleep(120)
    finally:
        await scanner.stop()
        print("=== 終了 ===")


asyncio.run(main())
