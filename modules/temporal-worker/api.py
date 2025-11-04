#!/usr/bin/env python3
"""
REST API Gateway for Temporal Compliance Workflows

This API provides HTTP endpoints for the frontend to interact with
Temporal compliance workflows without needing direct Temporal client access.

Run: uvicorn api:app --reload --host 0.0.0.0 --port 3000
"""
import os
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from temporalio.client import Client
from workflows import SupplierOnboardingWorkflow

# Configuration
TEMPORAL_HOST = os.getenv("TEMPORAL_HOST", "localhost") + ":" + os.getenv("TEMPORAL_PORT", "7233")
TASK_QUEUE = "compliance-tq"

# FastAPI app
app = FastAPI(
    title="Supplier Compliance API",
    description="REST API for supplier compliance workflow management",
    version="1.0.0",
)

# CORS - Allow frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response Models
class ComplianceSubmissionRequest(BaseModel):
    """Request to start a new compliance workflow"""
    supplier_id: str = Field(..., example="SUP-001", description="Unique supplier identifier")
    compliance_text: str = Field(..., example="This supplier has excellent credit...", description="Text to analyze for compliance")


class ComplianceSubmissionResponse(BaseModel):
    """Response after starting a workflow"""
    workflow_id: str = Field(..., example="compliance-SUP-001-20250104-123456")
    supplier_id: str
    status: str = Field(default="RUNNING", example="RUNNING")
    message: str = Field(default="Workflow started successfully")


class AIReviewStatus(BaseModel):
    """AI review results"""
    score: int = Field(..., ge=0, le=100, example=85)
    is_flagged: bool = Field(..., example=False)
    rationale: str = Field(..., example="Supplier shows strong financial health and ethical practices")


class WorkflowStatusResponse(BaseModel):
    """Current status of a workflow"""
    workflow_id: str
    supplier_id: Optional[str] = None
    status: str = Field(..., example="RUNNING")
    ai_review: Optional[AIReviewStatus] = None
    final_result: Optional[dict] = None


class ApprovalRequest(BaseModel):
    """Request to approve a flagged supplier"""
    approved_by: Optional[str] = Field(None, example="john.doe@company.com", description="Email or ID of approver")
    notes: Optional[str] = Field(None, example="Approved after reviewing additional documentation")


class ApprovalResponse(BaseModel):
    """Response after approval"""
    workflow_id: str
    status: str = Field(..., example="COMPLETED")
    message: str


# Helper function to get Temporal client
async def get_temporal_client() -> Client:
    """Get connected Temporal client"""
    return await Client.connect(TEMPORAL_HOST)


# API Endpoints

@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint"""
    return {
        "service": "Supplier Compliance API",
        "version": "1.0.0",
        "status": "healthy",
        "temporal_host": TEMPORAL_HOST,
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check including Temporal connection"""
    try:
        client = await get_temporal_client()
        # Simple check - if we can create client, Temporal is accessible
        return {
            "status": "healthy",
            "temporal": "connected",
            "timestamp": datetime.utcnow().isoformat(),
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Temporal connection failed: {str(e)}"
        )


@app.post("/compliance/submit", response_model=ComplianceSubmissionResponse, tags=["Compliance"])
async def submit_compliance(request: ComplianceSubmissionRequest):
    """
    Submit a new supplier for compliance review.

    This starts a Temporal workflow that:
    1. Analyzes the compliance text with AI
    2. Flags suppliers with issues (requiring manual approval)
    3. Auto-approves low-risk suppliers

    Returns a workflow ID to track status.
    """
    try:
        client = await get_temporal_client()

        # Generate unique workflow ID
        workflow_id = f"compliance-{request.supplier_id}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

        # Start workflow
        handle = await client.start_workflow(
            SupplierOnboardingWorkflow.run,
            args=[request.supplier_id, request.compliance_text],
            id=workflow_id,
            task_queue=TASK_QUEUE,
        )

        return ComplianceSubmissionResponse(
            workflow_id=workflow_id,
            supplier_id=request.supplier_id,
            status="RUNNING",
            message="Compliance workflow started. Check status using the workflow_id.",
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start workflow: {str(e)}"
        )


@app.get("/compliance/{workflow_id}", response_model=WorkflowStatusResponse, tags=["Compliance"])
async def get_compliance_status(workflow_id: str):
    """
    Get the current status of a compliance workflow.

    Returns:
    - Workflow status (RUNNING, COMPLETED, FAILED)
    - AI review results (if available)
    - Final result (if completed)

    If status is RUNNING and is_flagged is True, the workflow is paused
    waiting for manual approval via POST /compliance/{workflow_id}/approve
    """
    try:
        client = await get_temporal_client()
        handle = client.get_workflow_handle(workflow_id)

        # Get workflow status
        describe = await handle.describe()
        workflow_status = describe.status.name

        response = WorkflowStatusResponse(
            workflow_id=workflow_id,
            status=workflow_status,
        )

        # If running, try to get AI review status
        if workflow_status == "RUNNING":
            try:
                review_status = await handle.query(SupplierOnboardingWorkflow.get_review_status)
                response.ai_review = AIReviewStatus(**review_status)
            except Exception as e:
                # Query might fail if workflow hasn't reached that point yet
                pass

        # If completed, get final result
        elif workflow_status == "COMPLETED":
            final_result = await handle.result()
            response.final_result = final_result
            response.supplier_id = final_result.get("supplier_id")

        return response

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workflow not found or error retrieving status: {str(e)}"
        )


@app.post("/compliance/{workflow_id}/approve", response_model=ApprovalResponse, tags=["Compliance"])
async def approve_supplier(workflow_id: str, request: ApprovalRequest = ApprovalRequest()):
    """
    Approve a flagged supplier to continue the workflow.

    This sends a signal to the paused workflow to continue processing.
    Only works if the workflow is in RUNNING state and is_flagged is True.
    """
    try:
        client = await get_temporal_client()
        handle = client.get_workflow_handle(workflow_id)

        # Check if workflow is running
        describe = await handle.describe()
        if describe.status.name != "RUNNING":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Workflow is not running. Current status: {describe.status.name}"
            )

        # Check if workflow is flagged and waiting for approval
        try:
            review_status = await handle.query(SupplierOnboardingWorkflow.get_review_status)
            if not review_status.get("is_flagged", False):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Workflow is not flagged and does not require approval"
                )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot verify workflow status: {str(e)}"
            )

        # Send approval signal
        await handle.signal(SupplierOnboardingWorkflow.manual_approval_signal)

        # Wait a moment for workflow to complete
        import asyncio
        await asyncio.sleep(1)

        # Get final status
        describe = await handle.describe()

        return ApprovalResponse(
            workflow_id=workflow_id,
            status=describe.status.name,
            message=f"Approval signal sent successfully. Workflow {describe.status.name.lower()}.",
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to approve workflow: {str(e)}"
        )


@app.get("/compliance/{workflow_id}/result", tags=["Compliance"])
async def get_workflow_result(workflow_id: str):
    """
    Get the final result of a completed workflow.

    Returns the complete workflow output including:
    - Supplier ID
    - Final status (AI_APPROVED or MANUALLY_APPROVED)
    - AI review details
    """
    try:
        client = await get_temporal_client()
        handle = client.get_workflow_handle(workflow_id)

        # Check if completed
        describe = await handle.describe()
        if describe.status.name != "COMPLETED":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Workflow has not completed yet. Current status: {describe.status.name}"
            )

        # Get result
        result = await handle.result()
        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workflow not found or error retrieving result: {str(e)}"
        )


# Run with: uvicorn api:app --reload --host 0.0.0.0 --port 3000
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)
