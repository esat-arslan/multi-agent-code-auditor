from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

class SeverityLevel(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"

class FindingCategory(str, Enum):
    SECURITY = "SECURITY"
    PERFORMANCE = "PERFORMANCE"
    DOCUMENTATION = "DOCUMENTATION"


class IssueFinding(BaseModel):
    """Represents a sing issue or code review observation identified by an agent."""

    category: FindingCategory = Field(
        ..., description="Category of the finding (SECURITY, PERFORMANCE or DOCUMENTATION)"
    )
    severity: SeverityLevel = Field(
        ..., description="Impact level of the identified issue"
    )
    file_path: str = Field(
        ..., description="Relative path of the file where the issue was found"
    )
    line_number: Optional[int] = Field(
        default=None, description="Line number where the issue occurs, if applicable"
    )
    title: str = Field(
        ..., description="A short, descriptive headline summarizing the finding"
    )
    description: str = Field(
        ..., description="Detailed explanation of the issue and why it poses a problem"
    )
    recommendation: str = Field(
        ..., description="Specific code fix or actionable guidance to resolve the issue"
    )



class AgentReviewReport(BaseModel):
    """Structured response schema returned directly by a specialized sub-agent."""

    agent_name: str = Field(
        ..., description="Name of the agent generating this report (e.g Security Auditor)"
    )
    summary: str = Field(
        ..., description="Brief summary of the analysis conducted by this agent"
    )
    findings: List[IssueFinding] = Field(
        default_factory=list,
        description="List of issues discovered by the agent during the review"
    )


class ReviewRequest(BaseModel):
    """API payload to trigger a code review pipeline"""

    repo_path: str = Field(
        ...,
        description="Local filesystem path or remote git URL",
        examples=["/path/to/my-repo",
                  "https://github.com/esat-arslan/my-sample-repo.git"]
    )
    target_branch: str = Field(
        default="main",
        description="Base branch or commit reference (e.g., 'main', 'v1.0.0)",
        examples=["main"],
    )
    source_branch: Optional[str] = Field(
        default=None,
        description="Feature branch or commit to evaluate. If None, evaluates working directory.",
        examples=["feature/auth-refactor"],
    )

class ReviewResponse(BaseModel):
    """Final aggregated response delivered back trough the API."""

    review_id: str = Field(..., description="Unique identifier for the review job")
    status: str = Field(..., description="Current status (e.g., IN_PROGRESS, COMPLETED, FAILED)")
    repo_path: str
    target_branch: str
    overall_summary: Optional[str] = None
    total_findings: int = 0
    findings : List[IssueFinding] = Field(default_factory=list)