from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db, SessionLocal
from app.models import Employee
from app.seed import seed_roles
from app.routers import admin, employee, dashboard, webhooks

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Team Onboarding Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(admin.router)
app.include_router(employee.router)
app.include_router(dashboard.router)
app.include_router(webhooks.router)


@app.on_event("startup")
def startup_event():
    db = SessionLocal()
    try:
        seed_roles(db)
    finally:
        db.close()


@app.get("/")
def root():
    return {"status": "ok", "service": "Team Onboarding Agent"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/demo/reset")
def demo_reset(db: Session = Depends(get_db)):
    from app.models import AccessLog, AdminSession
    db.query(AccessLog).delete()
    db.query(AdminSession).delete()
    db.query(Employee).delete()
    db.commit()
    seed_roles(db)
    return {"message": "Demo data reset successfully"}
