REF ?= agent/storm-day-refund
SLUG = $(subst /,-,$(REF))
SPEC = python3 tools/spectrace_lite.py

.PHONY: test recover matrix protect demo demo-reset releases orphan-counts

test:
	python3 -m pytest -q

recover:
	$(SPEC) recover --replay trace/recovered/$(SLUG)

matrix:
	$(SPEC) matrix

protect:
	$(SPEC) protect check

demo:
	bash demo/run-demo.sh $(REF)

demo-reset:
	bash demo/reset.sh

releases:
	bash demo/build-releases.sh

orphan-counts:
	bash demo/orphan-counts.sh
