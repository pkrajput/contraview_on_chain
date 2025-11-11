#!/bin/bash

echo "🔧 Setting up AI DAO Virtual Environment..."

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Install ape plugins
ape plugins install solidity foundry

echo ""
echo "✅ Virtual environment setup complete!"
echo ""
echo "To activate the environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To run the interactive demo:"
echo "  source venv/bin/activate"
echo "  export OPENAI_API_KEY='your-key-here'"
echo "  ape run interactive_vote --network ethereum:local:test"
