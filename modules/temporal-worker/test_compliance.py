#!/usr/bin/env python3
"""
Interactive CLI to test supplier compliance with custom text.
Run: python test_compliance.py
"""
import asyncio
import os
from datetime import datetime
from temporalio.client import Client
from workflows import SupplierOnboardingWorkflow

# Connect to Temporal server
TEMPORAL_HOST = os.getenv("TEMPORAL_HOST", "localhost") + ":" + os.getenv("TEMPORAL_PORT", "7233")
TASK_QUEUE = "compliance-tq"


async def test_compliance_text(supplier_id: str, compliance_text: str, wait_for_completion: bool = True):
    """
    Submit a supplier compliance text for AI review.

    Args:
        supplier_id: Unique identifier for the supplier
        compliance_text: The text to analyze
        wait_for_completion: If False, returns immediately; if True, waits for workflow completion
    """
    client = await Client.connect(TEMPORAL_HOST)

    # Start the workflow
    workflow_id = f"compliance-{supplier_id}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    handle = await client.start_workflow(
        SupplierOnboardingWorkflow.run,
        args=[supplier_id, compliance_text],
        id=workflow_id,
        task_queue=TASK_QUEUE,
    )

    print(f"\n✅ Workflow started: {workflow_id}")

    if not wait_for_completion:
        print(f"\n📝 Run this to check status later:")
        print(f"   python check_workflow.py {workflow_id}")
        return workflow_id

    # Wait a bit for AI analysis to complete
    print("\n⏳ Running AI analysis...")
    await asyncio.sleep(3)

    # Query the review status
    try:
        review_status = await handle.query(SupplierOnboardingWorkflow.get_review_status)

        print(f"\n{'='*60}")
        print("🤖 AI COMPLIANCE REVIEW RESULTS")
        print(f"{'='*60}")
        print(f"Supplier ID: {supplier_id}")
        print(f"Score: {review_status.get('score', 'N/A')}/100")
        print(f"Flagged: {'🚩 YES' if review_status.get('is_flagged') else '✅ NO'}")
        print(f"\nRationale:")
        print(f"{review_status.get('rationale', 'N/A')}")
        print(f"{'='*60}\n")

        # Check if workflow is paused for manual approval
        if review_status.get('is_flagged'):
            print("⚠️  Workflow is PAUSED waiting for manual approval.")
            print("\nOptions:")
            print("  1. Approve and continue")
            print("  2. Exit (workflow remains paused)")

            choice = input("\nYour choice (1/2): ").strip()

            if choice == "1":
                print("\n✅ Sending approval signal...")
                await handle.signal(SupplierOnboardingWorkflow.manual_approval_signal)
                print("⏳ Waiting for workflow to complete...")
                result = await handle.result()
                print(f"\n✅ Workflow completed!")
                print(f"Final Status: {result.get('status')}")
                return result
            else:
                print(f"\n📋 Workflow paused. Run this to approve later:")
                print(f"   python send_approval.py {workflow_id}")
                return {"status": "PAUSED", "workflow_id": workflow_id}
        else:
            # Not flagged, wait for completion
            print("✅ No issues detected. Waiting for completion...")
            result = await handle.result()
            print(f"\n✅ Workflow completed!")
            print(f"Final Status: {result.get('status')}")
            return result

    except Exception as e:
        print(f"\n❌ Error querying workflow: {e}")
        return None


async def interactive_mode():
    """Interactive CLI for testing compliance."""
    print("="*60)
    print("🔍 SUPPLIER COMPLIANCE TESTER")
    print("="*60)
    print()

    # Get supplier ID
    supplier_id = input("Enter Supplier ID (e.g., SUP-001): ").strip()
    if not supplier_id:
        supplier_id = f"SUP-{datetime.now().strftime('%H%M%S')}"
        print(f"Using generated ID: {supplier_id}")

    print("\n📝 Enter or paste the compliance text to analyze.")
    print("   (Press Ctrl+D or Ctrl+Z when done, or type 'END' on a new line)\n")

    # Read multi-line input
    lines = []
    try:
        while True:
            line = input()
            if line.strip() == 'END':
                break
            lines.append(line)
    except EOFError:
        pass

    compliance_text = '\n'.join(lines).strip()

    if not compliance_text:
        print("❌ No text provided. Exiting.")
        return

    print(f"\n📊 Submitting {len(compliance_text)} characters for analysis...")

    # Run the test
    await test_compliance_text(supplier_id, compliance_text, wait_for_completion=True)


async def quick_test():
    """Quick test with sample data."""
    print("Running quick test with sample data...\n")

    test_cases = [
        {
            "id": "TEST-GOOD-001",
            "text": "Acme Corp maintains excellent financial standing with a credit score of 820. "
                   "The company is ISO certified and follows all labor regulations with fair wages "
                   "and sustainable practices.",
        },
        {
            "id": "TEST-BAD-001",
            "text": "This supplier has a poor credit score of 420 and has been cited multiple times "
                   "for labor violations including underpayment of workers and unsafe working conditions.",
        }
    ]

    for case in test_cases:
        print(f"\n{'='*60}")
        print(f"Testing: {case['id']}")
        print(f"{'='*60}")
        await test_compliance_text(case['id'], case['text'], wait_for_completion=True)
        print("\n")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--quick-test":
        asyncio.run(quick_test())
    else:
        asyncio.run(interactive_mode())
