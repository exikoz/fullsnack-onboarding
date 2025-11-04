"""
Test client to start a SupplierOnboardingWorkflow instance and test HIL (Human-In-Loop) contracts
"""
import asyncio
from temporalio.client import Client
from workflows import SupplierOnboardingWorkflow

TASK_QUEUE = "compliance-tq"


async def run_flagged_test():
    """Starts a workflow with data expected to trigger the AI flag and HIL pause."""
    client = await Client.connect("localhost:7233")

    # 1. Define Test Data (Designed to FAIL/FLAG the AI review)
    test_id = "FLAGGED-SUP-002"
    supplier_data_flagged = {
        "name": "High Risk Inc.",
        "credit_check": {"score": 450, "status": "Bad"},  # Low score to trigger flag
        "years_in_business": 1,
        "annual_revenue": 50000
    }

    print(f"\n--- 🚩 STARTING FLAGGED WORKFLOW: {test_id} ---")

    # 2. Start the Workflow
    handle = await client.start_workflow(
        SupplierOnboardingWorkflow.run,
        args=[test_id, supplier_data_flagged],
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
    """Starts a workflow with data expected to run straight through (no pause)."""
    client = await Client.connect("localhost:7233")

    # 1. Define Test Data (Designed to SUCCEED/NOT FLAG)
    test_id = "APPROVED-SUP-003"
    supplier_data_approved = {
        "name": "Low Risk Co.",
        "credit_check": {"score": 850, "status": "Excellent"},  # High score for approval
        "years_in_business": 10,
        "annual_revenue": 5000000
    }

    print(f"\n--- 🟢 STARTING APPROVED WORKFLOW: {test_id} ---")

    # 2. Execute and wait for completion
    result = await client.execute_workflow(
        SupplierOnboardingWorkflow.run,
        args=[test_id, supplier_data_approved],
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
