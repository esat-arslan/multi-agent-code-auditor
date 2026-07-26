import asyncio
import os
import shutil
import tempfile
from pathlib import Path
from typing import Optional


class GitError(Exception):
    """Custom exception for git execution errors."""
    pass


async def _run_git_cmd(cmd: list[str], cwd: Path) -> str:
    """Executes a git command asynchronously in a given directory."""
    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=str(cwd),
    )
    stdout, stderr = await process.communicate()
    if process.returncode != 0:
        err = stderr.decode().strip() or stdout.decode().strip()
        raise GitError(f"Git command {' '.join(cmd)} failed: {err}")
    return stdout.decode().strip()


async def extract_git_diff(
    repo_path: str,
    target_branch: str = "main",
    source_branch: Optional[str] = None,
) -> str:
    """Asynchronously extracts a git diff from a local filesystem path OR remote git URL."""
    is_remote = repo_path.startswith(("http://", "https://", "git@"))
    temp_dir: Optional[str] = None

    try:
        if is_remote:
            # Create temporary directory for isolated shallow clone
            temp_dir = tempfile.mkdtemp(prefix="code_auditor_")
            work_dir = Path(temp_dir)
            
            # Shallow clone repo
            await _run_git_cmd(["git", "clone", "--no-single-branch", repo_path, "."], cwd=work_dir)
        else:
            work_dir = Path(repo_path).resolve()
            if not work_dir.exists():
                raise GitError(f"Local repository path does not exist: '{repo_path}'")

        # Determine git diff command
        if source_branch:
            # Compare target_branch...source_branch (e.g. main...feature-x or HEAD~1...HEAD)
            cmd = ["git", "diff", f"{target_branch}...{source_branch}"]
        else:
            # If no source_branch provided on remote, compare target_branch against previous commit HEAD~1
            if is_remote:
                cmd = ["git", "diff", f"{target_branch}~1...{target_branch}"]
            else:
                # Local working directory diff
                cmd = ["git", "diff", target_branch]

        diff_text = await _run_git_cmd(cmd, cwd=work_dir)
        return diff_text if diff_text else "No code changes detected."

    finally:
        # Clean up temporary directory if remote repo was cloned
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)