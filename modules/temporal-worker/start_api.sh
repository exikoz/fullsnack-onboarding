#!/bin/bash
# Start the FastAPI REST API for frontend integration

echo "Starting Supplier Compliance API..."
echo ""
echo "API will be available at:"
echo "  - API: http://localhost:3000"
echo "  - Swagger Docs: http://localhost:3000/docs"
echo "  - ReDoc: http://localhost:3000/redoc"
echo ""

# Check if dependencies are installed
if [ ! -d ".venv-local" ]; then
    echo "❌ .venv-local not found. Run ./fix_venv.sh first"
    exit 1
fi

# Activate venv and start
source .venv-local/bin/activate

# Install FastAPI if not already installed
pip list | grep -q fastapi || pip install -q fastapi uvicorn[standard]

echo "Starting uvicorn server..."
echo ""

uvicorn api:app --reload --host 0.0.0.0 --port 3000
