import trimesh

scene = trimesh.Scene()

model1 = trimesh.load("Osaka.glb")
model2 = trimesh.load("k_mon.glb")

# Scene に追加（任意の位置に配置可能）
scene.add_geometry(model1, transform=trimesh.transformations.translation_matrix([0, 0, 0]))
scene.add_geometry(model2, transform=trimesh.transformations.translation_matrix([5, 0, 0]))

# シーン表示
scene.show()