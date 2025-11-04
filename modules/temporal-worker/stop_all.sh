#!/bin/bash
# Stop REST API for Supplier Compliance System
# Note: This only stops the API. Polytope services (Temporal/Postgres) keep running.

echo "========================================"
echo "🛑 Stopping REST API"
echo "========================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ️  $1${NC}"
}

# Stop REST API (kill uvicorn processes)
echo "Stopping REST API..."
if pkill -f "uvicorn api:app" 2>/dev/null; then
    print_success "REST API stopped"
else
    print_info "REST API was not running"
fi

# Stop Simple Web UI
echo "Stopping Simple Web UI..."
if [ -f /tmp/simple_web.pid ]; then
    if kill $(cat /tmp/simple_web.pid) 2>/dev/null; then
        print_success "Simple Web UI stopped"
    else
        print_info "Simple Web UI was not running"
    fi
    rm /tmp/simple_web.pid
elif pkill -f "python.*simple_web.py" 2>/dev/null; then
    print_success "Simple Web UI stopped"
else
    print_info "Simple Web UI was not running"
fi

echo ""
echo "========================================"
print_success "Done!"
echo "========================================"
echo ""
print_info "Polytope services (Temporal/Postgres) are still running"
print_info "To stop them: pt stop"
echo ""
echo "To start API again: ./start_all.sh"
