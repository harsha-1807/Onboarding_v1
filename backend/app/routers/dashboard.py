from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List
from app.database import get_db
from app.models import Employee, AccessLog, Role
from app.schemas import EmployeeOut, AccessLogOut, RoleOut, DashboardStats

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_stats(db: Session = Depends(get_db)):
    total = db.query(Employee).count()
    active = db.query(Employee).filter(Employee.status == "active").count()
    pending = db.query(Employee).filter(Employee.status == "pending").count()
    offboarded = db.query(Employee).filter(Employee.status == "offboarded").count()
    recent_logs = db.query(AccessLog).order_by(desc(AccessLog.created_at)).limit(10).all()
    return DashboardStats(
        total_employees=total,
        active_employees=active,
        pending_employees=pending,
        offboarded_employees=offboarded,
        recent_logs=recent_logs,
    )


@router.get("/employees", response_model=List[EmployeeOut])
def list_employees(
    status: str = None,
    db: Session = Depends(get_db),
):
    query = db.query(Employee)
    if status:
        query = query.filter(Employee.status == status)
    return query.order_by(desc(Employee.created_at)).all()


@router.get("/logs", response_model=List[AccessLogOut])
def list_logs(
    employee_id: int = None,
    tool: str = None,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(AccessLog)
    if employee_id:
        query = query.filter(AccessLog.employee_id == employee_id)
    if tool:
        query = query.filter(AccessLog.tool == tool)
    return query.order_by(desc(AccessLog.created_at)).limit(limit).all()


@router.get("/roles", response_model=List[RoleOut])
def list_roles(db: Session = Depends(get_db)):
    return db.query(Role).all()
