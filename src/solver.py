# !/opt/venv/bin/ python3

#######################################################################
#                             SOLVER                                  #
#######################################################################

import sys
import argparse
import numpy as np

import prsa_solver
import utilities as utils
from db import *


def solve(m, h, xmin, xmax, dx, nx, ymin, ymax, dy, ny, tmin, tmax, dt, psi_rPart, psi_iPart, v, scheme, runID):
    """
    @brief Solves the problem with the given parameters
    @param m, the mass of the system
    @param h, the reduced Plank constant
    @param xmin, the minimal value on axis x
    @param xmax, the maximal value on axis x
    @param dx, the step used on axis x
    @param nx, the number of points on axis x
    @param ymin, the minimal value on axis y
    @param ymax, the maximal value on axis y
    @param dy, the step used on axis y
    @param ny, the number of points on axis y
    @param tmin, the time at which the calculation begins
    @param tmax, the time at which the calculation ends
    @param dt, the time step
    @param psi_rPart, the reel part of psi at time tmin
    @param psi_iPart, the imaginary part of psi at time tmin
    @param v, the potential 
    @param scheme, the numerical scheme used in the resolution
    @param runID, the name of the collection used to save the results
    """
    x_values = np.linspace(xmin, xmax, nx)
    y_values = np.linspace(ymin, ymax, ny)
    freq = 27 # number of matrix per time unit that will be saved in the DB (aproximately)
    if 1/dt > freq:
        delta_k = int(1/dt/freq)
    else:
        delta_k = int(1/dt) # the number of time steps between to saved matrix in the DB
    N = int((tmax - tmin)/dt)
    nk = N//delta_k # the number of matrix that will be saved
    rk = N % delta_k # the number of iterations for the last loop
    time = tmin # counter that is used to set the time in the DB
    
    for k in range(0, nk):
        stop = delta_k
        if k == nk-1:
            stop += rk
        for t in range(0, stop):
            time+=dt
            mc = prsa_solver.Solver(m, h, dx, dy, dt, scheme, psi_rPart, psi_iPart, v)
            mc.calcPsi()
            psi_rPart = mc.getPsi_rPart()
            psi_iPart = mc.getPsi_iPart()
        # save the matrix in the DB
        save_psi(runID, time, psi_rPart, psi_iPart)
        norm = utils.norm(psi_rPart, psi_iPart, dx, dy)
        utils.logger.debug("Norm = %s" % norm)
        if (k == nk//5):
            utils.logger.info("20% completed")
        if (k == nk*2//5):
            utils.logger.info("40% completed")
        if (k == nk*3//5):
            utils.logger.info("60% completed")
        if (k == nk*4//5):
            utils.logger.info("80% completed")
    if abs(time - tmax) > dt :
        utils.logger.warning("reached %s but expected end time to be %s" % (str(time), str(tmax)))
    utils.logger.info("Calculation ended")
    return

def main():
    """Main function of the solver.
    usage: python3 solver.py <runID>
    <runID> is the ID of the instance that will be solved.
    """
        # Create the parser for UI with the terminal
    parser = argparse.ArgumentParser(
        description="Solver to solve."
    )

    # Add arguments
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-r", "--runID", type=int, help="Generate all the VTK images corresponding to the runID")

    parser.add_argument('--debug', action='store_true', help='Enable debug logs')

    # Check if the user has provided any arguments
    if len(sys.argv) == 1:
        parser.print_help()
        return

    # Parse the arguments
    args = parser.parse_args()

    # Set the logging level based on the debug flag
    if args.debug:
        utils.logger.setLevel(utils.logging.DEBUG)
    else:
        utils.logger.setLevel(utils.logging.INFO)

    if args.runID is None:
        parser.error("\033[31m usage: python3 solver.py <runID>\033[0m")
        return -1

    runID = args.runID

    # Verify that collection runID exists
    if (not exist(runID)):
        utils.logger.error("There is no %s collection saved in the database" % runID)
        return
    
    # Get the inputs
    json, hash, v = read_input(runID)

    # Verify that inputs are corrects
    if (json == -1):
        utils.logger.error("There is no inputs document in collection %s" % runID)
        return
    
    # Get scheme
    string_scheme = json["run"]["scheme"]
    if (string_scheme == "FTCS"):
        scheme = prsa_solver.FTCS
    else :
        if (string_scheme == "BTCS"):
            scheme = prsa_solver.BTCS
        else :
            if (string_scheme == "CTCS"):
                scheme = prsa_solver.CTCS
            else :
                utils.logger.error("Numerical scheme %s unknown" % string_scheme)
                return
    
    # Default values of h and m
    m, h = 1,1

    # Get time values
    tmin = json["time"]["t0"]
    tmax = json["time"]["tf"]
    dt = json["time"]["dt"]

    # Get space values
    xmin = json["space"]["x"]["xmin"]
    xmax = json["space"]["x"]["xmax"]
    nx = json["space"]["x"]["n_x"]
    dx = (xmax-xmin)/(nx-1)

    ymin = json["space"]["y"]["ymin"]
    ymax = json["space"]["y"]["ymax"]
    ny = json["space"]["y"]["n_y"]
    dy = (ymax-ymin)/(ny-1)

    
    # Get last calculated value of psi
    last_t, psi0_rPart, psi0_iPart, abs_psi0 = read_last_psi(runID)
    utils.logger.info("Begin solving at time %s" % str(last_t))

    # Solves the equation
    solve(m, h, xmin, xmax, dx, nx, ymin, ymax, dy, ny, last_t, tmax, dt, psi0_rPart, psi0_iPart, v, scheme, runID)

if __name__ == '__main__':
    main()