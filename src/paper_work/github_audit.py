from __future__ import annotations

import json
import re
import urllib.request


def _parse_github_url(url: str) -> tuple[str, str]:
    match = re.search(r"github\.com[:/](?P<owner>[^/]+)/(?P<repo>[^/.#?]+)", url)
    if not match:
        raise ValueError(f"Not a GitHub repository URL: {url}")
    return match.group("owner"), match.group("repo")


def _get_json(url: str) -> dict[str, object]:
    request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def audit_github_repo(url: str) -> dict[str, object]:
    owner, repo = _parse_github_url(url)
    api_base = f"https://api.github.com/repos/{owner}/{repo}"
    metadata = _get_json(api_base)
    contents = _get_json(f"{api_base}/contents")

    if not isinstance(contents, list):
        contents = []
    names = {item.get("name", "").lower() for item in contents if isinstance(item, dict)}
    signals = {
        "has_readme": any(name.startswith("readme") for name in names),
        "has_requirements": "requirements.txt" in names,
        "has_environment": "environment.yml" in names or "environment.yaml" in names,
        "has_pyproject": "pyproject.toml" in names,
        "has_dockerfile": "dockerfile" in names,
        "has_license": any(name.startswith("license") for name in names),
    }
    score = 0
    score += 2 if signals["has_readme"] else 0
    score += 1 if signals["has_requirements"] or signals["has_environment"] or signals["has_pyproject"] else 0
    score += 1 if signals["has_dockerfile"] else 0
    score += 1 if metadata.get("stargazers_count", 0) >= 50 else 0
    score += 1 if metadata.get("pushed_at") else 0

    return {
        "repo": f"{owner}/{repo}",
        "url": metadata.get("html_url", url),
        "description": metadata.get("description"),
        "stars": metadata.get("stargazers_count"),
        "forks": metadata.get("forks_count"),
        "default_branch": metadata.get("default_branch"),
        "last_push": metadata.get("pushed_at"),
        "license": (metadata.get("license") or {}).get("spdx_id") if metadata.get("license") else None,
        "signals": signals,
        "reproducibility_score": min(score, 5),
        "risk_level": "low" if score >= 4 else "medium" if score >= 2 else "high",
    }
