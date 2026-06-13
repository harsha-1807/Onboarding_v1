from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class EmployeeOut(BaseModel):
    id: int
    name: Optional[str]
    email: str
    role: str
    status: str
    phone: Optional[str]
    github_username: Optional[str]
    slack_user_id: Optional[str]
    onboarding_step: int
    created_at: datetime
    offboarded_at: Optional[datetime]

    class Config:
        from_attributes = True


class AccessLogOut(BaseModel):
    id: int
    employee_id: int
    tool: str
    action: str
    status: str
    details: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class RoleOut(BaseModel):
    id: str
    name: str
    github_teams: List[str]
    slack_channels: List[str]
    notion_pages: List[str]
    description: Optional[str]

    class Config:
        from_attributes = True


class AdminCommandRequest(BaseModel):
    command: str
    session_id: str = "default"


class AdminCommandResponse(BaseModel):
    message: str
    action: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    requires_input: bool = False
    input_type: Optional[str] = None


class OnboardingStepRequest(BaseModel):
    step: int
    data: Dict[str, Any]


class OnboardingStepResponse(BaseModel):
    message: str
    next_step: Optional[int]
    complete: bool = False
    employee: Optional[EmployeeOut] = None


class DashboardStats(BaseModel):
    total_employees: int
    active_employees: int
    pending_employees: int
    offboarded_employees: int
    recent_logs: List[AccessLogOut]


class ChatMessage(BaseModel):
    role: str  # "user" or "agent"
    content: str
    timestamp: Optional[datetime] = None
    data: Optional[Dict[str, Any]] = None
