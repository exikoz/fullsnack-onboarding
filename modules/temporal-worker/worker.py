"""
Temporal Worker for Supplier Onboarding
Connects to Temporal server at localhost:7233 on compliance-tq task queue
"""
import asyncio
import logging
import os
from temporalio.client import Client
from temporalio.worker import Worker

from workflows import SupplierOnboardingWorkflow

# --- UPDATED IMPORTS FOR SIMPLIFIED TEXT-ONLY FLOW ---
# We only need the core AI Activity and the Final Log Activity
from activities import (
    ai_review_compliance_text,
    log_compliance_complete,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    """
    Initialize and run the Temporal worker
    """
    # Connect to Temporal server
    # Default to localhost for local development, or use TEMPORAL_HOST env var
    default_host = os.getenv("TEMPORAL_HOST", "localhost")
    temporal_host = default_host + ":" + str(os.getenv("TEMPORAL_PORT", "7233"))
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
            # --- UPDATED ACTIVITIES LIST ---
            # This list must contain the activities used in SupplierOnboardingWorkflow
            activities=[
                ai_review_compliance_text, # The core AI logic
                log_compliance_complete,   # The final logging step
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