import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field
from app.models.schemas import IssueFinding

class ReviewStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class ReviewJob(BaseModel):
    """Internal model tracking an individual code audit job."""

    review_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: ReviewStatus = Field(default=ReviewStatus.PENDING)
    repo_path: str
    target_branch: str = "main"
    source_branch: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda:datetime.now(timezone.utc))
    completed_at: Optional[datetime] = None
    findings: List[IssueFinding] = Field(default_factory=list)
    overall_summary: Optional[str] = None
    error_message: Optional[str] = None