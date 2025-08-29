# ADA Compliance Checker Makefile
# Provides convenient shortcuts for common development tasks

.PHONY: help run test install clean

# Default target
help:
	@echo "ADA Compliance Checker - Available commands:"
	@echo "  make run     - Start the FastAPI backend server"
	@echo "  make test    - Run all unit tests with pytest"
	@echo "  make test-quiet - Run unit tests in quiet mode"
	@echo "  make integration - Run integration tests (requires server running)"
	@echo "  make install - Install Python dependencies"
	@echo "  make clean   - Clean up Python cache files"
	@echo "  make help    - Show this help message"

# Start the FastAPI backend server
run:
	@echo "Starting ADA Compliance Checker backend..."
	@source .venv/bin/activate && uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000

# Run unit tests with pytest
test:
	@echo "Running unit tests..."
	@source .venv/bin/activate && python -m pytest tests/ -v

# Run tests in quiet mode
test-quiet:
	@echo "Running unit tests (quiet mode)..."
	@source .venv/bin/activate && python -m pytest tests/ -q

# Run integration tests (requires server to be running)
integration:
	@echo "Running integration tests..."
	@echo "Note: Make sure the server is running with 'make run' first"
	@source .venv/bin/activate && python tests/integration_test_analyzer.py
	@echo ""
	@echo "Running new features integration tests..."
	@source .venv/bin/activate && python tests/integration_test_new_features.py

# Install Python dependencies
install:
	@echo "Installing Python dependencies..."
	@source .venv/bin/activate && pip install --upgrade pip setuptools wheel
	@source .venv/bin/activate && pip install -r backend/requirements.txt
	@source .venv/bin/activate && pip install pytest

# Clean up Python cache files
clean:
	@echo "Cleaning up cache files..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@find . -type f -name "*.pyd" -delete 2>/dev/null || true
	@find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
