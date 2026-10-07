install:
	pip install -r requirements.txt

run:
	python -m uvicorn app.main:app --reload

test:
	pytest -q

format:
	python -m compileall app tests