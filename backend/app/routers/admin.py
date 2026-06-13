from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import AdminCommandRequest, AdminCommandResponse
from app.services import agent_service

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/command", response_model=AdminCommandResponse)
async def handle_command(request: AdminCommandRequest, db: Session = Depends(get_db)):
    result = await agent_service.handle_admin_command(request.command, request.session_id, db)
    return AdminCommandResponse(
        message=result.get("message", ""),
        action=result.get("action"),
        data=result.get("data"),
        requires_input=result.get("requires_input", False),
        input_type=result.get("input_type"),
    )
