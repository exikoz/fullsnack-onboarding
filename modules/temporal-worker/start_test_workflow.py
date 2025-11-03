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
    # Define the supplier ID and the necessary data dictionary
    supplier_id = "SUP-001"
    supplier_data = {
        "name": "Acme Corporation",
        # **IMPORTANT:** Include any other key data your workflow/activity needs 
        # (like the 'credit_check' mentioned in the B3 summary)
        "credit_check": {"score": 750, "status": "Good"}, 
        "years_in_business": 5,
        "annual_revenue": 500000 
    }

    handle = await client.start_workflow(
        SupplierOnboardingWorkflow.run,
        # Pass the arguments as (supplier_id, supplier_data_dict)
        args=[supplier_id, supplier_data], 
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
