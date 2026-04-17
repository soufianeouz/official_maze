run:
	python3 a_maze_ing.py config.txt

install:
	pip install -r requirements.txt

debug:
	python3 -m pdb a_maze_ing.py config.txt

clean:
	rm -rf build/ dist/ *.egg-info/ mazegen/*.egg-info/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -f maze_output.txt

lint:
	flake8 . && mypy . --warn-return-any \
	--warn-unused-ignores \
	--ignore-missing-imports \
	--disallow-untyped-defs \
	--check-untyped-defs

.PHONY: install run debug clean lint