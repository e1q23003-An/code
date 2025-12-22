import asyncio
from bleak import BleakScanner
import trimesh
import threading

TARGET_MAC = "AC:23:3F:AC:63:9A".upper()

model_loaded = False  # 一度しかモデルを表示しない


# ---------------------------------------
# 3Dモデル表示（trimesh + pyglet）
# ---------------------------------------
def show_3d_model():
    global model_loaded
    if model_loaded:
        return

    print("3Dモデルを読み込み中...")

    # glb, obj, stl など OK
    mesh = trimesh.load("Osaka.glb")  # 3Dモデルファイルを指定

    print("表示します！")

    # GUI のため別スレッドで実行すると安全
    def run():
        mesh.show()  # pyglet のウィンドウが開く

    threading.Thread(target=run, daemon=True).start()

    model_loaded = True


# ---------------------------------------
# BLE 検出コールバック
# ---------------------------------------
def detection_callback(device, advertisement_data):
    mac = device.address.upper()

    if mac != TARGET_MAC:
        return

    print("\n=== 自分のビーコン検出 ===")
    print("MAC:", mac)
    print("RSSI:", advertisement_data.rssi)

    # RSSI が出た瞬間に 3D モデルを表示
    show_3d_model()

    print("--------------------------------")


# ---------------------------------------
# メイン処理（60秒スキャン）
# ---------------------------------------
async def main():
    print("スキャン開始（60秒間）...")

    scanner = BleakScanner(detection_callback)
    await scanner.start()

    await asyncio.sleep(60)
    await scanner.stop()

    print("終了")


asyncio.run(main())
