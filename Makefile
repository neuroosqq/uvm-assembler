PYTHON ?= python

.PHONY: test asm vm

test:
	$(PYTHON) -m unittest discover -s tests -t .

asm:
	$(PYTHON) -m src.asm_cli $(ARGS)

vm:
	$(PYTHON) -m src.vm_cli $(ARGS)