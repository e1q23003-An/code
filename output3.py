import asyncio
from bleak import BleakScanner
import trimesh
import threading

# --- ビーコンごとにモデルファイルを割り当てる ---
TARGET_MODELS = {
    "AC:23:3F:AC:63:9A": "Osaka.glb",
    "AC:23:3F:AC:63:8A": "k_mon.glb",
    "AC:23:3F:AC:63:73": "merged.glb"
}

model_loaded = {}  # 各 MAC ごとに一度だけモデル表示


# ---------------------------------------
# 3Dモデル表示
# ---------------------------------------
def show_3d_model(mac):
    if model_loaded.get(mac, False):
        return

    model_file = TARGET_MODELS[mac]   # ★ この MAC に対応するモデル

    print(f"3Dモデル ({model_file}) を読み込み中...")

    mesh = trimesh.load(model_file)

    print("表示します！")

    def run():
        mesh.show()

    threading.Thread(target=run, daemon=True).start()

    model_loaded[mac] = True


# ---------------------------------------
# BLE 検出コールバック
# ---------------------------------------
def detection_callback(device, advertisement_data):
    mac = device.address.upper()

    # 対象 MAC か判定（辞書で判定）
    if mac not in TARGET_MODELS:
        return

    print("\n=== 対象ビーコン検出 ===")
    print("MAC:", mac)
    print("RSSI:", advertisement_data.rssi)

    show_3d_model(mac)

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
