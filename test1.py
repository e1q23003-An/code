import pyvista as pv

# 3Dモデル読み込み（OBJ/STL/PLYなど対応）
mesh = pv.read("Osaka.glb")

# ビューア生成
plotter = pv.Plotter()
plotter.add_mesh(mesh, show_edges=False)
plotter.show()