from sqlalchemy.orm import Session
from app.models import Role


ROLES = [
    {
        "id": "frontend_intern",
        "name": "Frontend Intern",
        "github_teams": ["frontend-team"],
        "slack_channels": ["#frontend", "#general", "#standups"],
        "notion_pages": ["frontend-handbook", "api-docs", "design-system"],
        "description": "Frontend development intern with access to UI repos and design resources.",
    },
    {
        "id": "backend_engineer",
        "name": "Backend Engineer",
        "github_teams": ["backend-api", "infra"],
        "slack_channels": ["#backend", "#devops", "#general"],
        "notion_pages": ["api-architecture", "db-schema", "runbooks"],
        "description": "Backend engineer with access to API repos, infra, and technical docs.",
    },
    {
        "id": "hr_manager",
        "name": "HR Manager",
        "github_teams": ["hr-policies"],
        "slack_channels": ["#hr", "#hiring", "#general", "#leadership"],
        "notion_pages": ["employee-handbook", "payroll-guide", "compliance"],
        "description": "HR manager with access to policy repos, hiring channels, and HR documentation.",
    },
]


def seed_roles(db: Session):
    for role_data in ROLES:
        existing = db.query(Role).filter(Role.id == role_data["id"]).first()
        if not existing:
            role = Role(**role_data)
            db.add(role)
    db.commit()
