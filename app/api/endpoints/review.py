from fastapi import APIRouter, BackgroundTasks, HTTPException, status
from app.models.review import ReviewStatus
from app.models.schemas import ReviewRequest, ReviewResponse
from app.services.review_service import review_service

router = APIRouter(prefix="/reviews", tags=["Code Review"])

@router.post(
    "/",
    response_model=ReviewResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Trigger a multi-agent code audit",
)
async def trigger_review(
    request: ReviewRequest,
    background_tasks: BackgroundTasks,
):
    """Submits a local repository and target branch to be audited asynchronously by specialized LLM agents."""
    job = review_service.create_job(request)

    background_tasks.add_task(review_service.execute_review, job.review_id)

    return ReviewResponse(
        review_id=job.review_id,
        status=job.status.value,
        repo_path=job.repo_path,
        target_branch=job.target_branch,
        overall_summary="Analysis job accepted and currently running in background.",
        total_findings=0,
        findings=[],
    )



@router.get(
    "/{review_id}",
    response_model=ReviewResponse,
    summary="Fetch review status and findings",
)
async def get_review_results(review_id: str):
    """Retrieves current job status, executive summary, and detailed agent findings."""
    job = review_service.get_job(review_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Review job with ID '{review_id}' was not found.",
        )
    return ReviewResponse(
        review_id=job.review_id,
        status=job.status.value,
        repo_path=job.repo_path,
        target_branch=job.target_branch,
        overall_summary=job.overall_summary or job.error_message,
        total_findings=len(job.findings),
        findings=job.findings,
    )