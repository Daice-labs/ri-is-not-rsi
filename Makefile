PYTHON ?= python3
export SOURCE_DATE_EPOCH := 1791849600
export FORCE_SOURCE_DATE := 1

.PHONY: check pdf figures clean
check:
	$(PYTHON) tools/verify_package.py
	$(PYTHON) tools/verify_results.py
	$(PYTHON) tools/verify_manuscript.py

pdf:
	$(PYTHON) tools/build_manuscript.py paper/manuscript_body.md paper/main.tex paper/source_v8_counts.json
	cd paper && pdflatex -interaction=nonstopmode -halt-on-error main.tex
	cd paper && pdflatex -interaction=nonstopmode -halt-on-error main.tex
	cd paper && pdflatex -interaction=nonstopmode -halt-on-error main.tex
	cp paper/main.pdf paper/RI_Is_Not_RSI.pdf

figures:
	$(PYTHON) tools/build_figures.py

clean:
	rm -f paper/main.aux paper/main.log paper/main.out paper/main.pdf
