# workflows.py (The Simple Flow)
from datetime import timedelta
from temporalio import workflow
from temporalio.common import RetryPolicy
from typing import Dict, Any, Optional

# Import the Activity definitions
with workflow.unsafe.imports_passed_through():
    from activities import (
        ai_review_compliance_text, # <-- The simplified Activity
        log_compliance_complete, 
    )

ACTIVITY_RETRY_POLICY = RetryPolicy(
    maximum_attempts=3,
)

@workflow.defn
class SupplierOnboardingWorkflow:
    def __init__(self):
        # Workflow State for HIL
        self._manual_approval_received = False
        self._review_status: Dict[str, Any] = {}
        self._supplier_id: Optional[str] = None

    # --- HIL Signal and Query Handlers (No change) ---

    @workflow.signal
    async def manual_approval_signal(self):
        self._manual_approval_received = True
        workflow.logger.info("Manual approval signal received. Resuming workflow.")

    @workflow.query
    def get_review_status(self) -> Dict[str, Any]:
        return {
            "supplier_id": self._supplier_id,
            **self._review_status
        }

    # --- Workflow Execution Logic ---

    # The workflow now receives the raw compliance text directly
    @workflow.run
    async def run(self, supplier_id: str, compliance_text: str) -> Dict[str, Any]:
        self._supplier_id = supplier_id
        workflow.logger.info(f"Starting compliance for supplier: {supplier_id}")
        
        # 1. AI Compliance Review
        workflow.logger.info("Executing AI compliance review activity with raw text...")
        
        self._review_status = await workflow.execute_activity(
            ai_review_compliance_text,
            args=[supplier_id, compliance_text],  # Pass arguments as a list
            schedule_to_close_timeout=timedelta(seconds=30),
            retry_policy=ACTIVITY_RETRY_POLICY,
        )
        
        final_status = "AI_APPROVED"

        # 2. Human-In-Loop (HIL) Decision Point
        if self._review_status.get("is_flagged", False):
            workflow.logger.warning(
                f"Supplier {supplier_id} flagged by AI. Pausing for manual approval."
            )
            final_status = "MANUALLY_APPROVED"
            
            # BLOCK: Wait for the manual_approval_signal
            await workflow.wait_condition(lambda: self._manual_approval_received)
            
            workflow.logger.info("Manual approval received. Resuming process.")
        
        # 3. Final Logging
        await workflow.execute_activity(
            log_compliance_complete,
            args=[supplier_id, final_status],  # Pass arguments as a list
            schedule_to_close_timeout=timedelta(minutes=1),
        )

        workflow.logger.info(f"Compliance process complete for supplier: {supplier_id}")

        return {
            "supplier_id": supplier_id,
            "status": final_status,
            "ai_review": self._review_status,
        }