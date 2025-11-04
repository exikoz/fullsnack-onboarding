#!/usr/bin/env python3
"""
Check the status of a workflow and optionally approve it.
Usage: python check_workflow.py <workflow_id>
"""
import asyncio
import sys
import os
from temporalio.client import Client
from workflows import SupplierOnboardingWorkflow

TEMPORAL_HOST = os.getenv("TEMPORAL_HOST", "localhost") + ":" + os.getenv("TEMPORAL_PORT", "7233")


async def check_workflow(workflow_id: str):
    """Check workflow status and allow manual approval."""
    client = await Client.connect(TEMPORAL_HOST)

    try:
        handle = client.get_workflow_handle(workflow_id)

        # Check if workflow is still running
        describe = await handle.describe()
        status = describe.status.name

        print(f"\n{'='*60}")
        print(f"Workflow: {workflow_id}")
        print(f"Status: {status}")
        print(f"{'='*60}\n")

        if status == "RUNNING":
            # Try to get review status
            try:
                review_status = await handle.query(SupplierOnboardingWorkflow.get_review_status)

                print("🤖 AI REVIEW RESULTS:")
                print(f"  Score: {review_status.get('score', 'N/A')}/100")
                print(f"  Flagged: {'🚩 YES' if review_status.get('is_flagged') else '✅ NO'}")
                print(f"  Rationale: {review_status.get('rationale', 'N/A')}")
                print()

                if review_status.get('is_flagged'):
                    print("⚠️  Workflow is waiting for manual approval.")
                    approve = input("\nApprove this supplier? (y/n): ").strip().lower()

                    if approve == 'y':
                        print("✅ Sending approval signal...")
                        await handle.signal(SupplierOnboardingWorkflow.manual_approval_signal)
                        print("⏳ Waiting for workflow to complete...")
                        result = await handle.result()
                        print(f"\n✅ Workflow completed! Final status: {result.get('status')}")
                    else:
                        print("❌ Approval declined. Workflow remains paused.")
                else:
                    print("✅ No approval needed. Waiting for completion...")
                    result = await handle.result()
                    print(f"\n✅ Workflow completed! Final status: {result.get('status')}")

            except Exception as e:
                print(f"Could not query workflow: {e}")

        elif status == "COMPLETED":
            result = await handle.result()
            print(f"✅ Workflow completed.")
            print(f"Result: {result}")
        else:
            print(f"Workflow status: {status}")

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python check_workflow.py <workflow_id>")
        sys.exit(1)

    workflow_id = sys.argv[1]
    asyncio.run(check_workflow(workflow_id))
