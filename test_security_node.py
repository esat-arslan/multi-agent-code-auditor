import asyncio
from app.agents.nodes.security import security_node


async def main():
    print("--- Testing Security Auditor Node ---")
    
    mock_diff = """
diff --git a/app/db.py b/app/db.py
index 832588b..bfae331 100644
--- a/app/db.py
+++ b/app/db.py
@@ -10,4 +10,8 @@
+AWS_SECRET_KEY = "AKIAIOSFODNN7EXAMPLE"
+
+def get_user(user_input):
+    query = f"SELECT * FROM users WHERE username = '{user_input}'"
+    return db.execute(query)
"""

    initial_state = {
        "repo_path": "/mock/repo",
        "target_branch": "main",
        "code_diff": mock_diff,
        "findings": [],
        "messages": []
    }

    result = await security_node(initial_state) # type: ignore

    print("\nLogs:")
    for msg in result.get("messages", []):
        print(f" -> {msg}")

    print(f"\nDiscovered Findings ({len(result.get('findings', []))}):")
    for idx, finding in enumerate(result.get("findings", []), 1):
        print(f"\n[{idx}] {finding.severity.value}: {finding.title}")
        print(f"    File: {finding.file_path}")
        print(f"    Description: {finding.description}")
        print(f"    Recommendation: {finding.recommendation}")


if __name__ == "__main__":
    asyncio.run(main())