import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

# 球を描く例
phi = np.linspace(0, np.pi, 30)
theta = np.linspace(0, 2*np.pi, 30)
theta, phi = np.meshgrid(theta, phi)

x = np.sin(phi) * np.cos(theta)
y = np.sin(phi) * np.sin(theta)
z = np.cos(phi)

ax.plot_surface(x, y, z)

plt.show()