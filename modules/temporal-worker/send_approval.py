"""Send manual approval signal to unblock a workflow"""
import asyncio
import os
from temporalio.client import Client
from workflows import SupplierOnboardingWorkflow

async def send_approval(workflow_id: str):
    # Connect to Temporal server (defaults to localhost for local dev)
    temporal_host = os.getenv("TEMPORAL_HOST", "localhost") + ":" + os.getenv("TEMPORAL_PORT", "7233")
    client = await Client.connect(temporal_host)
    handle = client.get_workflow_handle(workflow_id)
    await handle.signal(SupplierOnboardingWorkflow.manual_approval_signal)
    print(f"✅ Manual approval sent to {workflow_id}")

    # Wait for completion
    result = await handle.result()
    print(f"✅ Workflow completed: {result}")

if __name__ == "__main__":
    # Send approval to the stuck workflow
    asyncio.run(send_approval("onboarding-APPROVED-SUP-003-Task-1"))
