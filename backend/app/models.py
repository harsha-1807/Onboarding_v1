from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    email = Column(String, unique=True, index=True)
    role = Column(String)  # frontend_intern, backend_engineer, hr_manager
    status = Column(String, default="pending")  # pending, active, offboarded
    phone = Column(String, nullable=True)
    bank_account = Column(String, nullable=True)
    bank_ifsc = Column(String, nullable=True)
    github_username = Column(String, nullable=True)
    slack_user_id = Column(String, nullable=True)
    onboarding_step = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    offboarded_at = Column(DateTime, nullable=True)

    access_logs = relationship("AccessLog", back_populates="employee")


class AccessLog(Base):
    __tablename__ = "access_logs"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    tool = Column(String)   # github, slack, notion, email
    action = Column(String)  # add, remove, share, revoke, send
    status = Column(String)  # success, failed
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="access_logs")


class Role(Base):
    __tablename__ = "roles"

    id = Column(String, primary_key=True)  # role slug
    name = Column(String)
    github_teams = Column(JSON, default=list)
    slack_channels = Column(JSON, default=list)
    notion_pages = Column(JSON, default=list)
    description = Column(Text, nullable=True)


class AdminSession(Base):
    __tablename__ = "admin_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True)
    state = Column(String, default="idle")  # idle, waiting_email, waiting_confirm
    context = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
