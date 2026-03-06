from git import Repo, InvalidGitRepositoryError
from pathlib import Path


def get_repo_info(repo_path: str) -> dict:
    """Return basic Git metadata for a repo."""
    try:
        repo = Repo(repo_path)
        branch = repo.active_branch.name
        last_commit = repo.head.commit
        return {
            "branch": branch,
            "last_commit_sha": str(last_commit.hexsha)[:7],
            "last_commit_msg": last_commit.message.strip(),
            "last_commit_author": str(last_commit.author),
            "is_dirty": repo.is_dirty(),
        }
    except InvalidGitRepositoryError:
        return {"branch": "N/A", "last_commit_sha": "N/A", "last_commit_msg": "Not a git repo", "is_dirty": False}
    except Exception as e:
        return {"error": str(e)}


def get_changed_files(repo_path: str) -> list[str]:
    """Return list of files changed since last commit."""
    try:
        repo = Repo(repo_path)
        changed = [item.a_path for item in repo.index.diff(None)]
        changed += repo.untracked_files
        return changed
    except Exception:
        return []