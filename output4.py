import asyncio
from bleak import BleakScanner
import trimesh
import threading
import time

# --- ビーコンごとにモデルファイルを割り当てる ---
TARGET_MODELS = {
    "AC:23:3F:AC:63:9A": "Osaka.glb",
    "AC:23:3F:AC:63:8A": "k_mon.glb",
    "AC:23:3F:AC:63:73": "merged.glb"
}

TIMEOUT = 1.0  # ★ 何秒見えなかったら消すか

model_loaded = {}
last_seen = {}        # ★ 最終検出時刻
viewers = {}          # ★ ウィンドウ保持


# ---------------------------------------
# 3Dモデル表示
# ---------------------------------------
def show_3d_model(mac):
    if model_loaded.get(mac, False):
        return

    model_file = TARGET_MODELS[mac]
    mesh = trimesh.load(model_file)

    viewer = mesh.show()      # ★ メインスレッドで実行
    viewers[mac] = viewer

    model_loaded[mac] = True


# ---------------------------------------
# BLE 検出コールバック
# ---------------------------------------
def detection_callback(device, advertisement_data):
    mac = device.address.upper()

    if mac not in TARGET_MODELS:
        return

    last_seen[mac] = time.time()  # ★ 検出時刻更新
    show_3d_model(mac)


# ---------------------------------------
# 自動消去監視（★追加）
# ---------------------------------------
async def cleanup_task():
    while True:
        now = time.time()
        for mac in list(last_seen.keys()):
            if now - last_seen[mac] > TIMEOUT:
                viewer = viewers.get(mac)
                if viewer:
                    viewer.close()      # ★ ウィンドウを閉じる
                model_loaded.pop(mac, None)
                last_seen.pop(mac, None)
                viewers.pop(mac, None)
        await asyncio.sleep(1)


# ---------------------------------------
# メイン処理
# ---------------------------------------
async def main():
    scanner = BleakScanner(detection_callback)
    await scanner.start()

    asyncio.create_task(cleanup_task())  # ★ 追加

    try:
        await asyncio.sleep(120)
    finally:
        await scanner.stop()


asyncio.run(main())
