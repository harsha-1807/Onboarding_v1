from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import OnboardingStepRequest, OnboardingStepResponse, EmployeeOut
from app.models import Employee
from app.services import agent_service

router = APIRouter(prefix="/employee", tags=["employee"])


@router.get("/{employee_id}", response_model=EmployeeOut)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.post("/{employee_id}/step", response_model=OnboardingStepResponse)
async def onboarding_step(
    employee_id: int,
    request: OnboardingStepRequest,
    db: Session = Depends(get_db),
):
    result = await agent_service.handle_employee_onboarding(employee_id, request.step, request.data, db)
    employee = result.get("employee")
    return OnboardingStepResponse(
        message=result.get("message", ""),
        next_step=result.get("next_step"),
        complete=result.get("complete", False),
        employee=employee if employee else None,
    )
