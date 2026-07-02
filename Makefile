.PHONY: demo test clean

demo:
	python3 src/classify_tasks.py
	python3 src/analyze_results.py

test:
	python3 -m unittest discover -s tests

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__
