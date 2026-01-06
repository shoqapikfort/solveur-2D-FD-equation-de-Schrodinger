import numpy
from setuptools import setup, Extension

module1 = Extension('_prsa_solver',
                    include_dirs = ['./include/armanpy/', "/opt/homebrew/Cellar/armadillo/14.4.1/include/", "/opt/homebrew/Cellar/boost/1.87.0_1/include", numpy.get_include()],
                    libraries = ['m', 'z', 'armadillo', '/opt/homebrew/Cellar/armadillo/14.4.1/lib', '/opt/homebrew/Cellar/boost/1.87.0_1//lib'],
                    extra_compile_args=['-std=c++11'],
                    extra_link_args=['-L/opt/homebrew/Cellar/armadillo/14.4.1/lib', '-L/opt/homebrew/Cellar/boost/1.87.0_1/lib', '-larmadillo'], # Mon ajout sinon error
                    sources = ['prsa_solver.i', '../solver.cpp'],
                    swig_opts = ["-c++", "-Wall", "-I.", "-I./include/armanpy/"])

setup (name = 'package_prsa_solver',
       py_modules = ['prsa_solver'],
       version = '1.0',
       description = 'This is a test package to use Solver class',
       ext_modules = [module1])
