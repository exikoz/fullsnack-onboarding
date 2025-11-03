"""
Test client to start a SupplierOnboardingWorkflow instance
"""
import asyncio
from temporalio.client import Client
from workflows import SupplierOnboardingWorkflow


async def main():
    """
    Connect to Temporal and start a test workflow
    """
    # Connect to Temporal server
    client = await Client.connect("localhost:7233")

    # Start the workflow with test data
    handle = await client.start_workflow(
        SupplierOnboardingWorkflow.run,
        args=["SUP-001", "Acme Corporation"],
        id="supplier-onboarding-test-001",
        task_queue="compliance-tq",
    )

    print(f"✓ Workflow started successfully!")
    print(f"  Workflow ID: {handle.id}")
    print(f"  Run ID: {handle.result_run_id}")
    print(f"\nView in Temporal Web UI:")
    print(f"  http://localhost:8233/namespaces/default/workflows/{handle.id}")

    # Wait for result (optional - comment out if you just want to start it)
    result = await handle.result()
    print(f"\n✓ Workflow completed!")
    print(f"  Result: {result}")


if __name__ == "__main__":
    asyncio.run(main())
