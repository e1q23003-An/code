import bpy
import random
import math

# -----------------------------
# 設定項目（必要なら変更してOK）
# -----------------------------
CITY_SIZE = 50      # 都市の広さ（x,z ±CITY_SIZE の範囲）
BUILDING_NUM = 120  # 建物の数
BUILDING_MIN_H = 3  # 最低ビル高さ
BUILDING_MAX_H = 30 # 最高ビル高さ
BUILDING_BASE = 2   # 建物の基礎サイズ（横幅）

# 既存オブジェクト削除（空のシーンにする）
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# マテリアル作成（ランダム色）
def make_random_material():
    mat = bpy.data.materials.new(name="BuildingMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (
        random.random(), random.random(), random.random(), 1
    )
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat

# -----------------------------
# 都市生成ループ
# -----------------------------
for i in range(BUILDING_NUM):

    # 位置（±CITY_SIZEの中でランダム）
    x = random.uniform(-CITY_SIZE, CITY_SIZE)
    z = random.uniform(-CITY_SIZE, CITY_SIZE)

    # 高さ
    h = random.uniform(BUILDING_MIN_H, BUILDING_MAX_H)

    # 基礎のサイズを少しランダム化
    base_x = BUILDING_BASE * random.uniform(0.8, 1.8)
    base_z = BUILDING_BASE * random.uniform(0.8, 1.8)

    # キューブを作成 → ビル化
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, h/2, z))
    building = bpy.context.active_object

    # スケールで建物っぽくする
    building.scale[0] = base_x
    building.scale[2] = base_z
    building.scale[1] = h

    # マテリアル付与
    mat = make_random_material()
    building.data.materials.append(mat)

print("都市の生成が完了しました！")