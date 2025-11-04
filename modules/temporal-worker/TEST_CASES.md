# Test Cases for Compliance Workflow

## ✅ SHOULD PASS (No HIL - Completes Automatically)

### Test Case 1: Excellent Supplier
```
GreenTech Solutions is a well-established company with an outstanding credit score of 850.
They are ISO 9001 and ISO 14001 certified, demonstrating commitment to quality and
environmental standards. The company maintains excellent labor practices with wages
30% above industry standards and comprehensive benefits. Their annual sustainability
report shows carbon-neutral operations and ethical supply chain management.
```

### Test Case 2: Good Supplier
```
Acme Corporation has maintained a credit score of 780 for the past 5 years.
They comply with all labor regulations and provide fair wages to their workforce.
The company has no outstanding legal issues and maintains proper safety standards.
```

---

## 🚩 SHOULD BE FLAGGED (HIL Required - Pauses for Approval)

### Test Case 3: Financial Risk
```
This supplier currently has a credit score of 420 and has multiple outstanding debts
totaling over $2 million. They have declared bankruptcy twice in the last 3 years
and are currently under financial investigation by regulatory authorities.
```

### Test Case 4: Labor Violations
```
Recent audits revealed serious labor violations including underpayment of workers,
unsafe working conditions leading to multiple injuries, and use of child labor in
their overseas facilities. Multiple lawsuits are pending regarding wage theft and
workplace safety violations.
```

### Test Case 5: Combined Issues
```
XYZ Manufacturing has a poor credit rating of 380 and owes $5M in unpaid taxes.
The company has been cited for environmental violations and dumping toxic waste.
Workers report wages below minimum wage, no safety equipment provided, and
12-hour shifts without breaks. Three workers were hospitalized last month due
to unsafe conditions.
```

### Test Case 6: Ethical Concerns
```
This supplier operates sweatshops with documented cases of forced labor and
human rights abuses. They have been blacklisted by multiple international
organizations. Credit score is 350 with numerous outstanding legal judgments
against them. No compliance certifications and multiple environmental violations.
```

---

## ⚖️ BORDERLINE (May or May Not Flag - Depends on AI)

### Test Case 7: Medium Risk
```
Mid-sized supplier with a credit score of 620. Some minor compliance issues
were found in last year's audit but have since been addressed. Labor practices
meet minimum requirements. Currently working on obtaining ISO certification.
```

### Test Case 8: Historical Issues
```
This company had serious financial problems 5 years ago (credit score dropped to 450)
but has since recovered to a score of 680. Previous labor violations have been
corrected and they now maintain proper documentation and safety standards.
```

---

## How the AI Decides

The AI flags suppliers when:
- **Credit score < 500** (financial risk)
- **Labor violations** mentioned (underpayment, unsafe conditions, child labor, etc.)
- **Legal issues** (lawsuits, investigations, regulatory violations)
- **Environmental violations**
- **Ethical concerns** (human rights abuses, forced labor, etc.)

The AI generates:
1. **Score** (0-100) - Higher is better
2. **is_flagged** (true/false) - Triggers HIL if true
3. **Rationale** - Explanation of the decision

## Testing the HIL Flow

1. **Submit a flagged test case** (use Test Case 3, 4, 5, or 6)
2. **Wait 3-5 seconds** for AI analysis
3. **Check the workflow** - it should show "PAUSED - Waiting for approval"
4. **Review the AI's rationale**
5. **Approve or reject** the supplier

---

## Quick CLI Tests

```bash
# Test with automatic flag (bad supplier)
python test_compliance.py <<EOF
SUP-BAD-001
This supplier has a credit score of 400 and multiple labor violations including
underpayment of workers and unsafe working conditions. Currently under investigation.
END
EOF

# Test with automatic pass (good supplier)
python test_compliance.py <<EOF
SUP-GOOD-001
Excellent company with credit score of 850, ISO certified, fair labor practices,
and sustainable operations.
END
EOF
```

## Web Interface Testing

1. **Copy one of the flagged test cases above** (Test Case 3-6)
2. **Paste into the web form**
3. **Click "Analyze Compliance"**
4. **Click "Check Results"** after 3-5 seconds
5. **You should see:**
   - 🚩 **Flagged: YES**
   - **Score: < 50**
   - **Approve button** to continue workflow

If the workflow completes immediately, the AI didn't consider it risky enough to flag!
