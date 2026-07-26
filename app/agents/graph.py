from langgraph.graph import END, START, StateGraph
from app.agents.nodes.docs import docs_node
from app.agents.nodes.security import security_node
from app.agents.nodes.performance import performance_node
from app.agents.state import AgentState
from app.agents.supervisor import summary_aggregator_node


def build_review_graph():
    """Compiles the multi-agent code review workflow into an executable LangGraph app."""
    builder = StateGraph(AgentState)

    # Register all nodes
    builder.add_node("security_agent", security_node)
    builder.add_node("performance_agent", performance_node)
    builder.add_node("docs_agent", docs_node)
    builder.add_node("summary_aggregator", summary_aggregator_node)

    # Parallel fan-out: START triggers all three analysis sub-agents simultaneously
    builder.add_edge(START, "security_agent")
    builder.add_edge(START, "performance_agent")
    builder.add_edge(START, "docs_agent")

    # Fan-in: All sub-agents send their outputs to the summary aggregator
    builder.add_edge("security_agent", "summary_aggregator")
    builder.add_edge("performance_agent", "summary_aggregator")
    builder.add_edge("docs_agent", "summary_aggregator")

    # Terminal edge
    builder.add_edge("summary_aggregator", END)

    # Compile the graph
    return builder.compile()

review_graph = build_review_graph()