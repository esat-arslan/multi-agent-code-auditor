from typing import Any, Dict, cast
from langchain_core.prompts import ChatPromptTemplate
from app.agents.llm import get_llm
from app.agents.state import AgentState
from app.models.schemas import AgentReviewReport, FindingCategory

PERFORMANCE_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an expert Principal Systems & Software Performance Engineer.
Your task is to analyze unified git diffs for potential performance bottlenecks, efficiency risks, and scale issues, including:
- N+1 database queries, missing pagination, or unoptimized data fetching
- Blocking synchronous I/O operations inside `async` routines or main event loops
- Inefficient algorithm complexity (e.g., nested loops over large datasets, redundant computations)
- Unbounded memory growth, unclosed resource handles, or missing connection pooling
- Unnecessary object allocations inside hot code paths

Focus purely on the delta inside the provided diff. Keep recommendations practical and actionable.
If no performance risks or inefficiency issues are detected, return an empty list of findings with a clear summary statement."""
    ),
    (
        "human",
        "Target Branch: {target_branch}\n\nGit Diff to audit:\n```diff\n{code_diff}\n```"
    )
])


async def performance_node(state: AgentState) -> Dict[str, Any]:
    """LangGraph node that audits the code diff for performance and effiency bottlenecks."""
    code_diff = state.get("code_diff", "")

    if not code_diff or code_diff == "No code changes detected.":
        return {
            "messages": ["Performance Auditor: Skipping analysis (no changes detected)."]
        }

    llm = get_llm()
    structured_llm = llm.with_structured_output(AgentReviewReport)
    chain = PERFORMANCE_PROMPT | structured_llm

    try:
        report=cast(AgentReviewReport, await chain.ainvoke({
            "target_branch": state.get("target_branch", "main"),
            "code_diff": code_diff
        }))

        for finding in report.findings:
            finding.category = FindingCategory.PERFORMANCE

        return {
            "findings": report.findings,
            "messages": [f"Performance Auditor completed: Identified {len(report.findings)} issues."]
        }
    except Exception as e:
        return {
            "messages": [f"Performance Auditor encountered an error: {str(e)}"]
        }