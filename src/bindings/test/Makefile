# test flags variable
TFLAGS = --error-printer

# path variables
DSRC = ..
DINC = ..
DOBJ = ../obj
DBIN = ../../../bin

# files variables
TEST = $(wildcard *.h) # all test files
OBJ_TO_TEST = $(TEST:test_%.h=$(DOBJ)/%.o) # all objects to test

all: $(DBIN)/$(TEST_TARGET)

# rule to make the test binary
$(DBIN)/$(TEST_TARGET): $(DOBJ)/$(TEST_TARGET).o $(OBJ_TO_TEST)
	$(CXX) $^ -o $@ -L$(MACLIB) $(LDFLAGS)

# rule to make the test source file with cxxtestgen
$(DSRC)/$(TEST_TARGET).cpp: $(TEST)
	cxxtestgen $(TFLAGS) -o $@ $^

# rule to make object files
$(DOBJ)/%.o: $(DSRC)/%.cpp $(wildcard $(DINC)/%.h)
	$(CXX) $(CXXFLAGS) -I$(DINC) -I$(MACINC) -c $< -o $@

.PHONY: all clean

clean:
	rm -vf $(DSRC)/$(TEST_TARGET).cpp # remove test source file
	rm -vf $(DOBJ)/$(TEST_TARGET).o # remove all objects related to testing
	rm -vf $(DBIN)/$(TEST_TARGET) # remove test binary
