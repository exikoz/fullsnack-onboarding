"""
Supplier Onboarding Workflow Definition
"""
from datetime import timedelta
from temporalio import workflow

with workflow.unsafe.imports_passed_through():
    from activities import (
        validate_supplier_documents,
        verify_business_registration,
        perform_credit_check,
        setup_supplier_account,
        send_welcome_email
    )


@workflow.defn
class SupplierOnboardingWorkflow:
    """
    Workflow for onboarding new suppliers through compliance checks
    """

    @workflow.run
    async def run(self, supplier_id: str, supplier_name: str) -> dict:
        """
        Execute the supplier onboarding workflow

        Args:
            supplier_id: Unique identifier for the supplier
            supplier_name: Name of the supplier

        Returns:
            dict: Onboarding result with status and details
        """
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
                supplier_id,
                start_to_close_timeout=timedelta(minutes=5),
            )
            result["steps"]["document_validation"] = doc_validation

            # Step 2: Verify business registration
            workflow.logger.info("Step 2: Verifying business registration")
            registration_check = await workflow.execute_activity(
                verify_business_registration,
                supplier_id,
                start_to_close_timeout=timedelta(minutes=10),
            )
            result["steps"]["registration_verification"] = registration_check

            # Step 3: Perform credit check
            workflow.logger.info("Step 3: Performing credit check")
            credit_check = await workflow.execute_activity(
                perform_credit_check,
                supplier_id,
                start_to_close_timeout=timedelta(minutes=15),
            )
            result["steps"]["credit_check"] = credit_check

            # Step 4: Setup supplier account
            workflow.logger.info("Step 4: Setting up supplier account")
            account_setup = await workflow.execute_activity(
                setup_supplier_account,
                supplier_id,
                start_to_close_timeout=timedelta(minutes=5),
            )
            result["steps"]["account_setup"] = account_setup

            # Step 5: Send welcome email
            workflow.logger.info("Step 5: Sending welcome email")
            email_sent = await workflow.execute_activity(
                send_welcome_email,
                args=[supplier_id, supplier_name],
                start_to_close_timeout=timedelta(minutes=2),
            )
            result["steps"]["welcome_email"] = email_sent

            result["status"] = "completed"
            workflow.logger.info(f"Onboarding completed for supplier: {supplier_name}")

        except Exception as e:
            workflow.logger.error(f"Onboarding failed for supplier {supplier_name}: {str(e)}")
            result["status"] = "failed"
            result["error"] = str(e)

        return result
