#!/bin/bash

# Activate the virtual environment and run the FastAPI backend
source ~/.zshrc
source .venv/bin/activate

# Run from project root with uvicorn for better development experience
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
