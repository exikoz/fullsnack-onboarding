"""
Temporal Worker for Supplier Onboarding
Connects to Temporal server at localhost:7233on compliance-tq task queue
"""
import asyncio
import logging
from temporalio.client import Client
from temporalio.worker import Worker

from workflows import SupplierOnboardingWorkflow
from activities import (
    validate_supplier_documents,
    verify_business_registration,
    perform_credit_check,
    setup_supplier_account,
    send_welcome_email,
    ai_review_and_score,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    """
    Initialize and run the Temporal worker
    """
    # Connect to Temporal server
    temporal_host = "localhost:7233"
    task_queue = "compliance-tq"

    logger.info(f"Connecting to Temporal server at {temporal_host}")

    try:
        # Create Temporal client
        client = await Client.connect(temporal_host)
        logger.info("Successfully connected to Temporal server")

        # Create worker
        worker = Worker(
            client,
            task_queue=task_queue,
            workflows=[SupplierOnboardingWorkflow],
            activities=[
                validate_supplier_documents,
                verify_business_registration,
                perform_credit_check,
                setup_supplier_account,
                send_welcome_email,
                ai_review_and_score,
            ],
        )

        logger.info(f"Worker started and listening on task queue: {task_queue}")
        logger.info("Worker is ready to process supplier onboarding workflows")

        # Run the worker
        await worker.run()

    except Exception as e:
        logger.error(f"Failed to start worker: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
