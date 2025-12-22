import trimesh
import numpy as np

# --- GLB 読み込み -----------------
mesh1 = trimesh.load("Osaka.glb")
mesh2 = trimesh.load("k_mon.glb")

# --- 位置指定（4×4 変換行列） -----
# 平行移動行列を作成
def translate(x, y, z):
    T = np.eye(4)
    T[0, 3] = x
    T[1, 3] = y
    T[2, 3] = z
    return T

# 位置を指定
mesh1.apply_transform(translate(0, 0, 0))     # そのまま
mesh2.apply_transform(translate(5, 0, 0))     # X方向に5移動

# --- Scene にまとめて書き出し -----
scene = trimesh.Scene([mesh1, mesh2])

scene.export("merged.glb")

print("統合完了: merged.glb")