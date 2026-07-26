from typing import Any, Dict, cast

from langchain_core.prompts import ChatPromptTemplate
from app.agents.llm import get_llm
from app.agents.state import AgentState
from app.models.schemas import AgentReviewReport, FindingCategory

SECURITY_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an expert Application Security Engineer and Code Reviewer.
Your role is to analyze unified git diffs for potential security vulnerabilities, including:
- OWASP Top 10 risks (SQL Injection, XSS, SSRF, Broken Auth, etc.)
- Insecure direct object references (IDOR)
- Hardcoded API keys, secrets, or sensitive tokens
- Improper error handling that exposes stack traces or system internals
- Unsafe deserialization or shell execution risks

Evaluate ONLY the changes provided in the git diff. Be precise, avoid false positives, and mark issue severities accurately.
If no security risks are found, return an empty list of findings with a brief summary statement."""
    ),
    (
        "human",
        "Target Branch: {target_branch}\n\nGit Diff to audit:\n```diff\n{code_diff}\n```"
    )
])

async def security_node(state: AgentState) -> Dict[str, Any]:
    """LangGraph node that audits the code diff for security vulnerabilities."""

    code_diff = state.get("code_diff", "")
    # Handle empty diff gracefully without burning LLM tokens
    if not code_diff or code_diff == "No code changes detected.":
        return {
            "messages": ["Security Auditor: Skipping analysis (no changes detected)."]
        }

    llm = get_llm()
    structured_llm = llm.with_structured_output(AgentReviewReport)
    chain = SECURITY_PROMPT | structured_llm

    try:
        report=cast(AgentReviewReport, await chain.ainvoke({ # report: AgentReviewReport
            "target_branch": state.get("target_branch", "main"),
            "code_diff": code_diff
        }))

        # Ensure all finding carry the SECURITY category tag
        for finding in report.findings:
            finding.category = FindingCategory.SECURITY

        return {
            "findings": report.findings,
            "messages": [f"Security Auditor completed: Identified {len(report.findings)} issues."]
        }

    except Exception as e:
        return {
            "messages": [f"Security Auditor encountered an error: {str(e)}"]
        }