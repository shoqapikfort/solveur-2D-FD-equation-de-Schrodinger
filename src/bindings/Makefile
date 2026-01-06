# path variables
DINC = .
DOBJ = obj
DBIN = ../../bin

# files variables
SRC = $(wildcard *.cpp) # all source files
SRC := $(filter-out $(TEST_TARGET).cpp, $(SRC)) # except the test
OBJ = $(SRC:%.cpp=$(DOBJ)/%.o) # all object files made from all the source files in SRC variable

all: $(DBIN)/$(TARGET)

# rule to make the main binary
$(DBIN)/$(TARGET): $(OBJ)
	$(CXX) $^ -o $@ -L$(MACLIB) $(LDFLAGS)

# rule to make object files without the one related to testing
$(DOBJ)/%.o: %.cpp $(wildcard $(DINC)/%.h)
ifneq ($*, $(TEST_TARGET))
	$(CXX) $(CXXFLAGS) -I$(DINC) -I$(MACINC) -c $< -o $@
endif

.PHONY: all clean

clean:
	rm -vf $(OBJ)
	rm -vf $(DBIN)/$(TARGET)
	rm -vf out/*
