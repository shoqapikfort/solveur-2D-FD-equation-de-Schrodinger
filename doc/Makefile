DINC_CPP = ../src/bindings
DSRC_CPP = ../src/bindings
DSRC_PYTHON = ../src # XXX | Terminer la configuration pour ajouter les docstrings

SRC = $(wildcard $(DSRC_CPP)/*.cpp) # all source files
INC = $(wildcard $(DINC)/*.h) # all include files

all: doc

doc:
	@doxygen
	@open html/index.html

.PHONY: all doc
clean:
	rm -rf html
	rm -rf latex
