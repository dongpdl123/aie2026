.PHONY: venv activate install clean agent01 agent02 agent03 agents agents-stop test-health test-tools test-agent1 test-agent2 test-agent3 test-all mcp mcp-stop

VENV := .venv
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

venv:
	python3.13 -m venv $(VENV)
	@echo "Virtual environment created at $(VENV)/"
	@echo "Run: source $(VENV)/bin/activate"

install: venv
	$(PYTHON) -m pip install --upgrade pip
	@if [ -f requirements.txt ]; then $(PYTHON) -m pip install -r requirements.txt; fi
	$(PYTHON) -m pip install groq

clean:
	rm -rf $(VENV)
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -name "*.pyc" -delete

lab:
	.venv/bin/jupyter-lab

freeze:
	.venv/bin/pip freeze > requirements.txt

app:
	.venv/bin/python app.py

# ── Bài 11: MCP Server ─────────────────────────────────────────────────────

mcp:
	@echo "🚀 MCP Server XYZBank → http://127.0.0.1:8765/mcp"
	.venv/bin/python mcp_server_xyzbank.py

mcp-stop:
	@echo "🛑 Dừng MCP Server (port 8765)..."
	@lsof -ti:8765 | xargs kill -9 2>/dev/null || echo "Không có server nào đang chạy"

mcp-inspector:
	npx @modelcontextprotocol/inspector http://127.0.0.1:8765/mcp

# ── Bài 09: Multi-Agent Services ───────────────────────────────────────────

agent01:
	@echo "🏢 Agent 01 — BĐS đang chạy tại http://localhost:8001"
	@echo "   Docs: http://localhost:8001/docs"
	.venv/bin/uvicorn services.agent01_bds.app:app --port 8001 --reload

agent02:
	@echo "🍜 Agent 02 — HKD đang chạy tại http://localhost:8002"
	@echo "   Docs: http://localhost:8002/docs"
	.venv/bin/uvicorn services.agent02_hkd.app:app --port 8002 --reload

agent03:
	@echo "🎯 Agent 03 — Supervisor đang chạy tại http://localhost:8003"
	@echo "   Docs: http://localhost:8003/docs"
	@echo "   Gọi Agent 01 & 02 qua HTTP (USE_HTTP_MODE=true)"
	USE_HTTP_MODE=true .venv/bin/uvicorn services.agent03_supervisor.app:app --port 8003 --reload

# Chạy cả 3 services song song (nền), ghi log ra agents.log
agents:
	@echo "🚀 Khởi động 3 agent services..."
	@echo "   Agent 01 → :8001 | Agent 02 → :8002 | Agent 03 → :8003"
	@echo "   Log: agents.log | Dừng: make agents-stop"
	.venv/bin/uvicorn services.agent01_bds.app:app --port 8001 >> agents.log 2>&1 & \
	.venv/bin/uvicorn services.agent02_hkd.app:app --port 8002 >> agents.log 2>&1 & \
	USE_HTTP_MODE=true .venv/bin/uvicorn services.agent03_supervisor.app:app --port 8003 >> agents.log 2>&1 & \
	echo "PID: $$!" && echo "Agents đang khởi động, xem log: tail -f agents.log"

agents-stop:
	@echo "🛑 Dừng tất cả agent services..."
	@lsof -ti:8001,8002,8003 | xargs kill -9 2>/dev/null || echo "Không có service nào đang chạy"

# ── Test scripts ────────────────────────────────────────────────────────────

test-health:
	.venv/bin/python test_agents.py --health

test-tools:
	.venv/bin/python test_agents.py --tools

test-agent1:
	.venv/bin/python test_agents.py --agent 1

test-agent2:
	.venv/bin/python test_agents.py --agent 2

test-agent3:
	.venv/bin/python test_agents.py --agent 3

test-all:
	.venv/bin/python test_agents.py --all

test-nb:
	@echo "📓 Mở notebook test (Bài 10) trong Jupyter Lab..."
	.venv/bin/jupyter-lab notebooks/10_test_agents.ipynb