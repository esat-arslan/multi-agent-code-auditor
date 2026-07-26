import asyncio
from app.agents.nodes.security import security_node
from app.agents.nodes.performance import performance_node
from app.agents.nodes.docs import docs_node

async def main():
    print("--- Testing Sub-Agents ---")

    mock_diff = """
diff --git a/app/services/user_service.py b/app/services/user_service.py
index 1234567..89abcdef 100644
--- a/app/services/user_service.py
+++ b/app/services/user_service.py
@@ -1,5 +1,18 @@
import requests

+API_SECRET_KEY = "sk-proj-super-secret-key-here"
+
+async def process_all_users(user_ids):
+    results = []
+    for uid in user_ids:
+        # Synchronous HTTP call inside async function loop
+        res = requests.get(f"https://api.internal/users/{uid}?key={API_SECRET_KEY}")
+        results.append(res.json())
+    return results
"""

    initial_state = {
        "repo_path": "/mock/repo",
        "target_branch": "main",
        "code_diff": mock_diff,
        "findings": [],
        "messages": []
    }

    print("Runnings sub-agents concurrently via asyncia.gather...")
    results = await asyncio.gather(
        security_node(initial_state), # type: ignore
        performance_node(initial_state), # type: ignore
        docs_node(initial_state) # type: ignore
    )

    sec_res, perf_res, docs_res = results

    all_findings = sec_res.get("findings", []) + perf_res.get("findings", []) + docs_res.get("findings", [])

    print(f"\nExecution Finished! Total Findings: {len(all_findings)}")
    for finding in all_findings:
        print(f"\n[{finding.category.value}] [{finding.severity.value}] {finding.title}")
        print(f" -> File: {finding.file_path}")
        print(f" -> Rec: {finding.recommendation}")

if __name__ == "__main__":
    asyncio.run(main())