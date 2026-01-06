export CXX= g++

# flags variables
export CXXFLAGS = -std=c++11 -Wall -Wextra -Werror -O2
export LDFLAGS = -larmadillo
export MACLIB = /opt/homebrew/Cellar/armadillo/14.4.1/lib
export MACINC = /opt/homebrew/include

# target variables
export TARGET = main
export TEST_TARGET = tests

.PHONY: build
build: ## Builds the project (default)
	$(MAKE) -C src/bindings
	$(MAKE) -C src/bindings/armanpy_python3

.PHONY: all 
all: build doc ## Calls 'build' and 'doc' at the same time

.PHONY: help
help: ## Show make options available
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

.PHONY: clean_build
clean_build: ## Cleans what the 'build' command creates
	$(MAKE) -C src clean

.PHONY: test
test: ## Makes the tests of the project
	$(MAKE) -C src/bindings/test
	$(MAKE) -C src/bindings/armanpy_python3

.PHONY: clean_test
clean_test: ## Cleans what the 'test' command creates
	$(MAKE) -C src/bindings/test clean

.PHONY: doc
doc: ## Compiles the documentation of the project
	$(MAKE) -C doc

.PHONY: clean_doc
clean_doc: ## Cleans the documentation
	$(MAKE) -C doc clean

.PHONY: style
style: ## Styles the code with astyle
	./astyle/astyle.sh

.PHONY: bindings
bindings: ## Builds the Python Bindings
	$(MAKE) -C src/bindings/armanpy_python3

.PHONY: clean_bindings
clean_bindings: ## Cleans the bindings
	$(MAKE) -C src/bindings/armanpy_python3 clean

.PHONY: clean
clean: ## Cleans everything
	$(MAKE) -C src/bindings clean
	$(MAKE) -C doc clean
	$(MAKE) -C src/bindings/test clean
	$(MAKE) -C src/bindings/armanpy_python3 clean
