import httpx
import asyncio
from app.config import settings

BASE_URL = "https://slack.com/api"


def _headers():
    return {
        "Authorization": f"Bearer {settings.SLACK_BOT_TOKEN}",
        "Content-Type": "application/json",
    }


async def _post(endpoint: str, payload: dict) -> dict:
    async with httpx.AsyncClient() as client:
        for attempt in range(3):
            try:
                response = await client.post(
                    f"{BASE_URL}/{endpoint}",
                    headers=_headers(),
                    json=payload,
                    timeout=10,
                )
                data = response.json()
                if data.get("ok"):
                    return {"success": True, "data": data}
                error = data.get("error", "unknown_error")
                if error in ("already_in_channel", "user_not_found"):
                    return {"success": True, "data": data, "note": error}
                return {"success": False, "error": error}
            except Exception as e:
                if attempt == 2:
                    return {"success": False, "error": str(e)}
                await asyncio.sleep(2 ** attempt)
    return {"success": False, "error": "Max retries exceeded"}


async def lookup_user_by_email(email: str) -> dict:
    if not settings.SLACK_BOT_TOKEN:
        return {"success": False, "error": "Slack token not configured"}
    result = await _post("users.lookupByEmail", {"email": email})
    if result["success"]:
        user_id = result["data"].get("user", {}).get("id")
        return {"success": True, "user_id": user_id}
    return result


async def invite_to_channel(channel_name: str, email: str) -> dict:
    if not settings.SLACK_BOT_TOKEN:
        return {"success": False, "error": "Slack token not configured", "simulated": True}

    user_result = await lookup_user_by_email(email)
    if not user_result.get("success"):
        return {"success": False, "error": f"User not found in Slack: {email}"}

    user_id = user_result["user_id"]
    channel_id = await _resolve_channel_id(channel_name.lstrip("#"))
    if not channel_id:
        return {"success": False, "error": f"Channel not found: {channel_name}"}

    result = await _post("conversations.invite", {"channel": channel_id, "users": user_id})
    return {**result, "user_id": user_id}


async def remove_from_channel(channel_name: str, user_id: str) -> dict:
    if not settings.SLACK_BOT_TOKEN:
        return {"success": False, "error": "Slack token not configured", "simulated": True}

    channel_id = await _resolve_channel_id(channel_name.lstrip("#"))
    if not channel_id:
        return {"success": False, "error": f"Channel not found: {channel_name}"}

    result = await _post("conversations.kick", {"channel": channel_id, "user": user_id})
    return result


async def send_dm(user_id: str, message: str) -> dict:
    if not settings.SLACK_BOT_TOKEN:
        return {"success": False, "error": "Slack token not configured", "simulated": True}

    open_result = await _post("conversations.open", {"users": user_id})
    if not open_result["success"]:
        return open_result

    channel_id = open_result["data"]["channel"]["id"]
    result = await _post("chat.postMessage", {"channel": channel_id, "text": message})
    return result


async def _resolve_channel_id(channel_name: str) -> str | None:
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{BASE_URL}/conversations.list",
                headers=_headers(),
                params={"types": "public_channel,private_channel", "limit": 200},
                timeout=10,
            )
            data = response.json()
            if data.get("ok"):
                for ch in data.get("channels", []):
                    if ch["name"] == channel_name:
                        return ch["id"]
        except Exception:
            pass
    return None


async def provision_slack_access(email: str, channels: list) -> list:
    results = []
    for channel in channels:
        result = await invite_to_channel(channel, email)
        results.append({"channel": channel, **result})
    return results


async def revoke_slack_access(user_id: str, channels: list) -> list:
    results = []
    for channel in channels:
        result = await remove_from_channel(channel, user_id)
        results.append({"channel": channel, **result})
    return results
