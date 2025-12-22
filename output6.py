import asyncio
from bleak import BleakScanner
import trimesh
from trimesh.viewer import SceneViewer
import time
import threading

TARGET_MODELS = {
    "AC:23:3F:AC:63:9A": "Osaka.glb",
    "AC:23:3F:AC:63:8A": "k_mon.glb",
    "AC:23:3F:AC:63:73": "merged.glb"
}

TIMEOUT = 1.0          # 秒
RSSI_THRESHOLD = -70

model_loaded = {}
last_seen = {}
viewers = {}


# ---------------------------------------
# 3Dモデル表示（別スレッド）
# ---------------------------------------
def show_3d_model(mac):
    if model_loaded:
        return

    model_file = TARGET_MODELS[mac]
    mesh = trimesh.load(model_file)
    scene = trimesh.Scene(mesh)

    def viewer_thread():
        viewer = SceneViewer(scene)
        viewers[mac] = viewer
        model_loaded[mac] = True
        viewer.run()   # pygletのイベントループ

    t = threading.Thread(target=viewer_thread, daemon=True)
    t.start()


# ---------------------------------------
# BLE 検出コールバック（デバッグ付き）
# ---------------------------------------
def detection_callback(device, advertisement_data):
    mac = device.address.upper()
    rssi = advertisement_data.rssi

    if mac in TARGET_MODELS:
        print(f"[DEBUG] 検出: {mac}  RSSI={rssi}")
    else:
        print(f"[DEBUG] 無関係: {mac}  RSSI={rssi}")

    if mac not in TARGET_MODELS:
        return

    if rssi < RSSI_THRESHOLD:
        print("        -> 距離が遠いため無視")
        return

    print("        -> 表示対象")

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
