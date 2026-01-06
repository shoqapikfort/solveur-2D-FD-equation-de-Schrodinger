# !/opt/venv/bin/ python3

import numpy as np
import math
import matplotlib.pyplot as plt
import prsa_solver

# Parameters
m, h = 1, 1
xmin, xmax = -10, 10
ymin, ymax = -10, 10
x0, y0 = 0, 0
tmin, tmax = 0, 10
dt = 0.02 / 800
nx, ny = 101, 101
dx = (xmax - xmin) / (nx - 1)
dy = (ymax - ymin) / (ny - 1)
w = 2.06
A = 1 / (np.sqrt(2) * math.pi)
kx, ky = 100000, 1000000 # Speed

# Matrix creation
psi_t_rPart = np.zeros((nx, ny), dtype=np.float64, order='F')
psi_t_iPart = np.zeros((nx, ny), dtype=np.float64, order='F')
v = np.zeros((nx, ny), dtype=np.float64, order='F')

# Psi at t=0
x_values = np.linspace(-10, 10, nx)
y_values = np.linspace(-10, 10, ny)
for i in range(nx):
    for j in range(ny):
        x, y = x_values[i], y_values[j]
        psi_t_rPart[i, j] = A * np.exp(-((x - x0)**2 + (y - y0)**2) / (w**2)) * np.cos(kx * x + ky * y)
        psi_t_iPart[i, j] = A * np.exp(-((x - x0)**2 + (y - y0)**2) / (w**2)) * np.sin(kx * x + ky * y)
        v[i, j] = (1/9) * (x**2 + y**2) # Potential

# Psi initialization
scheme = prsa_solver.FTCS

mc = prsa_solver.Solver(m, h, dx, dy, scheme, psi_t_rPart, psi_t_iPart, v)

# Number of iteration
num_iter = 100

for t in range(num_iter):
    mc.calcPsi()
    psi_rPart = mc.getPsi_rPart()
    psi_iPart = mc.getPsi_iPart()
    
    # Probability density
    psi_magnitude = psi_rPart**2 + psi_iPart**2
    
    # 3D representation
    fig = plt.figure(figsize=(10, 7))
    ax = fig.add_subplot(111, projection='3d')
    X, Y = np.meshgrid(x_values, y_values)
    ax.plot_surface(X, Y, psi_magnitude, cmap='viridis')
    
    # Point of view modification
    ax.view_init(elev=30, azim=-45)
    ax.set_xlabel('x')
    ax.set_ylabel('x')
    ax.set_zlabel('|psi|^2')
    ax.set_title(f"Probability density at t={t}")
    
    # Save the pictures
    plt.savefig(f"output/plot_t{t}.png")
    plt.close()
