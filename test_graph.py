import asyncio
from app.agents.graph import review_graph


async def main():
    print("--- Testing Compiled LangGraph Workflow ---")

    mock_diff = """
diff --git a/app/api/endpoints.py b/app/api/endpoints.py
index 1029384..5678910 100644
--- a/app/api/endpoints.py
+++ b/app/api/endpoints.py
@@ -10,3 +10,12 @@
+DB_PASSWORD = "admin_password_123"

+def fetch_user_data(user_id):
+    # Undocumented function without type hints or docstring
+    import sqlite3
+    conn = sqlite3.connect("app.db")
+    cursor = conn.cursor()
+    # SQL Injection risk
+    cursor.execute("SELECT * FROM users WHERE id = " + str(user_id))
+    return cursor.fetchall()
"""

    initial_state = {
        "repo_path": "/mock/repo",
        "target_branch": "main",
        "code_diff": mock_diff,
        "findings": [],
        "messages": [],
        "overall_summary": "",
        "next_node": ""
    }

    print("Invoking compiled graph async...")
    final_state = await review_graph.ainvoke(initial_state) # type: ignore

    print("\n--- Execution Steps / Log Messages ---")
    for msg in final_state.get("messages", []):
        print(f" -> {msg}")

    print(f"\n--- Discovered Findings ({len(final_state.get('findings', []))}) ---")
    for f in final_state.get("findings", []):
        print(f"[{f.category.value}] [{f.severity.value}] {f.title} (File: {f.file_path})")

    print("\n--- Executive Summary ---")
    print(final_state.get("overall_summary"))


if __name__ == "__main__":
    asyncio.run(main())