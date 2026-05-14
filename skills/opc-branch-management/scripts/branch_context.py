#!/usr/bin/env python3
"""
Resolve the current repository's GitLab context for opc-branch-management.

Outputs JSON containing:
  - git_root
  - current_branch
  - origin_raw
  - gitlab_host
  - gitlab_url
  - mcp_family
  - has_uncommitted_changes
  - local_branches
  - remote_tracking_branches
  - current_commit_short
  - repo_state (clean|dirty|unknown)
  - main_branch (detected main/master branch)
  - default_branch (origin's default branch)
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from urllib.parse import urlparse

SUPPORTED_HOSTS = {
    "gitlab.myhexin.com": "inner",
    "gitlab-oversea.myhexin.com": "inner",
    "gitlab-outer.myhexin.com": "outer",
}

SSH_SCPLIKE_RE = re.compile(r"^git@(?P<host>[^:]+):(?P<path>.+)$")
SSH_URL_RE = re.compile(r"^ssh://git@(?P<host>[^/:]+)(?::\d+)?/(?P<path>.+)$")


def run_git(*args: str) -> str | None:
    """Run a git command, returning None on failure instead of raising."""
    completed = subprocess.run(
        ["git", *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        return None
    return completed.stdout.strip()


def run_git_required(*args: str) -> str:
    """Run a git command, raising RuntimeError on failure."""
    completed = subprocess.run(
        ["git", *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
    )
    return completed.stdout.strip()


def normalize_origin(origin_raw: str) -> tuple[str | None, str | None]:
    """Convert SSH or HTTPS URL to (host, gitlab_url) tuple."""
    match = SSH_SCPLIKE_RE.match(origin_raw)
    if match:
        host = match.group("host")
        path = match.group("path").lstrip("/")
        return host, f"http://{host}/{path}"

    match = SSH_URL_RE.match(origin_raw)
    if match:
        host = match.group("host")
        path = match.group("path").lstrip("/")
        return host, f"http://{host}/{path}"

    parsed = urlparse(origin_raw)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        host = parsed.hostname
        path = parsed.path.lstrip("/")
        if host:
            return host, f"http://{host}/{path}"

    return None, None


def get_repo_state() -> tuple[str, bool]:
    """
    Determine repository state.
    Returns (repo_state, has_uncommitted_changes).
    """
    status = run_git("status", "--porcelain")
    if status is None:
        return "unknown", False

    has_changes = bool(status.strip())
    return "dirty" if has_changes else "clean", has_changes


def get_local_branches() -> list[str]:
    """Get list of local branch names (excluding HEAD)."""
    result = run_git("branch", "--format=%(refname:short)")
    if result is None:
        return []
    return [b for b in result.split("\n") if b]


def get_remote_tracking_branches() -> list[str]:
    """Get list of remote tracking branch names."""
    result = run_git("branch", "-r", "--format=%(refname:short)")
    if result is None:
        return []
    return [b for b in result.split("\n") if b and not b.startswith("origin/HEAD")]


def get_current_commit_short() -> str | None:
    """Get short SHA of current commit."""
    return run_git("rev-parse", "--short", "HEAD")


def get_tag_list(limit: int = 20) -> list[str]:
    """Get recent tags (most recent first)."""
    result = run_git("tag", "--sort=-creatordate", f"-n{limit}")
    if result is None:
        return []
    tags = []
    for line in result.split("\n"):
        line = line.strip()
        if line:
            # Format: "v1.2.3" or "v1.2.3-rc1 commit message"
            parts = line.split()
            if parts:
                tags.append(parts[0])
    return tags


def get_main_branch() -> str | None:
    """
    Detect the main branch name (master or main).
    Returns the local main branch if found.
    """
    local_branches = get_local_branches()
    if "master" in local_branches:
        return "master"
    if "main" in local_branches:
        return "main"
    # Return first branch that looks like a main branch
    for branch in local_branches:
        if branch.lower() in ("master", "main", "develop", "development"):
            return branch
    return None


def get_default_branch() -> str | None:
    """
    Get origin's default branch (what origin/HEAD points to).
    """
    result = run_git("rev-parse", "--abbrev-ref", "origin/HEAD")
    if result:
        # Strip "origin/" prefix
        return result.replace("origin/", "")
    return None


def get_feature_release_pairs() -> list[dict]:
    """
    Find feature-release branch pairs from remote tracking branches.
    Returns list of dicts with feature and matching release branch names.
    """
    remote_branches = get_remote_tracking_branches()
    feature_branches = [b for b in remote_branches if b.startswith("origin/feature-")]
    release_branches = [b.replace("origin/", "") for b in remote_branches if b.startswith("origin/release-")]

    pairs = []
    for feature in feature_branches:
        feature_name = feature.replace("origin/", "")
        # Try to find matching release by extracting date/identifier
        # e.g., feature-payment-20260326 -> release-20260326
        parts = feature_name.split("-")
        matched_release = None

        # Look for date pattern (8 digits) or version pattern
        for i, part in enumerate(parts):
            if part.isdigit() and len(part) >= 6:
                date_part = part[:8] if len(part) >= 8 else part
                for release in release_branches:
                    if date_part in release:
                        matched_release = release
                        break
            if matched_release:
                break

        pairs.append({
            "feature": feature_name,
            "matching_release": matched_release,
            "likely_target": matched_release or "master"
        })

    return pairs


def main() -> int:
    output: dict = {}

    # Core git context
    try:
        git_root = run_git_required("rev-parse", "--show-toplevel")
        current_branch = run_git_required("rev-parse", "--abbrev-ref", "HEAD")
        origin_raw = run_git_required("remote", "get-url", "origin")
    except subprocess.CalledProcessError as exc:
        print(json.dumps({"error": f"Git command failed: {exc}"}))
        return 1
    except Exception as exc:
        print(json.dumps({"error": str(exc)}))
        return 1

    # GitLab context
    gitlab_host, gitlab_url = normalize_origin(origin_raw)
    mcp_family = SUPPORTED_HOSTS.get(gitlab_host if gitlab_host else "")

    output["git_root"] = git_root
    output["current_branch"] = current_branch
    output["origin_raw"] = origin_raw
    output["gitlab_host"] = gitlab_host
    output["gitlab_url"] = gitlab_url
    output["mcp_family"] = mcp_family
    output["supported"] = bool(mcp_family)

    # Extended repo state
    repo_state, has_uncommitted = get_repo_state()
    output["repo_state"] = repo_state
    output["has_uncommitted_changes"] = has_uncommitted

    if has_uncommitted:
        output["warning"] = "Repository has uncommitted changes. Consider committing or stashing before branch operations."

    # Branch info
    output["local_branches"] = get_local_branches()
    output["remote_tracking_branches"] = get_remote_tracking_branches()
    output["current_commit_short"] = get_current_commit_short()

    # Main branch detection
    main_branch = get_main_branch()
    if main_branch:
        output["main_branch"] = main_branch

    default_branch = get_default_branch()
    if default_branch:
        output["default_branch"] = default_branch

    # Feature-release pairs for merge inference
    feature_release_pairs = get_feature_release_pairs()
    if feature_release_pairs:
        output["feature_release_pairs"] = feature_release_pairs

    # Tags for fix branch creation
    tags = get_tag_list(20)
    if tags:
        output["recent_tags"] = tags[:10]  # Top 10 most recent
        output["total_tags"] = len(tags)

    if not mcp_family:
        output["notes"] = [
            "Origin host is not a supported company GitLab host for code-manager MCP",
            f"Detected host: {gitlab_host}",
            "Supported hosts: gitlab.myhexin.com, gitlab-oversea.myhexin.com, gitlab-outer.myhexin.com",
        ]
        output["suggestion"] = "Use manual git commands or check if this repository requires a different workflow."

    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
