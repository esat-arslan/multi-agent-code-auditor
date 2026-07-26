from typing import Any, Dict, cast
from langchain_core.prompts import ChatPromptTemplate
from app.agents.llm import get_llm
from app.agents.state import AgentState
from app.models.schemas import AgentReviewReport, FindingCategory

DOCS_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are a Technical Writer and Senior Developer Advocate.
Your job is to audit unified git diffs for documentation gaps, missing API specs, and maintainability concerns, including:
- Public functions, API endpoints, or classes lacking docstrings
- Missing or ambiguous parameter/return type annotations
- Outdated comments or docstrings that contradict the new/modified code
- Complex logic or non-obvious workarounds lacking explanatory inline context
- Undocumented environment variables, config changes, or breaking schema updates

Focus on code quality and maintainability. Do not flag trivial internal helper methods unless they are complex.
If documentation and code readability are sufficient, return an empty list of findings."""
    ),
    (
        "human",
        "Target Branch: {target_branch}\n\nGit Diff to audit:\n```diff\n{code_diff}\n```"
    )
])

async def docs_node(state: AgentState) -> Dict[str, Any]:
    """LangGraph node that audits code diffs for documentation quality and maintainability."""
    code_diff = state.get("code_diff", "")

    if not code_diff or code_diff == "No code changes detected.":
        return {
            "messages": ["Docs Auditor: Skipping analysis (no changes detected)."]
        }

    llm = get_llm()
    structured_llm = llm.with_structured_output(AgentReviewReport)
    chain = DOCS_PROMPT | structured_llm

    try:
        report = cast(AgentReviewReport, await chain.ainvoke({
            "target_branch": state.get("target_branch", "main"),
            "code_diff": code_diff
        }))

        for finding in report.findings:
            finding.category = FindingCategory.DOCUMENTATION

        return {
            "findings": report.findings,
            "messages": [f"Docs Auditor completed: Identified {len(report.findings)} issues."]
        }
    except Exception as e:
        return {
            "messages": [f"Docs Auditor envountered an error: {str(e)}"]
        }