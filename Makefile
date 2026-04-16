.PHONY: install run debug clean lint

install:
	pip install -e .

run:
	python3 a_maze_ing.py config.txt

build:
	pip install build
	python3 -m build

debug:
	python3 -v a_maze_ing.py config.txt

clean:
	rm -rf build/ dist/ *.egg-info/ mazegen/*.egg-info/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -f maze_output.txt

lint:
	flake8 mazegen/ft_config_parser.py mazegen/ft_generator.py \
		mazegen/ft_solver.py mazegen/ft_colors.py \
		mazegen/ft_visualizer.py a_maze_ing.py
	mypy --strict mazegen/ft_config_parser.py mazegen/ft_generator.py \
		mazegen/ft_solver.py mazegen/ft_colors.py \
		mazegen/ft_visualizer.py a_maze_ing.py
