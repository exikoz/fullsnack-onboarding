#!/bin/bash
# Script to setup local venv for development
# Uses .venv-local to avoid conflicts with container's .venv

echo "Setting up local development venv..."

# Remove old venv if it exists
rm -rf .venv-local 2>/dev/null

# Create fresh venv with local-specific name
echo "Creating .venv-local..."
python3 -m venv .venv-local

# Install dependencies
echo "Installing dependencies..."
.venv-local/bin/pip install -q temporalio google-genai pydantic python-dotenv

echo ""
echo "✅ Done! Now run:"
echo "   source .venv-local/bin/activate"
echo "   python start_test_workflow.py"
echo ""
echo "Or run directly:"
echo "   .venv-local/bin/python start_test_workflow.py"
