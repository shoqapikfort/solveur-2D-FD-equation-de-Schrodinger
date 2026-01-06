#!/usr/bin/env python3

"""Provides useful functions that the field generator will use, and also the calculus of the norm

This file contains the following functions:
- norm(psi_t_rPart, psi_t_iPart, dx, dy)
- gaussian(n_x, n_y, x0, y0, kx, ky, w)
- potential(n_x, n_y, potential)
"""


from PIL import Image
import numpy as np
import json
import sys
import logging

__author__ = "Lorenzo LUCAS -- ROBLOT"
__copyright__ = "Copyright (c) 2025"
__version__ = "1.0.6"
__email__ = "lorenzo.lucas--roblot@ensiie.eu"


# Inspirations:
# - https://medium.com/@emanueleorecchio/crafting-your-custom-logger-in-python-a-step-by-step-guide-0824bfd9b939
# - https://docs.python.org/3/howto/logging-cookbook.html#customized-exception-formatting
# - https://docs.python.org/2/library/logging.html (documentation)
# Class to format log messages with colors
class ColorFormatter(logging.Formatter): # Child class of logging.Formatter
    """!
    @brief Custom formatter to add colors to log messages based on their severity level
    """
    COLORS = {
        'DEBUG': "\033[34m",    # Blue
        'INFO': "\033[32m",     # Green
        'WARNING': "\033[33m",  # Yellow
        'ERROR': "\033[31m",    # Red
    }

    def format(self, record):
        color = self.COLORS.get(record.levelname, "")
        reset = "\033[0m"
        record.msg = f"{color}{record.msg}{reset}" # Format the message with color
        return super().format(record)

# Configure a global logger
logger = logging.getLogger("my_logger")
logger.setLevel(logging.INFO) # It will display all messages with level INFO and above (then DEBUG messages will not be displayed by default)

# Avoid adding multiple handlers if already added
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = ColorFormatter(
        fmt='%(asctime)s.%(msecs)03d [%(levelname)s] (%(threadName)s) %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)

def norm(psi_t_rPart, psi_t_iPart, dx, dy):
    """!
    @brief Compute the norm of the wave function psi_t(x,y)

    This function approximates the integral of psi_t(x,y) * adj(psi_t(x,y)) using the rectangle method. 
    It assumes a uniform grid spacing dx and dy in x and y directions respectively.

    @param psi_t_rPart Real part of the wave function psi_t as 2D array
    @param psi_t_iPart Imaginary part of the wave function psi_t as 2D array
    @param dx Grid spacing in x direction
    @param dy Grid spacing in y direction
    @return Norm of psi_t = psi_t_rPart + j*psi_t_iPart
    """
    # Calculus of psi_t(x,y) * adj(psi_t(x,y)) = Re(psi_t)^2 - Im(psi_t)^2
    density = psi_t_rPart**2 + psi_t_iPart**2

    # Approximate the double integral using the rectangle method
    integral = np.sum(density) * dx * dy

    # Return the norm
    # return np.sqrt(integral)
    return integral



def gaussian(xmin, xmax, n_x, ymin, ymax, n_y, x0, y0, kx, ky, w):
    """!
    @brief Generate a 2D Gaussian wave function

    @param xmin Minimum value in the x direction
    @param xmax Maximum value in the x direction
    @param n_x Number of grid points in the x direction
    @param ymin Minimum value in the y direction
    @param ymax Maximum value in the y direction
    @param n_y Number of grid points in the y direction
    @param x0 x-coordinate of the center of the Gaussian distribution
    @param y0 y-coordinate of the center of the Gaussian distribution
    @param kx Wave number in the x direction
    @param ky Wave number in the y direction
    @param w Width of the Gaussian distribution

    @return Tuple containing the real and imaginary parts of the wave function as 2D arrays
    """

    # Matrix creation
    psi_t_rPart = np.zeros((n_x, n_y), dtype=np.float64, order='F')
    psi_t_iPart = np.zeros((n_x, n_y), dtype=np.float64, order='F')

    # Calculus of psi_O(x,y)
    x_values = np.linspace(xmin, xmax, n_x)
    y_values = np.linspace(ymin, ymax, n_y)
    for i in range(n_x):
        x = x_values[i]
        for j in range(n_y):
            y = y_values[j]
            psi_t_rPart[i, j] = np.exp(-((x - x0)**2 + (y - y0)**2) / (w**2)) * np.cos(kx * x + ky * y)
            psi_t_iPart[i, j] = np.exp(-((x - x0)**2 + (y - y0)**2) / (w**2)) * np.sin(kx * x + ky * y)

    # Computes the normalization constant
    A = np.sqrt(norm(psi_t_rPart, psi_t_iPart, x_values[1]-x_values[0], y_values[1]-y_values[0]))

    # Return the normalized result
    return (psi_t_rPart/A, psi_t_iPart/A)



def potential(xmin, xmax, n_x, ymin, ymax, n_y, potential):
    """!
    @brief Calculate the potential field based on the given parameters

    The potential can be a simple null potential, a potential given by an image, or a quadratic potential. 
    The quadratic potential is defined as a 2-degree polynomial of the form `coef * (x^power + y^power)`.

    @param xmin Minimum value in the x direction
    @param xmax Maximum value in the x direction
    @param n_x Number of grid points in the x direction
    @param ymin Minimum value in the y direction
    @param ymax Maximum value in the y direction
    @param n_y Number of grid points in the y direction
    @param potential Dictionary containing the potential configuration

    @return 2D array representing the computed potential field
    """

    v = np.zeros((n_x, n_y), dtype=np.float64, order='F')
    # Case where no potential is given | Potential is null (default)
    if ((potential["potential_image"] is None) and (potential["potential_type"] is None)):
        print("WARNING | No potential has been given! Then, it is equal to zero by default")

    # Case where the potential is given by an image
    elif potential["potential_image"] is not None:
        vmin = potential["terms"]["vmin"]
        vmax = potential["terms"]["vmax"]
        if vmin > vmax:
            print("\033[33mWARNING | The minimum value of the potential is greater than the maximum value. Potential will be set to zero.\033[0m")
            return np.zeros((n_x, n_y), dtype=np.float64, order='F')
        with Image.open(potential["potential_image"]) as image:
            potential = np.asarray(image.convert("L").getdata(),dtype=np.float64, order='F')
            size = (image.height, image.width)
            #then convert this so that each pixel goes from bound_min to bound_max
            potential = vmin + (potential / 255.0) * (vmax - vmin)
            potential = np.reshape(potential, size, order='F')
            # np.set_printoptions(threshold=np.inf, linewidth=np.inf)
            # print(potential)
            v = potential

    # Case where it is a 2-degree polynomial expression
    elif potential["potential_type"] == "quadratic":
        x_values = np.linspace(xmin, xmax, n_x)
        y_values = np.linspace(ymin, ymax, n_y)
        power,coef = [],[]
        for term in potential["terms"]:
            power.append(term.get("power"))
            coef.append(term.get("coefficient"))
        power_x,power_y = power[0],power[1]
        coef_x,coef_y = coef[0],coef[1]
        for i in range(n_x):
            x = x_values[i]
            for j in range(n_y):
                y = y_values[j]
                v[i, j] = coef_x * x**power_x + coef_y * y**power_y

    else: # XXX | Add a "try" in field-generator to ensure to catch the error if needed
        raise ValueError("Unknown potential type")
    return v

def initialization(jsonfile):
    """!
    @brief Initialization of the matrixes (psi_rPart, psi_iPart and potential) according to the JSON file given in input (at time t=0).

    This function uses the "gaussian" and "potential" functions above.

    @param jsonfile initial JSON file at time t=0

    @return tuple (psi_rPart, psi_iPart, potential) 
    """
    
    with open(jsonfile, "r") as f:
        data = json.load(f)
    space = data["space"]
    n_x = space["x"]["n_x"]
    xmin = space["x"]["xmin"]
    xmax = space["x"]["xmax"]
    n_y = space["y"]["n_y"]
    ymin = space["y"]["ymin"]
    ymax = space["y"]["ymax"]
    pot = data["potential"]
    # Calculus of psi_O(x,y)
    x_values = np.linspace(xmin, xmax, n_x)
    y_values = np.linspace(ymin, ymax, n_y)



    psi_rPart_f = np.zeros((n_x, n_y), dtype=np.float64, order='F')
    psi_iPart_f = np.zeros((n_x, n_y), dtype=np.float64, order='F')
    stockage={}

    for d in data["combination"]:
        param = data["combination"][str(d)]["parameters"]
        x0 = param["x0"]
        y0 = param["y0"]
        kx = param["kx"]
        ky = param["ky"]
        w = param["w"]
        psi_rPart, psi_iPart = gaussian(xmin,xmax,n_x,ymin,ymax,n_y,x0,y0,kx,ky,w)

        # Computes the normalization constant
        A = np.sqrt(norm(psi_rPart, psi_iPart, x_values[1]-x_values[0], y_values[1]-y_values[0]))
        psi_rPart=psi_rPart/A
        psi_iPart=psi_iPart/A
        stockage[str(d)]=(psi_rPart/A,psi_iPart/A,data["combination"][str(d)]["coef"])

# calcul de la somme des gaussiennes pondérée par les coeffs

    for g in stockage:
        (r,i,c)=stockage[g]
        psi_rPart_f+=c*r
        psi_iPart_f+=c*i
# normalisation de la fonction d'onde obtenue si nécessaire
    A = np.sqrt(norm(psi_rPart, psi_iPart, x_values[1]-x_values[0], y_values[1]-y_values[0]))

    # Return the normalized result
    return (psi_rPart/A, psi_iPart/A,potential(xmin,xmax,n_x,ymin,ymax,n_y,pot))


def get_param(jsonfile):
    """!
    @brief Get the parameters of the simulation from the JSON file

    This function extracts the parameters from the JSON file and returns them as a dictionary.

    @param jsonfile initial JSON file at time t=0

    @return Tuple containing the following parameters:
    - n_x: Number of grid points in the x direction
    - xmin: Minimum value in the x direction
    - xmax: Maximum value in the x direction
    - n_y: Number of grid points in the y direction
    - ymin: Minimum value in the y direction
    - ymax: Maximum value in the y direction
    """
    with open(jsonfile, "r") as f:
        data = json.load(f)
    space = data["space"]
    n_x = space["x"]["n_x"]
    xmin = space["x"]["xmin"]
    xmax = space["x"]["xmax"]
    n_y = space["y"]["n_y"]
    ymin = space["y"]["ymin"]
    ymax = space["y"]["ymax"]
    return (n_x,xmin,xmax,n_y,ymin,ymax)



def main():
    if len(sys.argv) < 2:
        print("Usage: python3 utilities.py file.json")
        sys.exit(1)

    filename = sys.argv[1]

    ##
    ##

    with open(filename, "r") as f:
        data = json.load(f)
    space = data["space"]
    n_x = space["x"]["n_x"]
    xmin = space["x"]["xmin"]
    xmax = space["x"]["xmax"]
    n_y = space["y"]["n_y"]
    ymin = space["y"]["ymin"]
    ymax = space["y"]["ymax"]
    dx = ((xmax - xmin)/(n_x-1))
    dy = ((ymax - ymin)/(n_y-1))

    ##
    ##

    psi_rPart, psi_iPart, v = initialization(filename)
    print(f"Potential: {v}")
    print(norm(psi_rPart,psi_iPart,dx,dy))


if __name__ == '__main__':
    main()



# Use: python3 src/utilities.py json/examples/2D-HO.json