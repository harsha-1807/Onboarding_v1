from fastapi import APIRouter, Request
import hmac
import hashlib

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/github")
async def github_webhook(request: Request):
    payload = await request.json()
    event = request.headers.get("X-GitHub-Event", "")
    return {"received": True, "event": event}


@router.post("/slack")
async def slack_webhook(request: Request):
    payload = await request.json()
    if payload.get("type") == "url_verification":
        return {"challenge": payload.get("challenge")}
    return {"received": True}
