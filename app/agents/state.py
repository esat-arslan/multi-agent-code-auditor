import operator
from typing import Annotated, Any, Dict, List, TypedDict
from app.models.schemas import IssueFinding

class AgentState(TypedDict):
    """Central state passed across all LangGraph nodes."""

    repo_path: str
    target_branch: str
    code_diff: str

    # Control flow
    next_node: str

    # Sub-agent structured findings (accumulated using operator.add)
    findings: Annotated[List[IssueFinding], operator.add]

    # Execution tracking & logging
    messages: Annotated[List[str], operator.add]
    overall_summary: str