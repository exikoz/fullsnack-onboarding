# Supplier Compliance Testing Guide

## Prerequisites

Make sure the worker is running:
```bash
# Check worker logs
pt containers logs temporal-worker

# Or run locally
source .venv-local/bin/activate
python worker.py
```

## Testing Methods

### Method 1: Interactive CLI (Best for manual testing)

```bash
python test_compliance.py
```

**Example session:**
```
Enter Supplier ID: SUP-TEST-001
Enter or paste the compliance text to analyze:
This supplier has excellent credit with a score of 850.
They maintain fair labor practices and sustainable operations.
END

⏳ Running AI analysis...
🤖 AI COMPLIANCE REVIEW RESULTS
Score: 85/100
Flagged: ✅ NO
Rationale: Supplier shows strong financial health and ethical practices...
```

### Method 2: Quick Test with Samples

```bash
python test_compliance.py --quick-test
```

Runs two test cases:
- ✅ Good supplier (should pass)
- 🚩 Bad supplier (should be flagged)

### Method 3: Check Existing Workflow

```bash
python check_workflow.py compliance-SUP-001-20250104-123456
```

Shows status and allows approval if paused.

### Method 4: Minimal Web Interface

```bash
python simple_web.py
```

Open http://localhost:8000 in your browser.

**Features:**
- Form to submit compliance text
- View AI analysis results
- Approve flagged suppliers
- Check workflow status

**Note:** This is intentionally minimal - just a reference for the frontend team.

## Test Cases to Try

### ✅ Should Pass (Low Risk)

```
Acme Corporation is a well-established company with a credit score of 820.
They are ISO 9001 certified and maintain excellent labor practices with
fair wages above industry standards. Their sustainability report shows
commitment to environmental responsibility.
```

### 🚩 Should Be Flagged (High Risk)

```
This supplier has a credit score of 420 and multiple outstanding debts.
Recent audits revealed labor violations including underpayment of workers
and unsafe working conditions. No sustainability practices in place.
```

### ⚖️ Borderline (Medium Risk)

```
Mid-sized supplier with a credit score of 650. Some minor compliance
issues in the past, but currently working on improvements. Labor
practices meet minimum requirements.
```

## Workflow States

1. **RUNNING** - Workflow is active
   - If flagged: Paused waiting for manual approval
   - If not flagged: Will complete automatically

2. **COMPLETED** - Workflow finished
   - Final status: `AI_APPROVED` or `MANUALLY_APPROVED`

3. **FAILED** - Something went wrong (check logs)

## Approval Process

When a supplier is flagged:

**CLI:**
```bash
# Will prompt you automatically during workflow
python test_compliance.py
# ... enter text ...
# If flagged, you'll see:
# "Options: 1. Approve  2. Exit"
```

**Later approval:**
```bash
python check_workflow.py <workflow-id>
# Approve when prompted
```

**Web:**
- Click the "✅ Approve Supplier" button on the results page

## Temporal UI

View all workflows in the Temporal UI:
- http://localhost:8188

Search for workflows by:
- Workflow ID: `compliance-*`
- Task Queue: `compliance-tq`

## Environment Variables

All scripts respect these env vars:

```bash
TEMPORAL_HOST=localhost  # or 'temporal' inside container
TEMPORAL_PORT=7233
GEMINI_API_KEY=your_key_here  # From .env file
```

## Troubleshooting

**"Connection refused"**
```bash
# Set the correct host
export TEMPORAL_HOST=localhost
python test_compliance.py
```

**"Gemini Client failed"**
- Check `.env` file has valid `GEMINI_API_KEY`
- Restart worker container to load new key

**Workflow stuck**
```bash
# Check status
python check_workflow.py <workflow-id>

# Or view in Temporal UI
open http://localhost:8188
```
