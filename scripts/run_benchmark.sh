#!/bin/bash
set -e

echo "Running benchmark on all models..."

# Start API if not running
if ! curl -s http://localhost:8000/health > /dev/null 2>&1; then
  echo "Starting API server..."
  uvicorn src.main:app --host 0.0.0.0 --port 8000 &
  sleep 8
fi

# Benchmark each model
for model in "llama3.2:3b" "phi3:mini" "mistral:7b"; do
  echo "Testing $model..."
  python cli/main.py benchmark --model "$model"
done

echo "Benchmark complete. Results in benchmarks/results/"
