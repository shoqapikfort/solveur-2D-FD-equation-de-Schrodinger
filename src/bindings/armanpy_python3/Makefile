all: bindings

bindings: ## Builds the Python Bindings
	python3 setup.py build
	python3 setup.py install --user
	rm -f prsa_solver.o

.PHONY: all bindings

clean:
	rm -rf build
	rm -rf dist
	rm -rf package_prsa_solver_prsa.egg-info
	rm -rf __pycache__
	rm -rf prsa_solver_wrap.cpp
	rm -rf prsa_solver.py
