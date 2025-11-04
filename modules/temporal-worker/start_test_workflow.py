"""
Test client to start a SupplierOnboardingWorkflow instance and test HIL (Human-In-Loop) contracts
This client now sends a simple text string as input, matching the streamlined workflow.
"""
import asyncio
import os
from temporalio.client import Client
from workflows import SupplierOnboardingWorkflow

# Connect to Temporal server (defaults to localhost for local dev)
TEMPORAL_HOST = os.getenv("TEMPORAL_HOST", "localhost") + ":" + os.getenv("TEMPORAL_PORT", "7233")
TASK_QUEUE = "compliance-tq"


async def run_flagged_test():
    """Starts a workflow with text expected to trigger the AI flag and HIL pause."""
    client = await Client.connect(TEMPORAL_HOST)

    # 1. Define Test Data (RAW TEXT designed to FAIL/FLAG the AI review)
    test_id = "FLAGGED-SUP-002"
    # The raw text input that the AI Activity will analyze
    compliance_text_flagged = (
        "This supplier's credit report shows a score of 450, and their business "
        "practices include using short-term contract workers with unfair labor wages."
    )

    print(f"\n--- 🚩 STARTING FLAGGED WORKFLOW: {test_id} ---")

    # 2. Start the Workflow (Passing ID and RAW TEXT)
    handle = await client.start_workflow(
        SupplierOnboardingWorkflow.run,
        args=[test_id, compliance_text_flagged],  # <-- Passing the string here
        id=f"onboarding-{test_id}-{asyncio.current_task().get_name()}",
        task_queue=TASK_QUEUE,
    )

    # --- STEP A: Wait a few seconds to reach AI review ---
    print("\n--- 🔎 STEP A: QUERYING STATUS (Expecting Pause) ---")
    await asyncio.sleep(8)  # Give it time to reach AI review

    # Query the workflow for its current AI review status
    review_status = await handle.query(SupplierOnboardingWorkflow.get_review_status)
    print(f"✅ Query Result: AI Score {review_status.get('score', 'N/A')}, Flagged: {review_status.get('is_flagged', 'N/A')}")

    # --- STEP B: Conditionally Send Manual Approval Signal ---
    if review_status.get("is_flagged", False):
        print("\n--- 🚦 STEP B: SENDING MANUAL APPROVAL SIGNAL ---")
        await handle.signal(SupplierOnboardingWorkflow.manual_approval_signal)
        print("✅ Signal Sent. Workflow should resume...")
    else:
        print("\n⚠️ Workflow was not flagged, skipping manual approval signal.")

    # 3. Wait for the final result
    result = await handle.result()
    print(f"\n--- ✅ FLAGGED WORKFLOW COMPLETED ---")
    print(f"Result: {result}")


async def run_approved_test():
    """Starts a workflow with text expected to run straight through (no pause)."""
    client = await Client.connect(TEMPORAL_HOST)

    # 1. Define Test Data (RAW TEXT designed to SUCCEED/NOT FLAG)
    test_id = "APPROVED-SUP-003"
    # The raw text input that the AI Activity will analyze
    compliance_text_approved = (
        "Low Risk Co. maintains an excellent credit score of 850 and is a certified "
        "ethical employer with a long track record of using sustainable and fair labor practices."
    )

    print(f"\n--- 🟢 STARTING APPROVED WORKFLOW: {test_id} ---")

    # 2. Execute and wait for completion (Passing ID and RAW TEXT)
    result = await client.execute_workflow(
        SupplierOnboardingWorkflow.run,
        args=[test_id, compliance_text_approved], # <-- Passing the string here
        id=f"onboarding-{test_id}-{asyncio.current_task().get_name()}",
        task_queue=TASK_QUEUE,
    )

    print(f"\n--- ✅ APPROVED WORKFLOW COMPLETED ---")
    print(f"Result: {result}")


# Main execution block
async def main():
    # Run approved test first, then flagged test
    await run_approved_test()
    await run_flagged_test()


if __name__ == "__main__":
    asyncio.run(main())