import trimesh

# OBJ を読み込み
mesh = trimesh.load("k_mon.obj")

# GLB 形式で保存
mesh.export("k_mon.glb", file_type='glb')

print("変換完了: k_mon.glb")