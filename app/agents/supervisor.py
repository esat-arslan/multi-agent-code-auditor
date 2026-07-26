from typing import Any, Dict
from langchain_core.prompts import ChatPromptTemplate
from app.agents.llm import get_llm
from app.agents.state import AgentState

SUMMARY_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are a Lead Software Architect and Security Lead summarizing a multi-agent automated code review.

Analyze the list of findings compiled by the specialized sub-agents (Security, Performance, Documentation) and generate a concise, high-level executive summary (2-4 paragraphs).

Your summary should:
1. Highlight the critical or high-severity issues that require immediate action before merging.
2. Provide a overall assessment of code quality, performance, and maintainability.
3. Offer constructive advice on key prioritized fixes.

If no issues were found, state clearly that the code changes passed all automated checks with no major concerns."""
    ),
    (
        "human",
        """Target Branch: {target_branch}
Total Issues Discovered: {total_findings}

Detailed Findings:
{findings_text}"""
    )
])

async def summary_aggregator_node(state: AgentState) -> Dict[str, Any]:
    """LangGraph node that synthesizes all sub-agents findings into an executive summary."""
    findings = state.get("findings", [])
    target_branch = state.get("target_branch", "main")

    if not findings:
        return {
            "overall_summary": "No security, performance, or documentation issues were detected in this review",
            "messages": ["Summary Aggregator completed: Clean review with zero findings"]
        }

    #Format findings into readable text for the prompt
    formatted_findings = []
    for idx, f in enumerate(findings, 1):
        formatted_findings.append(
            f"[{idx}] [{f.category.value}] Severity: {f.severity.value}\n"
            f"      File: {f.file_path} (Line: {f.line_number or 'N/A'})\n"
            f"      Title: {f.title}\n"
            f"      Description: {f.description}\n"
            f"      Recommendation: {f.recommendation}\n"
        )
    findings_text = "\n".join(formatted_findings)

    llm = get_llm()
    chain = SUMMARY_PROMPT | llm

    try:
        response = await chain.ainvoke({
            "target_branch": target_branch,
            "total_findings": len(findings),
            "findings_text": findings_text,
        })

        return {
            "overall_suummary": str(response.content),
            "messages": ["Summary Aggregator completed: Generated executive report."]
        }
    except Exception as e:
        return {
            "overall_summary": "Failed to generate executive summaruy due to an internal error.",
            "messages": [f"Summary Aggregator encountered an error: {str(e)}"]
        }
    