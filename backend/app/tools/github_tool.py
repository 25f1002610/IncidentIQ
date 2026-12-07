from typing import Any, Dict, Optional
from app.tools.base import BaseTool
from app.api.v1.endpoints.simulator import SIMULATED_TELEMETRY_CACHE
from app.core.config import settings
import httpx
import re


class GitHubTool(BaseTool):
    name = "GitHubTool"
    description = "Fetches recent Git commits, pull requests, author context, and code diffs for affected services."

    async def execute(self, incident_id: str, **kwargs: Any) -> Dict[str, Any]:
        telemetry = SIMULATED_TELEMETRY_CACHE.get(incident_id)
        if not telemetry or "commit" not in telemetry:
            repository_url = kwargs.get("repository_url")
            if repository_url:
                match = re.match(r"https://github\.com/([^/]+/[^/]+?)(?:\.git)?/?$", repository_url)
                if match:
                    headers = {"Accept": "application/vnd.github+json"}
                    if settings.GITHUB_TOKEN:
                        headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"
                    try:
                        async with httpx.AsyncClient(timeout=10.0) as client:
                            response = await client.get(
                                f"https://api.github.com/repos/{match.group(1)}/commits?per_page=5",
                                headers=headers,
                            )
                        if response.status_code == 200:
                            commits = response.json()
                            latest = commits[0] if commits else {}
                            commit = {
                                "hash": (latest.get("sha") or "")[:12],
                                "author": latest.get("commit", {}).get("author", {}).get("name", "unknown"),
                                "message": latest.get("commit", {}).get("message", ""),
                                "url": latest.get("html_url"),
                                "recent_commits": len(commits),
                            }
                            return {"success": True, "incident_id": incident_id, "commit": commit, "source": "github_api"}
                    except httpx.HTTPError:
                        pass
            return {
                "success": False,
                "incident_id": incident_id,
                "commit": None,
                "message": "No Git deployment context found."
            }

        commit = telemetry["commit"]
        return {
            "success": True,
            "incident_id": incident_id,
            "commit": commit,
            "suspicious_changes": commit.get("diff", "")
        }
