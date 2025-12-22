import trimesh
import pyglet
from pyglet.gl import *
import numpy as np

scene = trimesh.load("Osaka.glb")
mesh = scene.to_geometry()

# 頂点配列
vertices = mesh.vertices.astype('f4').flatten()
faces = mesh.faces.astype('i4').flatten()

# VBO（頂点バッファ）
vertex_vbo = GLuint()
glGenBuffers(1, vertex_vbo)
glBindBuffer(GL_ARRAY_BUFFER, vertex_vbo)
glBufferData(GL_ARRAY_BUFFER, len(vertices) * 4, (GLfloat * len(vertices))(*vertices), GL_STATIC_DRAW)

# index buffer
index_vbo = GLuint()
glGenBuffers(1, index_vbo)
glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, index_vbo)
glBufferData(GL_ELEMENT_ARRAY_BUFFER, len(faces) * 4, (GLuint * len(faces))(*faces), GL_STATIC_DRAW)

position = np.array([0.0, 0.0, -5.0])

window = pyglet.window.Window(width=800, height=600)

@window.event
def on_draw():
    window.clear()
    glLoadIdentity()
    glTranslatef(position[0], position[1], position[2])

    glEnableClientState(GL_VERTEX_ARRAY)

    glBindBuffer(GL_ARRAY_BUFFER, vertex_vbo)
    glVertexPointer(3, GL_FLOAT, 0, None)

    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, index_vbo)
    glDrawElements(GL_TRIANGLES, len(faces), GL_UNSIGNED_INT, None)

    glDisableClientState(GL_VERTEX_ARRAY)

def update(dt):
    global position
    position[0] += 0.01

pyglet.clock.schedule_interval(update, 1/60.0)
pyglet.app.run()