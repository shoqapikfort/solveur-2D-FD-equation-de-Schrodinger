# PRSA24 

2D-FD solver for the time-dependent non-relativistic Schrödinger equation project

## Installation

To use this project, you will need:
- **C++11**:
  - [**Armadillo**](<https://arma.sourceforge.net>);
  - [**Boost**](<https://www.boost.org>);
  - [**CxxTest**](<https://github.com/CxxTest/cxxtest>);
- [**Python3**](<https://www.python.org>) (3.10>=):
  - [**matplotlib**](<https://pypi.org/project/matplotlib/>);
  - [**NumPy**](<https://numpy.org>);
  - [**PIL**](<https://he-arc.github.io/livre-python/pillow/index.html>);
  - [**pyevtk**](<https://pypi.org/project/pyevtk/>);
  - [**PyMongo**](<https://api.mongodb.com/python/current/>);
  - [**setuptools**](<https://pypi.org/project/setuptools/>);
  - [**socket**](<https://docs.python.org/fr/3/library/socket.html>);
  - [**vtk**](<https://pypi.org/project/vtk/>);
- [**Swig**](<https://swig.org>);
- [**MongoDB**](<https://www.mongodb.com>);
- [**Paraview**](<https://www.paraview.org>);
- [**vtk**](<https://www.vtk.org>);

- [**Doxygen**](<https://www.doxygen.nl/download.html>) to generate documentation.

## Prerequisites

To register the information in the Mongo database, it is necessary to create a user `user0` with the password `pwd0` in a database called `prsa_db`.

## Compilation

To be able to use the solver, please execute the following command:
```bash
make bindings
```

For more information about the Makefile:
```bash
make help
```


## Usage

### Field Generator

The field generator generates the initial state, the mesh and the potential from a `.json` file. Here are the 3 options available.

- Save the initialization in the database from a JSON configuration file:

```bash
python3 src/field_generator.py -s path/to/file.json
```

- Generate a VTK image at the initial time step ($t = 0$) from a JSON configuration file:

```bash
python3 src/field_generator.py -t path/to/file.json
```

- List the RunIDs already used and saved in the database (useful to know if a RunID is available or not):

```bash
python3 src/field_generator.py -l
```

### Solver

The solver solves the situation described in the JSON file saved in the database by the field generator. It saves the values in the database.

- Solve the situation that correspond to a runID (here, RunID = 1):

```bash
python3 src/solver.py -r 1
```

- Solve the situation that correspond to a runID and print the norm of all the saved values of psi (here, RunID = 1):

```bash
python3 src/solver.py -r 1 --debug
```

### Post Processor

- Load a previsualisation using VTK of a `.vtr` file:

```bash
python3 src/post_processor.py -l --name path/to/file.vtr
```

- Generates a sequence of VTK images for all time steps associated with a given RunID (here, RunID = 1) (all the informations are in the database)

```bash
python3 src/post_processor.py -r 1 --vtk
```

- Check the stability of the wave function by generating a Matplotlib plot (here, RunID = 1)

```bash
python3 src/post_processor.py -r 1 --plot
```

- Do the two previous commands at the same time and show debug logs (here, RunID = 1)

```bash
python3 src/post_processor.py -r 1 --plot --vtk --debug
```


## Presentation

Please refer to `pres/index.html`.


## Contact

- Fangio (`fangio@shoqapikfort.com`)
- Lorenzo Lucas -- Roblot (`lorenzo.lucas--roblot@ensiie.eu`)
- Joël Moronnoz (`joel.moronnoz@ensiie.eu`)


## Acknowledgments

- [Mr Dubrayn deposit containing the subject and the template `remark.js`](https://github.com/dubrayn/dubrayn.github.io)
