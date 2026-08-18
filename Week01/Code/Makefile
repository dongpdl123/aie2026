create_env:
	python3.13 -m venv .venv

install:
	.venv/bin/pip install -r requirements.txt

freeze:
	.venv/bin/pip freeze > requirements.txt

lab:
	.venv/bin/jupyter-lab

test:
	.venv/bin/python test_openai.py
# 	.venv/bin/python test_gemini.py
	.venv/bin/python test_anthropic.py