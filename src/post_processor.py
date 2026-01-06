#!/opt/venv/bin/ python3

"""Provides useful functions that the post-processor will use to generate VTK images

This file contains the following (useful) functions:
- create_init_image(jsonfile)
- load_vtr(filename)
- create_all_psi_image(runID)
- diff_norm(runID)
"""

# Personal imports
import utilities as utils
import db

# Classical imports
import numpy as np
import matplotlib.pyplot as plt
from multiprocessing import Pool
from pyevtk.hl import gridToVTK
import argparse
import sys
import os
try: # Local problem using Docker (I can't pip install vtk)
    import vtk
except ImportError:
    utils.logger.warning("VTK module not found. Please install it using 'pip install vtk'.")
    # sys.exit(1)
except:
    utils.logger.error("An unexpected error occurred while importing vtk.")
    sys.exit(1)



__author__ = "Lorenzo LUCAS -- ROBLOT"
__copyright__ = "Copyright (c) 2025"
__version__ = "1.0.11"
__email__ = "lorenzo.lucas--roblot@ensiie.eu"


def create_init_image(jsonfile):
    """
    @brief Generates a VTK image at the initial time step (t = 0) from a JSON configuration file.

    This image represents the initial state of the system and is not linked to any RunID or database entry. 
    Use this function only to visualize the system before any time evolution.

    @param jsonfile Path to the JSON file containing the initialization parameters.
    """

    filename = "psi_image_time0"

    (n_x, xmin, xmax, n_y, ymin, ymax) = utils.get_param(jsonfile)
    x = np.linspace(xmin, xmax, n_x, dtype=np.float32)
    y = np.linspace(ymin, ymax, n_y, dtype=np.float32)

    (psi_rPart, psi_iPart, v0) = utils.initialization(jsonfile)
    module = np.sqrt(psi_rPart**2 + psi_iPart**2)

    max_module = np.max(v0)
    z = np.linspace(0.0, max_module, 1, dtype=np.float32)

    gridToVTK("output/vtk_images/" + filename, x, y, z, pointData=
    {
        'psi_rPart': psi_rPart.astype(np.float32).reshape((psi_rPart.shape[0], psi_rPart.shape[1], 1), order='C'),
        'psi_iPart': psi_iPart.astype(np.float32).reshape((psi_iPart.shape[0], psi_iPart.shape[1], 1), order='C'),
        'V0': v0.astype(np.float32).reshape((v0.shape[0], v0.shape[1], 1), order='C'),
        'psi_module': module.astype(np.float32).reshape((module.shape[0], module.shape[1], 1), order='C'),
    })
    utils.logger.info("VTK image %s.vtr generated!" % filename)



def load_vtr(filename):
    """
    @brief Loads a VTK image from a file and visualizes it using VTK.

    This function reads a VTK file, applies a warp transformation to the data, and displays it in a VTK render window.

    @param filename Path to the VTK file to be loaded.
    """
    # Check if the file exists
    if not os.path.isfile(filename):
        utils.logger.error("VTK file not found: %s" % filename)
        return

    # Source
    reader = vtk.vtkXMLRectilinearGridReader()
    reader.SetFileName(filename)
    reader.Update()

    # Warp
    warp = vtk.vtkWarpScalar()
    warp.SetInputConnection(reader.GetOutputPort())
    warp.SetScaleFactor(10.0)

    # Get data
    psi_module_array = reader.GetOutput().GetPointData().GetArray("psi_module")
    min_val, max_val = psi_module_array.GetRange()

    # Mapper
    mapper = vtk.vtkDataSetMapper()
    mapper.SetInputConnection(warp.GetOutputPort())
    mapper.SetScalarModeToUsePointFieldData()
    mapper.SelectColorArray("psi_module")
    mapper.SetScalarRange(min_val, max_val)

    # Actor
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)

    # Renderer
    renderer = vtk.vtkRenderer()
    renderer.AddActor(actor)
    # renderer.SetBackground(0.1, 0.1, 0.2)

    # Window
    renWin = vtk.vtkRenderWindow()
    renWin.AddRenderer(renderer)

    # Interactor
    renderWinInteractor = vtk.vtkRenderWindowInteractor()
    renderWinInteractor.SetRenderWindow(renWin)
    renderWinInteractor.Initialize()

    # Set window size and render
    renWin.SetSize(300, 300)
    renWin.Render()

    # Start interactor loop
    renderWinInteractor.Start()



def create_all_psi_image(runID):
    """
    @brief Generates a sequence of VTK images for all time steps associated with a given RunID.

    The data is provided by the solving(runID) function (or from the database if uncommented).
    Each image represents the state of the wave function at a given time step.

    @param runID Identifier of the simulation to visualize the temporal evolution.
    """

    if not db.exist(runID):
        utils.logger.error("RunID %04d does not exist in the database. Nothing has been done." % runID)
        return

    json, _, v = db.read_input(runID)
    n_x = json["space"]["x"]["n_x"]
    n_y = json["space"]["y"]["n_y"]
    xmin = json["space"]["x"]["xmin"]
    ymin = json["space"]["y"]["ymin"]
    xmax = json["space"]["x"]["xmax"]
    ymax = json["space"]["y"]["ymax"]
    x = np.linspace(xmin, xmax, n_x, dtype=np.float32)
    y = np.linspace(ymin, ymax, n_y, dtype=np.float32)

    dictionnaire = db.read_all_psi(runID)
    max_module = max(np.max(v),max(np.max(d["abs"]) for d in dictionnaire))
    z = np.linspace(0.0, max_module, 1, dtype=np.float32)

    index = 1
    for d in dictionnaire:
        (t, psi_rPart, psi_iPart, module) = d["t"], d["rPart"], d["iPart"], d["abs"]
        filename = "psi_image_runID%04d_frame%05d" % (runID, index)
        index += 1
        gridToVTK("output/vtk_images/" + filename, x, y, z, pointData=
        {
            'psi_rPart': psi_rPart.astype(np.float32).reshape((psi_rPart.shape[0], psi_rPart.shape[1], 1), order='C'),
            'psi_iPart': psi_iPart.astype(np.float32).reshape((psi_iPart.shape[0], psi_iPart.shape[1], 1), order='C'),
            'psi_module': module.astype(np.float32).reshape((module.shape[0], module.shape[1], 1), order='C'),
        })
        
        utils.logger.debug("VTK image %s.vtr generated!" % filename)
    utils.logger.info("VTK images for runID %d generated!" % runID)



def diff_norm(runID):
    """!
    @brief Check the stability of the wave function with a plot.

    It creates a plot using Matplotlib representing |norm - 1| as a function of time.
    The wave function is considered stable if it is close to 0.

    @param runID Identifier of the simulation.
    """
    # Get the dx and dy steps
    json, _, _ = db.read_input(runID)
    n_x = json["space"]["x"]["n_x"]
    n_y = json["space"]["y"]["n_y"]
    xmin = json["space"]["x"]["xmin"]
    ymin = json["space"]["y"]["ymin"]
    xmax = json["space"]["x"]["xmax"]
    ymax = json["space"]["y"]["ymax"]
    dx, dy = (xmax - xmin) / n_x, (ymax - ymin) / n_y

    # Read all the psi and module values
    dictionnaire = db.read_all_psi(runID)
    l = len(dictionnaire)
    times = np.empty(l)
    norms = np.empty(l)

    for i, d in enumerate(dictionnaire):
        times[i] = d["t"]
        norme = utils.norm(d["rPart"], d["iPart"], dx, dy)
        norms[i] = abs(norme - 1)

    # Generate the plot
    plt.figure(figsize=(10, 5))
    plt.plot(times, norms, label='abs(||psi|| - 1)', color='blue')
    plt.xlabel("Temps")
    plt.ylabel("abs(||psi|| - 1)")
    plt.title("Évolution de abs(||psi|| - 1) au cours du temps")
    plt.ylim(0, norms.max() + norms.max() * 0.5)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("output/norm_graphics/graphic_runID%04d.png" % runID)
    utils.logger.info("The plot [graphic_runID%04d.png] have been generated!" % runID)
    # plt.show()



def diff_norm_multiprocessing(runID):
    """!
    @brief Check the stability of the wave function with a plot using multiprocessing.

    It creates a plot using Matplotlib representing |norme - 1| as a function of time.
    The wave function is considered stable if it is close to 0.

    @param runID Identifier of the simulation.
    """
    # Get the dx and dy steps
    json, _, _ = db.read_input(runID)
    n_x = json["space"]["x"]["n_x"]
    n_y = json["space"]["y"]["n_y"]
    xmin = json["space"]["x"]["xmin"]
    ymin = json["space"]["y"]["ymin"]
    xmax = json["space"]["x"]["xmax"]
    ymax = json["space"]["y"]["ymax"]
    dx, dy = (xmax - xmin) / n_x, (ymax - ymin) / n_y

    # Read all the psi and module values
    dictionnaire = db.read_all_psi(runID)
    l = len(dictionnaire)
    times = np.empty(l)
    norms = np.empty(l)
    
    # Create a pool of workers
    p = Pool(8)
    results = p.starmap(utils.norm, [(d["rPart"], d["iPart"], dx, dy) for d in dictionnaire])
    
    for i in range(len(results)):
        t = dictionnaire[i]["t"]
        norme = results[i]
        times.append(t)
        norms.append(abs(norme - 1))

    # Generate the plot
    plt.figure(figsize=(10, 5))
    plt.plot(times, norms, label='abs(||psi|| - 1)', color='blue')
    plt.xlabel("Temps")
    plt.ylabel("abs(||psi|| - 1)")
    plt.title("Évolution de abs(||psi|| - 1) au cours du temps")
    plt.ylim(0, max(norms) + max(norms) * 1.01)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("output/norm_graphics/graphic_runID%04d.png" % runID)
    # plt.show()



def main():
    # Create the parser for UI with the terminal
    parser = argparse.ArgumentParser(
        description="Post-processing tool for VTK image generation."
    )

    # Add arguments
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-l", "--load", action="store_true", help="Load VTK image from a vtr file")
    group.add_argument("-r", "--runID", type=int, help="Generate all the VTK images corresponding to the runID")

    parser.add_argument("-n", "--name", type=str, help="Name of the VTK image to be loaded")
    parser.add_argument("--plot", action="store_true", help="Generate a plot of the norm evolution (requires -r)")
    parser.add_argument("--vtk", action="store_true", help="Generate VTK images for the runID (requires -r)")
    parser.add_argument('--debug', action='store_true', help='Enable debug logs')
    parser.add_argument("-m", "--multiprocessing", action="store_true", help="Generate VTK images for the runID using multiprocessing (requires -r)")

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

    # --plot and --vtk require --runID
    if (args.plot or args.vtk) and args.runID is None:
        parser.error("\033[31m--plot and --vtk require --runID to be specified.\033[0m")

    # Choose the action based on the arguments/options
    if args.load:
        if args.name is not None:
            load_vtr(args.name)
        else:
            utils.logger.warning("No name specified for the VTK image to be loaded.")
            utils.logger.warning("Opening the default named one ('output/vtk_images/psi_image_time0.vtr').")
            load_vtr("output/vtk_images/psi_image_time0.vtr")
    elif args.runID is not None:
        if args.plot:
            if args.multiprocessing:
                utils.logger.warning("Not implemented yet!")
                # diff_norm_multiprocessing(args.runID)
            else:
                diff_norm(args.runID)
        if args.vtk:
            create_all_psi_image(args.runID)
        if not args.plot and not args.vtk:
            utils.logger.warning("No action specified. Use -p for plot or -v for VTK image generation.")



if __name__ == '__main__':
    main()


# Use cases: 
# python3 src/post_processor.py -r 1 --plot --vtk --debug
# python3 src/post_processor.py -i json/examples/2D-HO.json
# python3 src/post_processor.py -l --name output/vtk_images/psi_image_runID0001_frame00130.vtr 