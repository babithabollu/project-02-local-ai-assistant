#!/bin/bash
set -e

echo "Installing local models..."

# Install Ollama if not present
if ! command -v ollama &> /dev/null; then
  echo "Installing Ollama..."
  curl -fsSL https://ollama.com/install.sh | sh
fi

# Pull models
ollama pull llama3.2:3b
ollama pull phi3:mini
ollama pull mistral:7b

echo "Models installed:"
ollama list
