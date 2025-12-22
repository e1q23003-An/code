import asyncio
import time
import threading
from bleak import BleakScanner
import trimesh

# ------------------------------
# 設定（MAC -> モデルファイル）
# ------------------------------
BEACONS = {
    "AC:23:3F:AC:63:9A": "Osaka.glb",
    "AC:23:3F:AC:63:8A": "k_mon.glb",
    "AC:23:3F:AC:63:73": "merged.glb",
}

# 何秒見えなければ「見失い」と判定するか
LOST_TIMEOUT = 5.0

# 最低表示間隔（表示→すぐ閉じて再表示されるのを防ぐ）
MIN_SHOW_INTERVAL = 1.0

# ------------------------------
# 状態管理
# ------------------------------
last_seen = {}   # mac -> 最終検出時刻 (float)
viewers = {}     # mac -> viewer object returned by trimesh.show(return_viewer=True)
last_shown = {}  # mac -> 最後に show() を呼んだ時刻

lock = threading.Lock()  # スレッド間競合を避ける


# ------------------------------
# ビーコン検出時コールバック
# Bleak のコールバックは別スレッドで走ることがあるので軽くする
# ------------------------------
def detection_callback(device, advertisement_data):
    mac = device.address.upper()
    if mac not in BEACONS:
        return
    with lock:
        last_seen[mac] = time.time()


# ------------------------------
# 表示 / 非表示の処理（別スレッドで実行）
# ------------------------------
def control_loop():
    """
    定期的に last_seen を確認し、ビューアを open/close する
    """
    print("control_loop started")
    while True:
        now = time.time()
        with lock:
            macs = list(BEACONS.keys())

            for mac in macs:
                seen = mac in last_seen and (now - last_seen[mac] <= LOST_TIMEOUT)
                has_viewer = mac in viewers

                # (A) 新しく検出 -> 表示
                if seen and not has_viewer:
                    # 最低表示間隔チェック
                    if mac in last_shown and (now - last_shown[mac]) < MIN_SHOW_INTERVAL:
                        # 直前に表示してすぐ閉じられた等の保護
                        continue
                    try:
                        model_file = BEACONS[mac]
                        print(f"[{mac}] Show -> {model_file}")
                        mesh = trimesh.load(model_file)
                        # return_viewer=True にすると viewer オブジェクトを返す (非ブロッキング挙動)
                        viewer = mesh.show(return_viewer=True)
                        viewers[mac] = viewer
                        last_shown[mac] = now
                    except Exception as e:
                        print(f"[{mac}] show error: {e}")

                # (B) 見失った -> 閉じる
                if not seen and has_viewer:
                    try:
                        print(f"[{mac}] Hide (lost)")
                        viewer = viewers[mac]
                        try:
                            viewer.close()
                        except Exception:
                            # 古い trimesh/viewer 実装では close() が無い or 別のAPIの場合がある
                            try:
                                # 一応 try: viewer.window.close() 等も試す（環境依存）
                                if hasattr(viewer, "window") and hasattr(viewer.window, "close"):
                                    viewer.window.close()
                            except Exception:
                                pass
                        del viewers[mac]
                    except Exception as e:
                        print(f"[{mac}] hide error: {e}")

        time.sleep(0.3)


# ------------------------------
# BLE スキャン（async）
# ------------------------------
async def ble_loop():
    scanner = BleakScanner(detection_callback)
    await scanner.start()
    print("BLE scanning started (Ctrl+C to stop)")
    try:
        while True:
            await asyncio.sleep(1.0)
    except asyncio.CancelledError:
        pass
    finally:
        await scanner.stop()
        print("BLE scanning stopped")


# ------------------------------
# エントリポイント
# ------------------------------
def main():
    # control_loop をデーモンスレッドで起動
    t = threading.Thread(target=control_loop, daemon=True)
    t.start()

    # asyncio BLE ループを起動（メインスレッドで動かす）
    try:
        asyncio.run(ble_loop())
    except KeyboardInterrupt:
        print("Interrupted by user — shutting down")
    finally:
        # 終了時に開いている viewer を閉じる
        with lock:
            for mac, v in list(viewers.items()):
                try:
                    print(f"Closing viewer for {mac}")
                    v.close()
                except Exception:
                    pass
            viewers.clear()


if __name__ == "__main__":
    main()
