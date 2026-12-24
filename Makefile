# Copyright (c) 2026 xllc contributors
# SPDX-License-Identifier: MIT OR Apache-2.0

XLLC ?= xllc
CLANG ?= $(if $(LLVM_BIN),$(LLVM_BIN)/)clang
export XLLC LLVM_BIN CLANG

.PHONY: test abi audit suggest measure compare

# The audit commands share scratch objects, so run them in sequence even under -j.
test: abi
	python3 -B tests/routine.py
	python3 -B tests/symbols.py
	python3 -B tests/bindings_audit.py
	$(MAKE) audit
	$(MAKE) suggest
	$(MAKE) measure

abi:
	python3 -B tests/libc_tests.py

audit:
	@mkdir -p build
	python3 -B tools/bindings-audit.py --clang "$$CLANG" >build/string-first.json
	python3 -B tools/bindings-audit.py --clang "$$CLANG" >build/string-second.json
	cmp build/string-first.json build/string-second.json
	@python3 -c 'import json; print("Identical reports", json.load(open("build/string-first.json"))["counts"])'

suggest:
	@mkdir -p build
	python3 -B tools/bindings-audit.py --clang "$$CLANG" --suggest --json >build/string-suggestions.json
	python3 -B tools/bindings-audit.py --compare build/string-suggestions.json

measure:
	python3 -B tools/measure_bindings.py "$$CLANG"

# The extraction check uses the original Git objects, independent of working tree edits.
compare:
	python3 -B tools/compare_snapshot.py "$(XLLC_SOURCE)"
