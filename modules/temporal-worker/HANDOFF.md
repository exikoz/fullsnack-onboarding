# 🎯 Handoff to Frontend Team

## What's Been Built

A **complete supplier compliance workflow system** with AI-powered risk analysis and Human-in-Loop (HIL) approval for flagged suppliers.

### ✅ Backend Complete
- ✅ Temporal workflow with AI analysis (Google Gemini)
- ✅ Human-In-Loop (HIL) approval flow
- ✅ REST API gateway for frontend integration
- ✅ Full API documentation with examples

---

## 🚀 Quick Start for Frontend Team

### 1. Start the API Server

```bash
cd modules/temporal-worker
./start_api.sh
```

The API will be available at:
- **REST API:** http://localhost:3000
- **Interactive Docs:** http://localhost:3000/docs
- **API Guide:** See `FRONTEND_API.md`

### 2. Read the Documentation

📖 **Read:** [`FRONTEND_API.md`](./FRONTEND_API.md)

This contains:
- All API endpoints
- Request/response examples
- React code examples
- UI/UX recommendations
- Error handling guide

### 3. Test the API

**Option A: Swagger UI** (Easiest)
1. Open http://localhost:3000/docs
2. Click "Try it out" on any endpoint
3. See live request/response

**Option B: cURL**
```bash
# Submit a supplier
curl -X POST http://localhost:3000/compliance/submit \
  -H "Content-Type: application/json" \
  -d '{
    "supplier_id": "SUP-001",
    "compliance_text": "Credit score 380, labor violations, unsafe conditions"
  }'

# Check status (use workflow_id from above)
curl http://localhost:3000/compliance/compliance-SUP-001-20250104-123456

# Approve if flagged
curl -X POST http://localhost:3000/compliance/compliance-SUP-001-20250104-123456/approve \
  -H "Content-Type: application/json" \
  -d '{"approved_by": "jane@company.com"}'
```

---

## 📋 What Frontend Needs to Build

### Page 1: Submission Form

**Fields:**
- Supplier ID (text input)
- Compliance Text (large textarea)
- Submit button

**Flow:**
1. User enters supplier ID and text
2. Click submit → Call `POST /compliance/submit`
3. Save `workflow_id` from response
4. Redirect to status page

### Page 2: Review Status

**Display:**
- Workflow ID
- Current status (Running/Completed)
- AI Analysis Results:
  - Score (0-100) with color coding
  - Flagged status (Yes/No)
  - AI Rationale (text explanation)

**If Flagged:**
- Show "⚠️ Requires Manual Review" banner
- Display "Approve Supplier" button
- On approve → Call `POST /compliance/{workflow_id}/approve`

**Polling:**
- Check status every 2 seconds while `status === "RUNNING"`
- Stop polling when `status === "COMPLETED"`

### Page 3: Results (Optional)

Show final results with history of all processed suppliers.

---

## 🎨 Design Recommendations

### Status Colors

| Score | Color | Badge |
|-------|-------|-------|
| 80-100 | Green (#28a745) | Low Risk ✅ |
| 50-79 | Yellow (#ffc107) | Medium Risk ⚠️ |
| 0-49 | Red (#dc3545) | High Risk 🚩 |

### Flow Diagram for UX

```
[Submit Form]
     ↓
[Analysis Loading: ~5 sec]
     ↓
  Decision:
     ├─ Not Flagged → [✅ Auto-Approved]
     └─ Flagged → [⚠️ Review Required]
                       ↓
                  [Approve Button]
                       ↓
                  [✅ Approved]
```

---

## 📚 Files for Frontend Team

| File | Purpose |
|------|---------|
| `FRONTEND_API.md` | **Complete API documentation** (READ THIS FIRST) |
| `api.py` | FastAPI server source code |
| `start_api.sh` | Script to start the API server |
| `TEST_CASES.md` | Sample test data for testing |

---

## 🔧 Technical Details

### API Architecture

```
Frontend (Browser)
     ↓ HTTP/REST
FastAPI Server (api.py)
     ↓ gRPC
Temporal Server
     ↓
Temporal Worker (workflows.py, activities.py)
     ↓
Google Gemini AI (for analysis)
```

### Why We Need the API Gateway?

- **Frontend can't directly connect to Temporal** (gRPC, authentication complexity)
- **REST API is familiar** to frontend developers
- **Handles CORS** for browser access
- **Adds validation, error handling, and logging**
- **Future: Add authentication, rate limiting, caching**

### Data Flow

1. **Frontend** submits supplier data → API
2. **API** starts Temporal workflow → returns workflow_id
3. **Frontend** polls for status using workflow_id
4. **Temporal Worker** runs AI analysis
5. **If flagged:** Frontend shows approve button
6. **Frontend** sends approval → API → Temporal
7. **Workflow completes** → Frontend shows result

---

## 🧪 Testing

### Test Cases

Use these for testing (from `TEST_CASES.md`):

**Auto-Approve (Good Supplier):**
```
Excellent credit score of 850, ISO certified, fair labor practices,
sustainable operations, no legal issues.
```

**Requires Approval (Bad Supplier):**
```
Credit score 380, multiple labor violations, unsafe working conditions,
underpayment of workers, currently under investigation.
```

### Expected Behavior

| Input | AI Score | Flagged? | Outcome |
|-------|----------|----------|---------|
| Good supplier | 80-95 | No | Auto-approves in ~5sec |
| Bad supplier | 10-40 | Yes | Pauses for approval |
| Borderline | 50-70 | Maybe | Depends on AI |

---

## 🚨 Important Notes

### 1. Polling Strategy

```javascript
// Poll every 2 seconds while running
const pollStatus = async (workflowId) => {
  const interval = setInterval(async () => {
    const status = await fetch(`/compliance/${workflowId}`).then(r => r.json());

    if (status.status !== 'RUNNING') {
      clearInterval(interval);
      // Show final result
    }
  }, 2000);
};
```

### 2. Error Handling

Always handle:
- Network errors (fetch failures)
- 404 (workflow not found)
- 500 (server errors)
- 503 (Temporal down)

### 3. Loading States

Show loading indicators during:
- Submission
- Status polling
- Approval action

### 4. Real-time Updates (Future)

For real-time updates without polling, consider:
- WebSockets
- Server-Sent Events (SSE)
- Webhook callbacks

---

## 🎯 Acceptance Criteria

### Must Have

- [ ] User can submit supplier for review
- [ ] User can see AI analysis results (score, flagged, rationale)
- [ ] User can approve flagged suppliers
- [ ] Loading states during async operations
- [ ] Error handling and user-friendly messages
- [ ] Responsive design (mobile + desktop)

### Nice to Have

- [ ] History of submitted suppliers
- [ ] Search/filter suppliers
- [ ] Export results to PDF/CSV
- [ ] Bulk upload (CSV file)
- [ ] Real-time notifications

---

## 🐛 Troubleshooting

### API Not Starting

```bash
# Check if dependencies installed
pip list | grep fastapi

# Reinstall if missing
pip install fastapi uvicorn[standard]

# Check if port 3000 is available
lsof -i :3000  # If occupied, kill or use different port
```

### Can't Connect from Windows Browser

The API binds to `0.0.0.0` so it should be accessible from Windows.

Get WSL2 IP:
```bash
hostname -I | awk '{print $1}'
```

Use: `http://<wsl-ip>:3000`

### Workflow Stuck

Check Temporal UI: http://localhost:8188
- Search for workflow ID
- View execution history
- Check error messages

---

## 📞 Contact

**Backend Team:**
- API issues
- Temporal questions
- Workflow logic

**Questions?**
- Check `FRONTEND_API.md` first
- Test in Swagger UI: http://localhost:3000/docs
- Review React examples in documentation

---

## ✅ Checklist for Frontend

Before starting development:

- [ ] Read `FRONTEND_API.md` completely
- [ ] Start API server with `./start_api.sh`
- [ ] Test all endpoints in Swagger UI
- [ ] Understand workflow states (RUNNING, COMPLETED)
- [ ] Understand when approval is needed (`is_flagged: true`)
- [ ] Plan polling strategy for status updates
- [ ] Design submission form UI
- [ ] Design review/approval UI
- [ ] Plan error handling approach

---

**Ready to build!** 🎉

The backend is complete and fully documented. The API is stable and ready for frontend integration. Good luck! 🚀
