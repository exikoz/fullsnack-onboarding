# FullStack Onboarding Project - Supplier Compliance System

> **AI-powered supplier compliance workflow with Human-in-Loop approval**

This project uses **Temporal workflows** for orchestration, **Google Gemini AI** for compliance analysis, and provides a **REST API** for frontend integration.

---

## 🚀 Quick Start (Two Commands)

```bash
# 1. Start Polytope services (Temporal, Postgres, Worker)
pt run default --mcp

# 2. Start the REST API
cd modules/temporal-worker
./start_all.sh
```

**That's it!** Everything will be running.

Then open:
- **Simple Web UI:** http://localhost:8000 ⭐ (Demo interface)
- **REST API:** http://localhost:3000
- **API Docs:** http://localhost:3000/docs (Interactive!)
- **Temporal UI:** http://localhost:8188

---

## 📋 Prerequisites & Installation

### 1. Install Polytope CLI

Follow the official installation guide: https://docs.bluetext.io/polytope

### 2. Clone the Repository

```bash
# Clone the repository
git clone https://github.com/exikoz/fullsnack-onboarding.git

# Navigate into the project directory
cd fullsnack-onboarding

# Switch to your branch
git checkout feature/B5-compliance-log  # or develop
```

### 3. One-Time Setup

```bash
cd modules/temporal-worker

# Setup Python environment
./fix_venv.sh

# Add your Gemini API key
nano .env
# Add: GEMINI_API_KEY=your_actual_key_here
```

Get your API key from: https://aistudio.google.com/apikey

---

## 🎯 Starting the System

### Step 1: Start Polytope Services

**First**, start the infrastructure (Temporal, Postgres, Worker):

```bash
pt run default --mcp
```

This starts:
- ✅ Temporal Server
- ✅ Temporal UI (port 8188)
- ✅ Postgres Database
- ✅ Temporal Worker (container)

### Step 2: Start REST API

**Then**, start the REST API for frontend integration:

```bash
cd modules/temporal-worker
./start_all.sh
```

This starts:
- ✅ FastAPI REST API (port 3000)

---

## 🧪 Testing the System

### Quick Test - Simple Web UI (Easiest!)

1. Open http://localhost:8000
2. Fill in the form with test data:
   - Supplier ID: `TEST-001`
   - Compliance Text: `Credit score 380, labor violations, unsafe conditions`
3. Click "Analyze Compliance"
4. Copy the Workflow ID and check results

### Quick Test - API

1. Open http://localhost:3000/docs
2. Click "POST /compliance/submit"
3. Click "Try it out"
4. Use this test data:

```json
{
  "supplier_id": "TEST-001",
  "compliance_text": "Credit score 380, labor violations, unsafe conditions"
}
```

5. Click "Execute"
6. Copy the `workflow_id` from response
7. Test "GET /compliance/{workflow_id}" with that ID
8. If flagged, test "POST /compliance/{workflow_id}/approve"

### Quick Test - CLI

```bash
cd modules/temporal-worker
source .venv-local/bin/activate
python test_compliance.py --quick-test
```

### Quick Test - cURL

```bash
curl -X POST http://localhost:3000/compliance/submit \
  -H "Content-Type: application/json" \
  -d '{
    "supplier_id": "TEST-001",
    "compliance_text": "Credit score 850, excellent practices"
  }'
```

---

## 📊 Service URLs

| Service | URL | Purpose |
|---------|-----|---------|
| **Simple Web UI** | http://localhost:8000 | Demo/testing interface |
| **REST API** | http://localhost:3000 | Frontend integration |
| **API Docs** | http://localhost:3000/docs | Interactive API testing |
| **Temporal UI** | http://localhost:8188 | View workflow execution |

---

## 🛑 Stopping Services

### Stop REST API Only

```bash
cd modules/temporal-worker
./stop_all.sh
```

Or just press `Ctrl+C` in the terminal running the API.

### Stop All Polytope Services

```bash
pt stop
```

This stops Temporal, Postgres, and all Worker containers.

---

## 🎯 For Frontend Team

### Start Here

1. **Start infrastructure:** `pt run default --mcp`
2. **Start the API:** `cd modules/temporal-worker && ./start_all.sh`
3. **Read the docs:** `modules/temporal-worker/HANDOFF.md`
4. **See API reference:** `modules/temporal-worker/FRONTEND_API.md`
5. **Test in browser:** http://localhost:3000/docs

### What to Build

You need to build a frontend that:
1. **Submits** suppliers for compliance review
2. **Displays** AI analysis results (score, flagged, rationale)
3. **Allows approval** of flagged suppliers

**All details, React examples, and API specs in:** `modules/temporal-worker/FRONTEND_API.md`

---

## 📂 Project Structure

```
fullsnack-onboarding/
├── README.md                    ⭐ You are here
├── modules/
│   └── temporal-worker/
│       ├── start_all.sh         ⭐ Start everything
│       ├── stop_all.sh          Stop services
│       ├── fix_venv.sh          Setup environment
│       │
│       ├── api.py               REST API for frontend
│       ├── simple_web.py        ⭐ Demo web interface (port 8000)
│       ├── workflows.py         Temporal workflow logic
│       ├── activities.py        AI compliance analysis
│       ├── worker.py            Temporal worker
│       │
│       ├── HANDOFF.md           ⭐ Frontend team start here
│       ├── FRONTEND_API.md      ⭐ Complete API docs
│       ├── TEST_CASES.md        Test scenarios
│       └── .env                 API keys
```

---

## 🆘 Troubleshooting

### "GEMINI_API_KEY not set"

```bash
cd modules/temporal-worker
nano .env
# Add: GEMINI_API_KEY=your_actual_key_here

# Restart worker
pt containers restart temporal-worker
```

### "Connection refused to localhost:7233"

Temporal not running:
```bash
pt run default --mcp
```

### "Port 3000 already in use"

```bash
# Kill existing process
lsof -ti:3000 | xargs kill -9

# Or use different port
uvicorn api:app --host 0.0.0.0 --port 3001
```

### ".venv-local not found"

```bash
cd modules/temporal-worker
./fix_venv.sh
```

### Check if everything is running

```bash
# Check services
pt containers list

# Check API
curl http://localhost:3000/health

# Check worker logs
pt containers logs temporal-worker --limit 20
```

---

## 🎓 Documentation Index

| Document | Audience | Purpose |
|----------|----------|---------|
| **README.md** (this file) | Everyone | Quick start guide |
| **HANDOFF.md** | Frontend | Frontend integration guide |
| **FRONTEND_API.md** | Frontend | Complete API reference |
| **TEST_CASES.md** | Testing | Test scenarios |
| **TESTING.md** | Backend | CLI testing tools |

All docs are in: `modules/temporal-worker/`

---

## 🔐 Environment Variables

Create `.env` file in `modules/temporal-worker/`:

```bash
# Required
GEMINI_API_KEY=your_gemini_api_key_here

# Optional (defaults work fine)
TEMPORAL_HOST=localhost
TEMPORAL_PORT=7233
```

---

## 🎯 Development Workflow

### Daily Development

```bash
# Terminal 1: Start infrastructure (once)
pt run default --mcp

# Terminal 2: Start REST API
cd modules/temporal-worker
./start_all.sh

# Make changes, test
# API auto-reloads on changes

# Stop when done
./stop_all.sh  # Or just Ctrl+C in Terminal 2
```

### Feature Development

```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Make changes
# Test thoroughly

# Commit and push
git add .
git commit -m "feat: description"
git push origin feature/your-feature-name

# Create PR to develop branch
```

---

## ✅ System Architecture

```
┌─────────────┐
│   Frontend  │  (React/Vue/etc - To be built)
│  (Browser)  │
└──────┬──────┘
       │ HTTP/REST
       ↓
┌─────────────┐
│  REST API   │  (FastAPI - api.py)
│  Port 3000  │
└──────┬──────┘
       │ gRPC
       ↓
┌─────────────┐
│  Temporal   │  (Workflow orchestration)
│   Server    │
└──────┬──────┘
       │
       ↓
┌─────────────┐
│  Temporal   │  (workflows.py, activities.py)
│   Worker    │
└──────┬──────┘
       │
       ↓
┌─────────────┐
│ Google      │  (AI compliance analysis)
│ Gemini AI   │
└─────────────┘
```

---

## 🎉 What's Built

### Backend (Complete)
- ✅ Temporal workflow with AI analysis
- ✅ Human-In-Loop approval for flagged suppliers
- ✅ REST API gateway for frontend
- ✅ Simple Web UI (demo/testing interface)
- ✅ Complete API documentation
- ✅ CLI testing tools
- ✅ Two-command startup

### Frontend (To Do)
- ⏳ Production-ready UI (polish the simple_web.py interface)
- ⏳ Advanced features (history, search, filtering)
- ⏳ User authentication
- ⏳ Dashboard and analytics

**Frontend team:** See `modules/temporal-worker/HANDOFF.md` to get started!

---

## 📞 Getting Help

### For Backend Issues
- Check worker logs: `pt containers logs temporal-worker`
- Check Temporal UI: http://localhost:8188
- Review: `modules/temporal-worker/TESTING.md`

### For Frontend Integration
- Read: `modules/temporal-worker/FRONTEND_API.md`
- Test in Swagger: http://localhost:3000/docs
- See React examples in API docs

### For Setup Issues
- Run: `./fix_venv.sh` to reset environment
- Check: `.env` file has valid `GEMINI_API_KEY`
- Verify: `pt containers list` shows running services

---

## 🚀 Contribution Guidelines

1. **Create feature branch** from `develop`
2. **Make changes** and test thoroughly
3. **Run tests** before committing
4. **Create PR** targeting `develop` branch
5. **Get review** from team

### Commit Message Format

```
feat: add new feature
fix: fix bug
docs: update documentation
test: add tests
refactor: refactor code
```

---

## 📝 Quick Command Reference

```bash
# Start infrastructure
pt run default --mcp

# Start REST API
cd modules/temporal-worker
./start_all.sh

# Stop API
./stop_all.sh

# Stop all Polytope services
pt stop

# Check status
pt containers list
curl http://localhost:3000/health

# View logs
pt containers logs temporal-worker

# Run tests
python test_compliance.py --quick-test

# View workflows
open http://localhost:8188
```

---

**🎯 For new teammates:** Run `pt run default --mcp`, then `./start_all.sh` and you're ready to go! 🚀
