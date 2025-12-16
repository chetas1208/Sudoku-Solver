PYTHON := python
ifneq (,$(wildcard ../.venv/bin/python))
    PYTHON := ../../.venv/bin/python
endif

.PHONY: run clean

# Run backend
run:
	@cd src && $(PYTHON) -B main.py

clean:
	rm -rf src/data/sudoku src/data/emnist src/data/printed src/logger/logfile.log src/model/model.pth

%:
	@cd src && $(PYTHON) -B main.py $*