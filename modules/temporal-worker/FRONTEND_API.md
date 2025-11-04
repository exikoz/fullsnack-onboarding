# Frontend Integration Guide - Supplier Compliance API

## 🎯 Overview

This REST API allows the frontend to submit suppliers for compliance review and manage the approval workflow **without needing direct access to Temporal**.

**Base URL (Development):** `http://localhost:3000`

**API Documentation:** `http://localhost:3000/docs` (Swagger UI)

---

## 🚀 Quick Start

### 1. Start the API Server

```bash
# Install dependencies
source .venv-local/bin/activate
pip install fastapi uvicorn

# Start the API server
uvicorn api:app --reload --host 0.0.0.0 --port 3000
```

The API will be available at:
- **API:** http://localhost:3000
- **Swagger Docs:** http://localhost:3000/docs
- **ReDoc:** http://localhost:3000/redoc

### 2. Make Your First Request

```bash
curl -X POST http://localhost:3000/compliance/submit \
  -H "Content-Type: application/json" \
  -d '{
    "supplier_id": "SUP-001",
    "compliance_text": "This supplier has excellent credit..."
  }'
```

---

## 📋 API Endpoints

### Health Check

```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "temporal": "connected",
  "timestamp": "2025-01-04T12:34:56"
}
```

---

### Submit Supplier for Compliance Review

```http
POST /compliance/submit
```

**Request Body:**
```json
{
  "supplier_id": "SUP-001",
  "compliance_text": "Acme Corp has excellent credit score of 850..."
}
```

**Response:**
```json
{
  "workflow_id": "compliance-SUP-001-20250104-123456",
  "supplier_id": "SUP-001",
  "status": "RUNNING",
  "message": "Compliance workflow started. Check status using the workflow_id."
}
```

**Save the `workflow_id`** - you'll need it to check status and approve!

---

### Check Workflow Status

```http
GET /compliance/{workflow_id}
```

**Example:** `GET /compliance/compliance-SUP-001-20250104-123456`

**Response (Running & Not Flagged):**
```json
{
  "workflow_id": "compliance-SUP-001-20250104-123456",
  "status": "RUNNING",
  "ai_review": {
    "score": 85,
    "is_flagged": false,
    "rationale": "Supplier demonstrates strong financial health..."
  }
}
```

**Response (Running & Flagged - Requires Approval):**
```json
{
  "workflow_id": "compliance-SUP-001-20250104-123456",
  "status": "RUNNING",
  "ai_review": {
    "score": 25,
    "is_flagged": true,
    "rationale": "Supplier has poor credit score and labor violations..."
  }
}
```

**Response (Completed):**
```json
{
  "workflow_id": "compliance-SUP-001-20250104-123456",
  "supplier_id": "SUP-001",
  "status": "COMPLETED",
  "final_result": {
    "supplier_id": "SUP-001",
    "status": "AI_APPROVED",
    "ai_review": {
      "score": 85,
      "is_flagged": false,
      "rationale": "..."
    }
  }
}
```

---

### Approve Flagged Supplier

```http
POST /compliance/{workflow_id}/approve
```

**Request Body (Optional):**
```json
{
  "approved_by": "jane.doe@company.com",
  "notes": "Approved after reviewing additional documentation"
}
```

**Response:**
```json
{
  "workflow_id": "compliance-SUP-001-20250104-123456",
  "status": "COMPLETED",
  "message": "Approval signal sent successfully. Workflow completed."
}
```

**Error Response (Not Flagged):**
```json
{
  "detail": "Workflow is not flagged and does not require approval"
}
```

---

### Get Final Result

```http
GET /compliance/{workflow_id}/result
```

**Response:**
```json
{
  "supplier_id": "SUP-001",
  "status": "MANUALLY_APPROVED",
  "ai_review": {
    "score": 25,
    "is_flagged": true,
    "rationale": "..."
  }
}
```

---

## 🔄 Workflow States

### State Diagram

```
[SUBMIT] → [RUNNING] → [AI Analysis] → Decision:
                                         ├─ Not Flagged → [COMPLETED] (Auto)
                                         └─ Flagged → [PAUSED] → [APPROVE] → [COMPLETED]
```

### State Descriptions

| State | Description | Action Required |
|-------|-------------|-----------------|
| `RUNNING` + `is_flagged: false` | AI analysis complete, low risk | Wait for auto-completion (~2s) |
| `RUNNING` + `is_flagged: true` | AI detected issues, **paused for manual review** | **Call approve endpoint** |
| `COMPLETED` | Workflow finished | Retrieve final result |
| `FAILED` | Error occurred | Check workflow logs |

---

## 💡 Frontend Implementation Guide

### React Example

```typescript
// api/compliance.ts
const API_BASE = 'http://localhost:3000';

export async function submitCompliance(supplierId: string, text: string) {
  const response = await fetch(`${API_BASE}/compliance/submit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      supplier_id: supplierId,
      compliance_text: text,
    }),
  });
  return response.json();
}

export async function checkStatus(workflowId: string) {
  const response = await fetch(`${API_BASE}/compliance/${workflowId}`);
  return response.json();
}

export async function approveSupplier(workflowId: string, approvedBy: string) {
  const response = await fetch(`${API_BASE}/compliance/${workflowId}/approve`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ approved_by: approvedBy }),
  });
  return response.json();
}
```

### Component Example

```typescript
// components/ComplianceForm.tsx
import { useState } from 'react';
import { submitCompliance, checkStatus } from '@/api/compliance';

export function ComplianceForm() {
  const [supplierId, setSupplierId] = useState('');
  const [text, setText] = useState('');
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const [status, setStatus] = useState<any>(null);

  const handleSubmit = async () => {
    const result = await submitCompliance(supplierId, text);
    setWorkflowId(result.workflow_id);

    // Poll for status
    const interval = setInterval(async () => {
      const status = await checkStatus(result.workflow_id);
      setStatus(status);

      if (status.status !== 'RUNNING') {
        clearInterval(interval);
      }
    }, 2000);
  };

  const handleApprove = async () => {
    if (!workflowId) return;
    await approveSupplier(workflowId, 'current-user@company.com');
    // Refresh status
    const newStatus = await checkStatus(workflowId);
    setStatus(newStatus);
  };

  return (
    <div>
      <input
        value={supplierId}
        onChange={(e) => setSupplierId(e.target.value)}
        placeholder="Supplier ID"
      />
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Compliance text"
      />
      <button onClick={handleSubmit}>Submit</button>

      {status?.ai_review && (
        <div>
          <h3>AI Review</h3>
          <p>Score: {status.ai_review.score}/100</p>
          <p>Flagged: {status.ai_review.is_flagged ? 'YES' : 'NO'}</p>
          <p>{status.ai_review.rationale}</p>

          {status.ai_review.is_flagged && status.status === 'RUNNING' && (
            <button onClick={handleApprove}>Approve Supplier</button>
          )}
        </div>
      )}
    </div>
  );
}
```

---

## 🎨 UI/UX Recommendations

### 1. Submission Flow

```
┌─────────────────────────┐
│ Supplier ID: [INPUT]    │
│                         │
│ Compliance Text:        │
│ [TEXTAREA - Large]      │
│                         │
│    [Submit for Review]  │
└─────────────────────────┘
```

### 2. Status Display

**While Running:**
```
⏳ Analyzing compliance...
Status: Running
Estimated time: ~5 seconds
```

**When Flagged:**
```
🚩 FLAGGED - Manual Review Required

AI Compliance Analysis:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Score: 25/100 (High Risk)

Rationale:
Supplier has poor credit score (380) and multiple
labor violations including underpayment of workers...

[✅ Approve Supplier]  [❌ Reject]
```

**When Approved:**
```
✅ APPROVED

Status: AI_APPROVED (or MANUALLY_APPROVED)
Supplier ID: SUP-001
Completed: 2025-01-04 12:34:56
```

### 3. Color Scheme

| Score | Color | Status |
|-------|-------|--------|
| 80-100 | 🟢 Green | Low Risk |
| 50-79 | 🟡 Yellow | Medium Risk |
| 0-49 | 🔴 Red | High Risk |

---

## 🔐 Security Considerations

### Current State (Development)

- ✅ CORS enabled for all origins
- ❌ No authentication
- ❌ No rate limiting

### Production Requirements

Before deploying to production, you **must** add:

1. **Authentication** (JWT tokens, OAuth, etc.)
2. **Authorization** (role-based access control)
3. **Rate limiting** (prevent abuse)
4. **Input validation** (sanitize supplier text)
5. **Audit logging** (track who approved what)
6. **HTTPS only**
7. **CORS** restricted to your frontend domain

### Example with Authentication

```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.post("/compliance/submit")
async def submit_compliance(
    request: ComplianceSubmissionRequest,
    credentials = Depends(security)  # Require auth token
):
    # Verify token here
    ...
```

---

## 🐛 Error Handling

### HTTP Status Codes

| Code | Meaning | Action |
|------|---------|--------|
| 200 | Success | Process response |
| 400 | Bad Request | Check request body format |
| 404 | Not Found | Workflow doesn't exist |
| 500 | Server Error | Retry or contact backend team |
| 503 | Service Unavailable | Temporal is down |

### Example Error Response

```json
{
  "detail": "Workflow not found or error retrieving status: ..."
}
```

### Frontend Error Handling

```typescript
try {
  const result = await submitCompliance(supplierId, text);
  // Handle success
} catch (error) {
  if (error.status === 503) {
    alert('Service temporarily unavailable. Please try again later.');
  } else {
    alert(`Error: ${error.detail || 'Unknown error'}`);
  }
}
```

---

## 📊 Testing the API

### 1. Use Swagger UI

Open http://localhost:3000/docs and use the interactive documentation to test endpoints.

### 2. Use cURL

```bash
# Health check
curl http://localhost:3000/health

# Submit (good supplier - auto-approves)
curl -X POST http://localhost:3000/compliance/submit \
  -H "Content-Type: application/json" \
  -d '{
    "supplier_id": "TEST-GOOD",
    "compliance_text": "Excellent credit score of 850, ISO certified, fair labor practices"
  }'

# Submit (bad supplier - needs approval)
curl -X POST http://localhost:3000/compliance/submit \
  -H "Content-Type: application/json" \
  -d '{
    "supplier_id": "TEST-BAD",
    "compliance_text": "Credit score 380, labor violations, unsafe conditions"
  }'

# Check status (replace with actual workflow_id)
curl http://localhost:3000/compliance/compliance-TEST-BAD-20250104-123456

# Approve (if flagged)
curl -X POST http://localhost:3000/compliance/compliance-TEST-BAD-20250104-123456/approve \
  -H "Content-Type: application/json" \
  -d '{"approved_by": "tester@example.com"}'
```

### 3. Use Postman

Import this collection: [Download Postman Collection](#) (TODO: Generate and add link)

---

## 🚦 Deployment

### Development

```bash
uvicorn api:app --reload --host 0.0.0.0 --port 3000
```

### Production

```bash
# With Gunicorn (recommended for production)
gunicorn api:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:3000

# With systemd service
sudo systemctl start compliance-api
```

### Docker

```dockerfile
FROM python:3.12
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "3000"]
```

---

## 📞 Support

### For Frontend Team

- **API Issues:** Contact backend team
- **Swagger Docs:** http://localhost:3000/docs
- **Example Code:** See sections above

### For Backend Team

- **Temporal UI:** http://localhost:8188
- **Worker Logs:** `pt containers logs temporal-worker`
- **API Logs:** Check uvicorn console output

---

## 🎯 Next Steps for Frontend Team

1. ✅ **Review this documentation**
2. ✅ **Start the API:** `uvicorn api:app --reload --host 0.0.0.0 --port 3000`
3. ✅ **Test with cURL or Swagger:** http://localhost:3000/docs
4. ✅ **Implement the submission form** (see React example)
5. ✅ **Implement status polling** (check every 2 seconds)
6. ✅ **Add approval flow** (button shown when `is_flagged: true`)
7. ✅ **Style according to design system**

---

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Temporal Documentation](https://docs.temporal.io/)
- [API Best Practices](https://restfulapi.net/)
