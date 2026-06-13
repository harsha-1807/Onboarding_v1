import httpx
import asyncio
from app.config import settings

BASE_URL = "https://api.notion.com/v1"


def _headers():
    return {
        "Authorization": f"Bearer {settings.NOTION_TOKEN}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json",
    }


async def _request_with_retry(method: str, url: str, **kwargs) -> dict:
    async with httpx.AsyncClient() as client:
        for attempt in range(3):
            try:
                response = await client.request(method, url, headers=_headers(), **kwargs, timeout=10)
                if response.status_code in (200, 201):
                    return {"success": True, "data": response.json()}
                if response.status_code == 404:
                    return {"success": False, "error": "Page not found"}
                if response.status_code == 403:
                    return {"success": False, "error": "Insufficient permissions"}
                data = response.json()
                return {"success": False, "error": data.get("message", "Notion API error")}
            except Exception as e:
                if attempt == 2:
                    return {"success": False, "error": str(e)}
                await asyncio.sleep(2 ** attempt)
    return {"success": False, "error": "Max retries exceeded"}


async def share_page_with_user(page_id: str, email: str, role: str = "reader") -> dict:
    if not settings.NOTION_TOKEN:
        return {"success": False, "error": "Notion token not configured", "simulated": True}

    url = f"{BASE_URL}/pages/{page_id}"
    payload = {
        "permissions": [
            {
                "role": role,
                "type": "user",
                "user": {"object": "user", "email": email},
            }
        ]
    }
    result = await _request_with_retry("PATCH", url, json=payload)
    return result


async def remove_page_access(page_id: str, email: str) -> dict:
    if not settings.NOTION_TOKEN:
        return {"success": False, "error": "Notion token not configured", "simulated": True}
    # Notion API doesn't support direct removal via REST for guest users
    # We set role to "none" which effectively removes access
    url = f"{BASE_URL}/pages/{page_id}"
    payload = {
        "permissions": [
            {
                "role": "none",
                "type": "user",
                "user": {"object": "user", "email": email},
            }
        ]
    }
    result = await _request_with_retry("PATCH", url, json=payload)
    return result


async def provision_notion_access(email: str, pages: list) -> list:
    results = []
    for page_id in pages:
        result = await share_page_with_user(page_id, email)
        results.append({"page": page_id, **result})
    return results


async def revoke_notion_access(email: str, pages: list) -> list:
    results = []
    for page_id in pages:
        result = await remove_page_access(page_id, email)
        results.append({"page": page_id, **result})
    return results
