# !/opt/venv/bin/ python3

import prsa_solver
import sys
import numpy as np

m, h, dx, dy = 1,1,1,1
psi_t_rPart = np.array([[1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0]], dtype = np.float64, order = 'F')
psi_t_iPart = np.array([[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]], dtype = np.float64, order = 'F')
v = np.array([[1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0]], dtype = np.float64, order = 'F')
method = prsa_solver.FTCS

try:
    mc = prsa_solver.Solver(m, h, dx, dy, method, psi_t_rPart, psi_t_iPart, v)
    # Print the object
    # print(mc)
    mc.calcPsi()
    psi_rPart = mc.getPsi_rPart()
    psi_iPart = mc.getPsi_iPart()

except ValueError as e:
    print("Invalid argument '%s'" % (e))
    psi_rPart, psi_iPart = None, None
except:
    print("Unknown error: %s" % (sys.exc_info()[1]))
    psi_rPart, psi_iPart = None, None

print("rPart print:")
print(psi_rPart)

print("iPart print:")
print(psi_iPart)