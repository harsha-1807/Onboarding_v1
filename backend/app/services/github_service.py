import httpx
import asyncio
from typing import Optional
from app.config import settings

BASE_URL = "https://api.github.com"


def _headers():
    return {
        "Authorization": f"Bearer {settings.GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


async def _request_with_retry(method: str, url: str, **kwargs) -> dict:
    async with httpx.AsyncClient() as client:
        for attempt in range(3):
            try:
                response = await client.request(method, url, headers=_headers(), **kwargs)
                if response.status_code in (200, 201, 204):
                    return {"success": True, "data": response.json() if response.content else {}}
                if response.status_code == 422:
                    return {"success": True, "data": {}, "note": "already_exists"}
                if response.status_code == 404:
                    return {"success": False, "error": f"Not found: {url}"}
                await asyncio.sleep(2 ** attempt)
            except Exception as e:
                if attempt == 2:
                    return {"success": False, "error": str(e)}
                await asyncio.sleep(2 ** attempt)
    return {"success": False, "error": "Max retries exceeded"}


async def add_member_to_repo(org_name: str, repo_name: str, github_username: str, role: str = "push") -> dict:
    if not settings.GITHUB_TOKEN:
        return {"success": False, "error": "GitHub token not configured", "simulated": True}
    url = f"{BASE_URL}/repos/{org_name}/{repo_name}/collaborators/{github_username}"
    result = await _request_with_retry("PUT", url, json={"permission": role})
    return result


async def remove_member_from_repo(org_name: str, repo_name: str, github_username: str) -> dict:
    if not settings.GITHUB_TOKEN:
        return {"success": False, "error": "GitHub token not configured", "simulated": True}
    url = f"{BASE_URL}/repos/{org_name}/{repo_name}/collaborators/{github_username}"
    result = await _request_with_retry("DELETE", url)
    return result


async def transfer_repo_ownership(org_name: str, repo_name: str, from_username: str, to_username: str) -> dict:
    if not settings.GITHUB_TOKEN:
        return {"success": False, "error": "GitHub token not configured", "simulated": True}
    url = f"{BASE_URL}/repos/{org_name}/{repo_name}/transfer"
    result = await _request_with_retry("POST", url, json={"new_owner": to_username})
    return result


async def provision_github_access(github_username: str, repos: list) -> list:
    results = []
    for repo in repos:
        result = await add_member_to_repo(settings.GITHUB_ORG, repo, github_username)
        results.append({"repo": repo, **result})
    return results


async def revoke_github_access(github_username: str, repos: list) -> list:
    results = []
    for repo in repos:
        result = await remove_member_from_repo(settings.GITHUB_ORG, repo, github_username)
        results.append({"repo": repo, **result})
    return results
