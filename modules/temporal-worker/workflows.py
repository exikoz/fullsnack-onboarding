"""
Supplier Onboarding Workflow Definition
"""
from datetime import timedelta
from temporalio import workflow
from typing import Dict, Any

with workflow.unsafe.imports_passed_through():
    from activities import (
        validate_supplier_documents,
        verify_business_registration,
        perform_credit_check,
        setup_supplier_account,
        send_welcome_email,
        ai_review_and_score,
        log_compliance_complete
    )


@workflow.defn
class SupplierOnboardingWorkflow:
    """
    Workflow for onboarding new suppliers through compliance checks
    """
    
    def __init__(self):
        # B4: Initialize attributes for HIL contracts
        self._review_status: Dict[str, Any] = {}
        self._approved: bool = False

    # B4: Query Handler - Read Contract
    @workflow.query
    def get_review_status(self) -> Dict[str, Any]:
        return self._review_status

    # B4: Signal Handler - Write Contract
    @workflow.signal
    def manual_approval_signal(self):
        workflow.logger.info("Signal received: Manual approval granted. Resuming workflow.")
        self._approved = True

    @workflow.run
    async def run(self, supplier_id: str, supplier_data: Dict[str, Any]) -> str:
        """
        Execute the supplier onboarding workflow

        Args:
            supplier_id: Unique identifier for the supplier
            supplier_data: Dictionary containing supplier data (including 'name', 'credit_check', etc.)

        Returns:
            str: Onboarding result message with status and AI review flag
        """
        supplier_name = supplier_data.get("name", "Unknown Supplier") 
        workflow.logger.info(f"Starting onboarding for supplier: {supplier_name} (ID: {supplier_id})")

        result = {
            "supplier_id": supplier_id,
            "supplier_name": supplier_name,
            "status": "in_progress",
            "steps": {}
        }

        try:
            # Step 1: Validate supplier documents
            workflow.logger.info("Step 1: Validating supplier documents")
            doc_validation = await workflow.execute_activity(
                validate_supplier_documents, 
                args=[supplier_id],
                start_to_close_timeout=timedelta(minutes=5),
            )
            result["steps"]["document_validation"] = doc_validation

            # Step 2: Verify business registration
            workflow.logger.info("Step 2: Verifying business registration")
            registration_check = await workflow.execute_activity(
                verify_business_registration, 
                args=[supplier_id],
                start_to_close_timeout=timedelta(minutes=10),
            )
            result["steps"]["registration_verification"] = registration_check

            # Step 3: Perform credit check
            workflow.logger.info("Step 3: Performing credit check")
            credit_check = await workflow.execute_activity(
                perform_credit_check, 
                args=[supplier_id],
                start_to_close_timeout=timedelta(minutes=15),
            )
            result["steps"]["credit_check"] = credit_check

            # Step 4: AI Review and Score (B3)
            workflow.logger.info("Step 4: Running AI review and risk assessment")
            ai_input_data = {
                "supplier_name": supplier_name,
                "credit_score": credit_check.get("credit_score", 700),
                "years_in_business": supplier_data.get("years_in_business", 0), 
                "annual_revenue": supplier_data.get("annual_revenue", 0) 
            }

            # ✅ FIXED: wrap args in args=[...]
            review_result = await workflow.execute_activity(
                ai_review_and_score,
                args=[supplier_id, ai_input_data],
                start_to_close_timeout=timedelta(seconds=10),
            )

            result["steps"]["ai_review"] = review_result
            self._review_status = review_result
            workflow.logger.info(f"AI Review Flagged: {review_result.get('is_flagged')}")

            # --- CONDITIONAL PAUSE FOR HUMAN-IN-LOOP ---
            if review_result.get("is_flagged", False):
                workflow.logger.warn("SUPPLIER FLAGGED FOR REVIEW. Pausing workflow for manual approval.")
                await workflow.wait_condition(lambda: self._approved)
                workflow.logger.info("Manual approval received. Resuming process.")

            # Step 5: Setup supplier account 
            workflow.logger.info("Step 5: Setting up supplier account")
            account_setup = await workflow.execute_activity(
                setup_supplier_account,
                args=[supplier_id],
                start_to_close_timeout=timedelta(minutes=5),
            )
            result["steps"]["account_setup"] = account_setup

            # Step 6: Send welcome email
            workflow.logger.info("Step 6: Sending welcome email")
            email_sent = await workflow.execute_activity(
                send_welcome_email,
                args=[supplier_id, supplier_name],
                start_to_close_timeout=timedelta(minutes=2),
            )
            result["steps"]["welcome_email"] = email_sent

            # Determine final status for compliance logging
            flagged_status = "FLAGGED AND MANUALLY APPROVED" if self._approved else "APPROVED (Low Risk)"
            if review_result.get("is_flagged", False) and not self._approved:
                flagged_status = "FLAGGED (Awaiting Manual Review)"

            # Step 7: Log compliance completion
            workflow.logger.info("Step 7: Logging compliance completion")
            compliance_log = await workflow.execute_activity(
                log_compliance_complete,
                args=[supplier_id, supplier_name, flagged_status],
                start_to_close_timeout=timedelta(seconds=5),
            )
            result["steps"]["compliance_log"] = compliance_log

            result["status"] = "completed"

            return (
                f"Onboarding completed for {supplier_name} (ID: {supplier_id}). "
                f"Status: {flagged_status}. "
                f"AI Risk Score: {review_result.get('score', 'N/A')}. "
                f"Risk Level: {review_result.get('risk_level', 'N/A').upper()}."
            )

        except Exception as e:
            workflow.logger.error(f"Onboarding failed for supplier {supplier_name}: {str(e)}")
            return f"Onboarding failed for {supplier_name} (ID: {supplier_id}): {str(e)}"
