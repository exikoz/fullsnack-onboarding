#!/bin/bash
# Start REST API for Supplier Compliance System
# PREREQUISITE: Run 'pt run default --mcp' first to start Temporal/Postgres

set -e  # Exit on error

echo "========================================"
echo "🚀 Starting REST API"
echo "========================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo "ℹ️  $1"
}

# Check if we're in the right directory
if [ ! -f "api.py" ]; then
    print_error "Not in temporal-worker directory!"
    echo "Run: cd modules/temporal-worker"
    exit 1
fi

# Step 1: Check if virtual environment exists
echo "Step 1: Checking Python environment..."
if [ ! -d ".venv-local" ]; then
    print_warning "Local environment not found. Creating it..."
    ./fix_venv.sh
    if [ $? -ne 0 ]; then
        print_error "Failed to create environment. Run: ./fix_venv.sh"
        exit 1
    fi
fi
print_success "Python environment ready"
echo ""

# Step 2: Check API key
echo "Step 2: Checking API key..."
if [ ! -f ".env" ]; then
    print_warning "No .env file found. Creating template..."
    echo "GEMINI_API_KEY=your_gemini_api_key_here" > .env
    print_warning "Please edit .env and add your Gemini API key"
    echo "Get your key from: https://aistudio.google.com/apikey"
    echo ""
fi

if grep -q "your_gemini_api_key_here" .env 2>/dev/null; then
    print_warning "GEMINI_API_KEY not configured in .env"
    print_warning "AI analysis will fail until you add a valid key"
else
    print_success "API key configured"
fi
echo ""

# Step 3: Install FastAPI dependencies if needed
echo "Step 3: Checking API dependencies..."
source .venv-local/bin/activate

if ! python -c "import fastapi" 2>/dev/null; then
    print_info "Installing FastAPI..."
    pip install -q fastapi uvicorn[standard]
fi

if ! python -c "import uvicorn" 2>/dev/null; then
    print_info "Installing Uvicorn..."
    pip install -q uvicorn[standard]
fi
print_success "API dependencies installed"
echo ""

# Step 4: Start the simple web interface
echo "Step 4: Starting Simple Web UI..."
python simple_web.py > /tmp/simple_web.log 2>&1 &
SIMPLE_WEB_PID=$!
echo $SIMPLE_WEB_PID > /tmp/simple_web.pid
sleep 2
print_success "Simple Web UI started (PID: $SIMPLE_WEB_PID)"
echo ""

# Step 5: Start the REST API
echo "Step 5: Starting REST API..."
echo ""
echo "========================================"
echo "✅ All Services Ready!"
echo "========================================"
echo ""
echo "📍 Service URLs:"
echo "   Simple Web UI: http://localhost:8000  ⭐ (Demo interface)"
echo "   REST API:      http://localhost:3000"
echo "   API Docs:      http://localhost:3000/docs"
echo "   Temporal UI:   http://localhost:8188"
echo ""
echo "📚 Quick Start:"
echo "   - Demo UI:      open http://localhost:8000"
echo "   - Test API:     open http://localhost:3000/docs"
echo "   - CLI Test:     python test_compliance.py --quick-test"
echo "   - View Workflows: open http://localhost:8188"
echo ""
echo "🛑 To stop: Press Ctrl+C (or run ./stop_all.sh)"
echo "========================================"
echo ""

# Cleanup function to stop simple_web.py on exit
cleanup() {
    echo ""
    print_info "Stopping Simple Web UI..."
    if [ -f /tmp/simple_web.pid ]; then
        kill $(cat /tmp/simple_web.pid) 2>/dev/null || true
        rm /tmp/simple_web.pid
    fi
}

# Register cleanup function
trap cleanup EXIT INT TERM

# Start uvicorn (foreground)
uvicorn api:app --reload --host 0.0.0.0 --port 3000
