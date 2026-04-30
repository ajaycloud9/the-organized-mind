# ─────────────────────────────────────────────────────────────────────────────
#  The Organised Mind — Makefile
#  Usage: make <target>
#
#  Workflow:
#    make install     → install all dependencies (Python + Node)
#    make test        → run full pytest suite (zero API calls, ~0.2s)
#    make lint        → static checks on Python code
#    make sync        → manually trigger data sync (Fitbit + calendar)
#    make ai-run      → manually trigger AI content generation
#    make deploy      → restart PM2 dashboard process
#    make dev         → watch logs live after deploy
#    make status      → health check: PM2 + server ping + data age
#    make logs        → tail all runtime logs
#    make iteration   → full cycle: test → ai-run → deploy → status
# ─────────────────────────────────────────────────────────────────────────────

# Paths
ROOT        := $(shell pwd)
AI_DIR      := $(ROOT)/ai
DASH_DIR    := $(ROOT)/dashboard
VENV_PYTHON := $(AI_DIR)/.venv/bin/python
PM2_NAME    := organized-mind-dashboard

# Colours (fall back gracefully in non-colour terminals)
BOLD  := \033[1m
GREEN := \033[32m
CYAN  := \033[36m
YELLOW:= \033[33m
RED   := \033[31m
RESET := \033[0m

.DEFAULT_GOAL := help

.PHONY: help install install-python install-node \
        test lint \
        sync ai-run \
        deploy restart dev \
        status logs \
        iteration clean \
        screenshot gallery kiosk-reload kiosk-deploy

# ─────────────────────────────────────────────────────────────────────────────
#  HELP
# ─────────────────────────────────────────────────────────────────────────────

help:
	@echo ""
	@echo "$(BOLD)The Organised Mind$(RESET)"
	@echo ""
	@echo "  $(CYAN)make install$(RESET)      Install Python + Node dependencies"
	@echo "  $(CYAN)make test$(RESET)         Run full pytest suite (fast, offline)"
	@echo "  $(CYAN)make lint$(RESET)         Static analysis on Python code"
	@echo ""
	@echo "  $(CYAN)make sync$(RESET)         Pull live Fitbit + calendar → data.json"
	@echo "  $(CYAN)make ai-run$(RESET)       Run AI generator → ai-data.json"
	@echo ""
	@echo "  $(CYAN)make deploy$(RESET)       Restart the PM2 dashboard process"
	@echo "  $(CYAN)make dev$(RESET)          Deploy then stream logs (Ctrl+C to exit)"
	@echo "  $(CYAN)make status$(RESET)       Show PM2 status + server health + data age"
	@echo "  $(CYAN)make logs$(RESET)         Tail all runtime logs"
	@echo ""
	@echo "  $(CYAN)make iteration$(RESET)    test → ai-run → deploy → status  (full cycle)"
	@echo "  $(CYAN)make clean$(RESET)        Remove Python cache files"
	@echo ""
	@echo "  $(CYAN)make screenshot$(RESET)   Take a screenshot of the kiosk tablet"
	@echo "  $(CYAN)make gallery$(RESET)      Capture all 6 tabs → docs/screenshots/"
	@echo "  $(CYAN)make kiosk-reload$(RESET) Clear cache + reload tablet browser"
	@echo "  $(CYAN)make kiosk-deploy$(RESET) Deploy → sync → reload tablet → screenshot"
	@echo ""

# ─────────────────────────────────────────────────────────────────────────────
#  INSTALL
# ─────────────────────────────────────────────────────────────────────────────

install: install-python install-node
	@echo "$(GREEN)✓ All dependencies installed$(RESET)"

install-python:
	@echo "$(BOLD)Installing Python dependencies (uv)...$(RESET)"
	cd $(AI_DIR) && uv sync --all-groups
	@echo "$(GREEN)✓ Python venv ready$(RESET)"

install-node:
	@echo "$(BOLD)Installing Node dependencies (npm)...$(RESET)"
	cd $(DASH_DIR) && npm install --silent
	@echo "$(GREEN)✓ Node modules ready$(RESET)"

# ─────────────────────────────────────────────────────────────────────────────
#  TEST
# ─────────────────────────────────────────────────────────────────────────────

test:
	@echo "$(BOLD)Running test suite...$(RESET)"
	cd $(AI_DIR) && uv run pytest tests/ -v --tb=short
	@echo "$(GREEN)✓ All tests passed$(RESET)"

test-quiet:
	@echo "$(BOLD)Running tests (summary only)...$(RESET)"
	cd $(AI_DIR) && uv run pytest tests/ -q --tb=short

# ─────────────────────────────────────────────────────────────────────────────
#  LINT
# ─────────────────────────────────────────────────────────────────────────────

lint:
	@echo "$(BOLD)Static analysis...$(RESET)"
	@cd $(AI_DIR) && uv run python -m py_compile \
		ai-sync.py \
		claude_client.py \
		prompt_loader.py \
		seen_lists.py \
		weather.py \
		generators/quote.py \
		generators/word.py \
		generators/focus.py \
		generators/health.py \
		generators/signal.py \
		generators/movie.py \
		generators/book.py \
		generators/restaurant.py && \
		echo "$(GREEN)✓ All Python files compile cleanly$(RESET)"

# ─────────────────────────────────────────────────────────────────────────────
#  DATA SYNC  (manual triggers — normally run by cron at 6am)
# ─────────────────────────────────────────────────────────────────────────────

sync:
	@echo "$(BOLD)Fetching Fitbit + calendar → data.json...$(RESET)"
	cd $(DASH_DIR) && node sync.js
	@echo "$(GREEN)✓ data.json updated$(RESET)"

ai-run:
	@echo "$(BOLD)Running AI generator → ai-data.json...$(RESET)"
	cd $(AI_DIR) && $(VENV_PYTHON) ai-sync.py
	@echo ""
	@echo "$(GREEN)✓ ai-data.json written$(RESET)"
	@echo "$(CYAN)  Generated at: $(shell python3 -c "import json; d=json.load(open('$(AI_DIR)/output/ai-data.json')); print(d.get('generated_at','unknown'))" 2>/dev/null)$(RESET)"

# ─────────────────────────────────────────────────────────────────────────────
#  DEPLOY  (PM2)
# ─────────────────────────────────────────────────────────────────────────────

deploy:
	@echo "$(BOLD)Restarting PM2 process '$(PM2_NAME)'...$(RESET)"
	@if pm2 describe $(PM2_NAME) > /dev/null 2>&1; then \
		pm2 restart $(PM2_NAME); \
		echo "$(GREEN)✓ Restarted$(RESET)"; \
	else \
		echo "$(YELLOW)Process not found — starting fresh...$(RESET)"; \
		pm2 start $(DASH_DIR)/server.js --name $(PM2_NAME); \
		echo "$(GREEN)✓ Started$(RESET)"; \
	fi
	@pm2 save --force > /dev/null 2>&1
	@sleep 1
	@$(MAKE) --no-print-directory _health-check

dev: deploy
	@echo "$(CYAN)Streaming logs — Ctrl+C to exit$(RESET)"
	@pm2 logs $(PM2_NAME) --lines 20

restart: deploy

# ─────────────────────────────────────────────────────────────────────────────
#  STATUS & LOGS
# ─────────────────────────────────────────────────────────────────────────────

status:
	@echo ""
	@echo "$(BOLD)── PM2 ──────────────────────────────────────$(RESET)"
	@pm2 describe $(PM2_NAME) 2>/dev/null | grep -E "name|status|uptime|pid|restart" | sed 's/^/  /'
	@echo ""
	@echo "$(BOLD)── Server health ────────────────────────────$(RESET)"
	@$(MAKE) --no-print-directory _health-check
	@echo ""
	@echo "$(BOLD)── Data freshness ───────────────────────────$(RESET)"
	@$(VENV_PYTHON) $(ROOT)/scripts/data_freshness.py
	@echo ""

logs:
	@echo "$(BOLD)Runtime logs (Ctrl+C to exit)$(RESET)"
	@echo ""
	@tail -f /tmp/sync.log /tmp/ai-sync.log 2>/dev/null & \
	 pm2 logs $(PM2_NAME) --lines 30

_health-check:
	@if curl -sf http://localhost:3000/health > /dev/null 2>&1; then \
		echo "$(GREEN)  ✓ http://localhost:3000 — online$(RESET)"; \
	else \
		echo "$(RED)  ✗ http://localhost:3000 — not responding$(RESET)"; \
	fi

# ─────────────────────────────────────────────────────────────────────────────
#  FULL ITERATION CYCLE
# ─────────────────────────────────────────────────────────────────────────────

iteration:
	@echo ""
	@echo "$(BOLD)════════════════════════════════════════════$(RESET)"
	@echo "$(BOLD) Iteration cycle$(RESET)"
	@echo "$(BOLD)════════════════════════════════════════════$(RESET)"
	@echo ""
	@echo "$(CYAN)Step 1/3 — Tests$(RESET)"
	@$(MAKE) --no-print-directory test-quiet
	@echo ""
	@echo "$(CYAN)Step 2/3 — AI content generation$(RESET)"
	@$(MAKE) --no-print-directory ai-run
	@echo ""
	@echo "$(CYAN)Step 3/3 — Deploy$(RESET)"
	@$(MAKE) --no-print-directory deploy
	@echo ""
	@echo "$(BOLD)════════════════════════════════════════════$(RESET)"
	@$(MAKE) --no-print-directory status
	@echo "$(GREEN)$(BOLD)✓ Iteration complete$(RESET)"
	@echo ""

# ─────────────────────────────────────────────────────────────────────────────
#  CLEAN
# ─────────────────────────────────────────────────────────────────────────────

clean:
	@echo "$(BOLD)Cleaning Python cache...$(RESET)"
	find $(AI_DIR) -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; true
	find $(AI_DIR) -name "*.pyc" -delete 2>/dev/null; true
	find $(AI_DIR) -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null; true
	@echo "$(GREEN)✓ Clean$(RESET)"

# ─────────────────────────────────────────────────────────────────────────────
#  KIOSK (Samsung Tab via Fully Kiosk Browser)
#  Tablet IP: 10.0.0.69, REST API port: 2323, password: 1234
# ─────────────────────────────────────────────────────────────────────────────

KIOSK_IP      := 10.0.0.69
KIOSK_PORT    := 2323
KIOSK_PASS    := 1234
KIOSK_API     := http://$(KIOSK_IP):$(KIOSK_PORT)
DASH_URL      := http://10.0.0.171:3000
SCREENSHOT    := /tmp/tablet.png

screenshot:
	@echo "$(BOLD)Taking tablet screenshot...$(RESET)"
	@curl -sf "$(KIOSK_API)/?cmd=getScreenshot&password=$(KIOSK_PASS)" -o $(SCREENSHOT) && \
		echo "$(GREEN)✓ Saved to $(SCREENSHOT)$(RESET)" || \
		echo "$(RED)✗ Failed — is the tablet reachable at $(KIOSK_IP)?$(RESET)"

kiosk-reload:
	@echo "$(BOLD)Reloading kiosk browser...$(RESET)"
	@TS=$$(date +%s) && \
	curl -sf "$(KIOSK_API)/?cmd=clearCache&password=$(KIOSK_PASS)&type=json" > /dev/null && \
	sleep 1 && \
	curl -sf "$(KIOSK_API)/?cmd=loadUrl&url=$(DASH_URL)/?v=$${TS}&password=$(KIOSK_PASS)&type=json" > /dev/null && \
	echo "$(GREEN)✓ Cache cleared + page reloaded$(RESET)" || \
	echo "$(RED)✗ Failed — is the tablet reachable at $(KIOSK_IP)?$(RESET)"

gallery:
	@echo "$(BOLD)Capturing all 6 tab screenshots...$(RESET)"
	@KIOSK_IP=$(KIOSK_IP) KIOSK_PORT=$(KIOSK_PORT) KIOSK_PASS=$(KIOSK_PASS) DASH_URL=$(DASH_URL) \
		./scripts/screenshot-gallery.sh docs/screenshots
	@echo "$(GREEN)✓ Gallery updated — see docs/GALLERY.md$(RESET)"

kiosk-deploy: deploy sync kiosk-reload
	@echo "$(BOLD)Waiting for page to render...$(RESET)"
	@sleep 7
	@$(MAKE) --no-print-directory screenshot
	@echo "$(GREEN)✓ Kiosk deploy complete — check $(SCREENSHOT)$(RESET)"
