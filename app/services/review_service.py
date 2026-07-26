from typing import Dict, Optional
from app.agents.graph import review_graph
from app.models.review import ReviewJob, ReviewStatus
from app.models.schemas import ReviewRequest
from app.utils.git import extract_git_diff
from app.agents.state import AgentState


class ReviewService:
    """Service managing code review execution and job state storage."""

    def __init__(self):
        self._jobs: Dict[str, ReviewJob] = {}

    def create_job(self, request: ReviewRequest) -> ReviewJob:
        """Initializes and registers a new review job."""
        job = ReviewJob(
            repo_path=request.repo_path,
            target_branch=request.target_branch,
            source_branch=request.source_branch,
        )
        self._jobs[job.review_id] = job
        return job

    def get_job(self, review_id: str) -> Optional[ReviewJob]:
        """Retrieves a review job by ID."""
        return self._jobs.get(review_id)

    async def execute_review(self, review_id: str) -> ReviewJob:
        """Runs the asynchronous end to end review pipeline"""
        job = self._jobs.get(review_id)
        if not job:
            raise ValueError(f"Review job '{review_id}' not found.")
        job.status = ReviewStatus.IN_PROGRESS

        try:
            code_diff = await extract_git_diff(
                repo_path=job.repo_path,
                target_branch=job.target_branch,
                source_branch=job.source_branch,
            )

            initial_state: AgentState = {
                "repo_path": job.repo_path,
                "target_branch": job.target_branch,
                "code_diff": code_diff,
                "findings": [],
                "messages": [],
                "overall_summary": "",
                "next_node": "",
            }

            final_state = await review_graph.ainvoke(initial_state)

            job.findings = final_state.get("findings", [])
            job.overall_summary = final_state.get("overall_summary", "")
            job.status = ReviewStatus.COMPLETED

        except Exception as e:
            job.status = ReviewStatus.FAILED
            job.error_message = str(e)
        return job

# Global singleton instance
review_service = ReviewService()