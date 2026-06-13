import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from typing import Optional

from app.models import Employee, AccessLog, Role, AdminSession
from app.config import settings
from app.utils.intent_parser import parse_intent, is_email, normalize_role
from app.services import github_service, slack_service, notion_service, email_service


ROLE_DISPLAY = {
    "frontend_intern": "Frontend Intern",
    "backend_engineer": "Backend Engineer",
    "hr_manager": "HR Manager",
}


def _log_action(db: Session, employee_id: int, tool: str, action: str, status: str, details: str = ""):
    log = AccessLog(
        employee_id=employee_id,
        tool=tool,
        action=action,
        status=status,
        details=details,
        created_at=datetime.utcnow(),
    )
    db.add(log)
    db.commit()


def _get_or_create_session(db: Session, session_id: str) -> AdminSession:
    session = db.query(AdminSession).filter(AdminSession.session_id == session_id).first()
    if not session:
        session = AdminSession(session_id=session_id, state="idle", context={})
        db.add(session)
        db.commit()
        db.refresh(session)
    return session


def _update_session(db: Session, session: AdminSession, state: str, context: dict):
    session.state = state
    session.context = context
    session.updated_at = datetime.utcnow()
    db.commit()


async def handle_admin_command(command: str, session_id: str, db: Session) -> dict:
    session = _get_or_create_session(db, session_id)
    state = session.state
    context = dict(session.context or {})

    parsed = parse_intent(command)

    # Handle cancel any time
    if parsed["intent"] == "cancel":
        _update_session(db, session, "idle", {})
        return {"message": "Cancelled. What else can I help with?", "action": "cancel"}

    # STATE: waiting for email
    if state == "waiting_email":
        name = context.get("name")
        role = context.get("role")
        email = command.strip().lower()

        if not is_email(email):
            return {
                "message": f"That doesn't look like a valid email. Please enter {name}'s email address:",
                "requires_input": True,
                "input_type": "email",
            }

        existing = db.query(Employee).filter(Employee.email == email).first()
        if existing and existing.status != "offboarded":
            _update_session(db, session, "idle", {})
            return {"message": f"An employee with email {email} already exists (status: {existing.status})."}

        employee = Employee(
            email=email,
            role=role,
            status="pending",
            created_at=datetime.utcnow(),
        )
        db.add(employee)
        db.commit()
        db.refresh(employee)

        onboarding_link = f"{settings.APP_BASE_URL}/onboard/{employee.id}"
        email_result = await email_service.send_onboarding_email(email, name or "there", onboarding_link, role)

        _log_action(db, employee.id, "email", "send",
                    "success" if email_result["success"] else "failed",
                    f"Onboarding email to {email}")

        _update_session(db, session, "idle", {})

        role_display = ROLE_DISPLAY.get(role, role)
        return {
            "message": (
                f"✅ Done! Onboarding email sent to **{email}**.\n\n"
                f"**{name}** has been added as **{role_display}** with status **Pending**.\n\n"
                f"They'll receive a link to complete onboarding and get their GitHub, Slack, and Notion access."
            ),
            "action": "add",
            "data": {
                "employee_id": employee.id,
                "email": email,
                "role": role,
                "onboarding_link": onboarding_link,
                "email_sent": email_result["success"],
            },
        }

    # STATE: waiting for offboard confirmation
    if state == "waiting_confirm_offboard":
        employee_id = context.get("employee_id")
        employee_name = context.get("employee_name")

        if parsed["intent"] == "confirm" or command.strip().lower() in ("yes", "y", "confirm", "ok"):
            employee = db.query(Employee).filter(Employee.id == employee_id).first()
            if not employee:
                _update_session(db, session, "idle", {})
                return {"message": "Employee not found."}

            result = await revoke_all_access(employee_id, db)
            employee.status = "offboarded"
            employee.offboarded_at = datetime.utcnow()
            db.commit()

            _update_session(db, session, "idle", {})
            return {
                "message": (
                    f"✅ **{employee_name}** has been offboarded.\n\n"
                    f"**Revoked:** {result['summary']}\n\n"
                    f"All access logs have been recorded."
                ),
                "action": "remove",
                "data": result,
            }
        else:
            _update_session(db, session, "idle", {})
            return {"message": f"Offboarding cancelled. {employee_name} remains active."}

    # STATE: idle — parse fresh intent
    if parsed["intent"] == "add":
        name = parsed.get("name")
        role = parsed.get("role")

        if not role:
            role_text = command.split("as")[-1].strip() if "as" in command.lower() else ""
            return {
                "message": (
                    f"I couldn't recognize that role. Available roles:\n"
                    f"• **Frontend Intern**\n• **Backend Engineer**\n• **HR Manager**\n\n"
                    f"Try: 'Add {name} as Frontend Intern'"
                ),
                "requires_input": False,
            }

        _update_session(db, session, "waiting_email", {"name": name, "role": role})
        return {
            "message": f"Got it! What's **{name}**'s email address?",
            "action": "waiting_email",
            "requires_input": True,
            "input_type": "email",
        }

    if parsed["intent"] == "remove":
        name = parsed.get("name")
        employee = db.query(Employee).filter(
            Employee.name.ilike(f"%{name}%"),
            Employee.status != "offboarded"
        ).first()

        if not employee:
            return {"message": f"No active employee named **{name}** found. Check the dashboard for the full list."}

        _update_session(db, session, "waiting_confirm_offboard", {
            "employee_id": employee.id,
            "employee_name": employee.name or name,
        })
        role_display = ROLE_DISPLAY.get(employee.role, employee.role)
        return {
            "message": (
                f"⚠️ Confirm offboarding for **{employee.name}** ({employee.email}) — {role_display}?\n\n"
                f"This will revoke all GitHub, Slack, and Notion access. Type **yes** to confirm or **no** to cancel."
            ),
            "action": "confirm_offboard",
            "requires_input": True,
            "input_type": "confirm",
        }

    if parsed["intent"] == "email":
        if state == "waiting_email":
            return await handle_admin_command(command, session_id, db)
        return {"message": "I see an email address but I'm not sure what to do with it. Try 'Add [name] as [role]' first."}

    if parsed["intent"] == "help":
        return {
            "message": (
                "**Available Commands:**\n\n"
                "• `Add [Name] as [Role]` — Onboard a new employee\n"
                "• `Remove [Name]` — Offboard an employee\n"
                "• `list` — Show all employees\n\n"
                "**Roles:** Frontend Intern, Backend Engineer, HR Manager"
            )
        }

    if parsed["intent"] == "list":
        employees = db.query(Employee).filter(Employee.status != "offboarded").all()
        if not employees:
            return {"message": "No active employees yet. Add one with 'Add [Name] as [Role]'."}
        lines = [f"• **{e.name or 'Unnamed'}** ({e.email}) — {ROLE_DISPLAY.get(e.role, e.role)} [{e.status}]" for e in employees]
        return {"message": "**Active Employees:**\n\n" + "\n".join(lines)}

    return {
        "message": (
            "I didn't understand that. Try:\n"
            "• `Add Priya as Frontend Intern`\n"
            "• `Remove Priya`\n"
            "• Type `help` for all commands"
        )
    }


async def handle_employee_onboarding(employee_id: int, step: int, data: dict, db: Session) -> dict:
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        return {"message": "Employee not found.", "next_step": None, "complete": False}

    if employee.status == "active":
        return {"message": "Your onboarding is already complete! Check your email for access details.", "next_step": None, "complete": True, "employee": employee}

    if employee.status == "offboarded":
        return {"message": "This onboarding link is no longer active.", "next_step": None, "complete": False}

    # Step 0: Welcome — just show greeting, no data needed
    if step == 0:
        return {
            "message": f"Welcome! 👋 I'm your onboarding assistant. I'll help set up your access to GitHub, Slack, and Notion.\n\nLet's start — what's your **full name**?",
            "next_step": 1,
            "complete": False,
        }

    # Step 1: Collect name
    if step == 1:
        name = data.get("name", "").strip()
        if not name or len(name) < 2:
            return {"message": "Please enter your full name.", "next_step": 1, "complete": False}
        employee.name = name
        db.commit()
        return {
            "message": f"Nice to meet you, **{name}**! 📱 What's your phone number?",
            "next_step": 2,
            "complete": False,
        }

    # Step 2: Phone
    if step == 2:
        phone = data.get("phone", "").strip()
        if not phone:
            return {"message": "Please enter your phone number.", "next_step": 2, "complete": False}
        employee.phone = phone
        db.commit()
        return {
            "message": "Thanks! For payroll setup — what's your **bank account number**?",
            "next_step": 3,
            "complete": False,
        }

    # Step 3: Bank account
    if step == 3:
        bank_account = data.get("bank_account", "").strip()
        if not bank_account:
            return {"message": "Please enter your bank account number.", "next_step": 3, "complete": False}
        employee.bank_account = bank_account
        db.commit()
        return {
            "message": "Got it! What's your **IFSC code**?",
            "next_step": 4,
            "complete": False,
        }

    # Step 4: IFSC
    if step == 4:
        bank_ifsc = data.get("bank_ifsc", "").strip()
        if not bank_ifsc:
            return {"message": "Please enter your IFSC code.", "next_step": 4, "complete": False}
        employee.bank_ifsc = bank_ifsc
        db.commit()
        return {
            "message": "Almost there! What's your **GitHub username**?",
            "next_step": 5,
            "complete": False,
        }

    # Step 5: GitHub username
    if step == 5:
        github_username = data.get("github_username", "").strip().lstrip("@")
        if not github_username:
            return {"message": "Please enter your GitHub username.", "next_step": 5, "complete": False}
        employee.github_username = github_username
        employee.onboarding_step = 5
        db.commit()
        return {
            "message": f"Perfect! Now let me set up your access across all tools. This will take a moment... ⚙️",
            "next_step": 6,
            "complete": False,
        }

    # Step 6: Provision access
    if step == 6:
        return await _provision_access(employee, db)

    return {"message": "Unknown step.", "next_step": None, "complete": False}


async def _provision_access(employee: Employee, db: Session) -> dict:
    role = db.query(Role).filter(Role.id == employee.role).first()
    if not role:
        return {"message": "Role configuration not found. Contact admin.", "next_step": None, "complete": False}

    results = {"github": [], "slack": [], "notion": [], "email": None}
    errors = []

    # GitHub
    if employee.github_username and role.github_teams:
        github_results = await github_service.provision_github_access(employee.github_username, role.github_teams)
        results["github"] = github_results
        for r in github_results:
            _log_action(db, employee.id, "github", "add",
                        "success" if r.get("success") else "failed",
                        f"Repo: {r['repo']}" + (f" — {r.get('error', '')}" if not r.get("success") else ""))

    # Slack
    if role.slack_channels:
        slack_results = await slack_service.provision_slack_access(employee.email, role.slack_channels)
        results["slack"] = slack_results
        for r in slack_results:
            if r.get("user_id") and not employee.slack_user_id:
                employee.slack_user_id = r["user_id"]
            _log_action(db, employee.id, "slack", "add",
                        "success" if r.get("success") else "failed",
                        f"Channel: {r['channel']}" + (f" — {r.get('error', '')}" if not r.get("success") else ""))

    # Notion
    if role.notion_pages:
        notion_results = await notion_service.provision_notion_access(employee.email, role.notion_pages)
        results["notion"] = notion_results
        for r in notion_results:
            _log_action(db, employee.id, "notion", "share",
                        "success" if r.get("success") else "failed",
                        f"Page: {r['page']}" + (f" — {r.get('error', '')}" if not r.get("success") else ""))

    # Welcome email
    tools = []
    if role.github_teams:
        tools.append(f"GitHub repos: {', '.join(role.github_teams)}")
    if role.slack_channels:
        tools.append(f"Slack channels: {', '.join(role.slack_channels)}")
    if role.notion_pages:
        tools.append(f"Notion pages: {', '.join(role.notion_pages)}")

    email_result = await email_service.send_welcome_email(employee.email, employee.name or "", employee.role, tools)
    results["email"] = email_result
    _log_action(db, employee.id, "email", "send",
                "success" if email_result.get("success") else "failed",
                "Welcome email sent")

    employee.status = "active"
    employee.onboarding_step = 6
    db.commit()
    db.refresh(employee)

    role_display = ROLE_DISPLAY.get(employee.role, employee.role)
    return {
        "message": (
            f"🎉 **You're all set, {employee.name}!**\n\n"
            f"Your access has been provisioned:\n"
            f"• **GitHub:** {', '.join(role.github_teams) if role.github_teams else 'N/A'}\n"
            f"• **Slack:** {', '.join(role.slack_channels) if role.slack_channels else 'N/A'}\n"
            f"• **Notion:** {', '.join(role.notion_pages) if role.notion_pages else 'N/A'}\n\n"
            f"Check your email for a welcome message. Welcome to the team! 🚀"
        ),
        "next_step": None,
        "complete": True,
        "employee": employee,
        "data": results,
    }


async def revoke_all_access(employee_id: int, db: Session) -> dict:
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        return {"success": False, "error": "Employee not found"}

    role = db.query(Role).filter(Role.id == employee.role).first()
    results = {"github": [], "slack": [], "notion": []}
    revoked = []

    if role:
        # GitHub
        if employee.github_username and role.github_teams:
            github_results = await github_service.revoke_github_access(employee.github_username, role.github_teams)
            results["github"] = github_results
            for r in github_results:
                _log_action(db, employee.id, "github", "remove",
                            "success" if r.get("success") else "failed",
                            f"Removed from repo: {r['repo']}")
            revoked.append(f"GitHub ({len(role.github_teams)} repos)")

        # Slack
        if employee.slack_user_id and role.slack_channels:
            slack_results = await slack_service.revoke_slack_access(employee.slack_user_id, role.slack_channels)
            results["slack"] = slack_results
            for r in slack_results:
                _log_action(db, employee.id, "slack", "remove",
                            "success" if r.get("success") else "failed",
                            f"Removed from channel: {r['channel']}")
            revoked.append(f"Slack ({len(role.slack_channels)} channels)")

        # Notion
        if role.notion_pages:
            notion_results = await notion_service.revoke_notion_access(employee.email, role.notion_pages)
            results["notion"] = notion_results
            for r in notion_results:
                _log_action(db, employee.id, "notion", "revoke",
                            "success" if r.get("success") else "failed",
                            f"Revoked page: {r['page']}")
            revoked.append(f"Notion ({len(role.notion_pages)} pages)")

    summary = ", ".join(revoked) if revoked else "No active access found"
    return {"success": True, "summary": summary, "details": results}
