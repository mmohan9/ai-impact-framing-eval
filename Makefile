.PHONY: demo test clean compare-models

demo:
	python3 src/classify_tasks.py
	python3 src/analyze_results.py
	python3 model_welfare_framing_probe/src/probe_model_welfare.py
	python3 model_welfare_framing_probe/src/analyze_model_welfare.py

compare-models:
	python3 src/compare_model_outputs.py
	python3 model_welfare_framing_probe/src/compare_model_welfare.py

test:
	python3 -m unittest discover -s tests

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__
