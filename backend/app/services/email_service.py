import smtplib
import httpx
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from app.config import settings


def _onboarding_html(name: str, link: str, role: str) -> str:
    return f"""
<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; background: #f5f5f5; padding: 40px;">
  <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 12px; padding: 40px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
    <h1 style="color: #6366f1; margin-bottom: 8px;">Welcome to the Team! 🎉</h1>
    <p style="color: #374151; font-size: 16px;">Hi <strong>{name}</strong>,</p>
    <p style="color: #374151;">You've been added as <strong>{role.replace('_', ' ').title()}</strong>. Complete your onboarding to get access to all your tools.</p>
    <div style="text-align: center; margin: 32px 0;">
      <a href="{link}" style="background: #6366f1; color: white; padding: 16px 32px; border-radius: 8px; text-decoration: none; font-weight: bold; font-size: 16px;">
        Start Onboarding →
      </a>
    </div>
    <p style="color: #6b7280; font-size: 14px;">This link is unique to you. You'll be guided through a quick setup to get your GitHub, Slack, and Notion access configured.</p>
    <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 24px 0;">
    <p style="color: #9ca3af; font-size: 12px;">This email was sent automatically by the Team Onboarding Agent.</p>
  </div>
</body>
</html>
"""


def _welcome_html(name: str, role: str, tools: list) -> str:
    tools_html = "".join(f"<li>{t}</li>" for t in tools)
    return f"""
<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; background: #f5f5f5; padding: 40px;">
  <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 12px; padding: 40px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
    <h1 style="color: #10b981;">You're all set! ✅</h1>
    <p>Hi <strong>{name}</strong>, your onboarding is complete!</p>
    <p>You now have access to:</p>
    <ul style="color: #374151;">{tools_html}</ul>
    <p style="color: #6b7280; font-size: 14px;">Check Slack for a welcome message from the team. If you have any issues, contact your manager.</p>
  </div>
</body>
</html>
"""


async def send_email(to: str, subject: str, html: str) -> dict:
    if settings.EMAIL_PROVIDER == "resend" and settings.RESEND_API_KEY:
        return await _send_via_resend(to, subject, html)
    elif settings.SMTP_USER and settings.SMTP_PASSWORD:
        return _send_via_smtp(to, subject, html)
    else:
        print(f"[EMAIL SIMULATED] To: {to} | Subject: {subject}")
        return {"success": True, "simulated": True}


async def _send_via_resend(to: str, subject: str, html: str) -> dict:
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                "https://api.resend.com/emails",
                headers={"Authorization": f"Bearer {settings.RESEND_API_KEY}", "Content-Type": "application/json"},
                json={"from": settings.FROM_EMAIL, "to": [to], "subject": subject, "html": html},
                timeout=10,
            )
            if response.status_code in (200, 201):
                return {"success": True, "data": response.json()}
            return {"success": False, "error": response.text}
        except Exception as e:
            return {"success": False, "error": str(e)}


def _send_via_smtp(to: str, subject: str, html: str) -> dict:
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.FROM_EMAIL
        msg["To"] = to
        msg.attach(MIMEText(html, "html"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.FROM_EMAIL, to, msg.as_string())
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


async def send_onboarding_email(to_email: str, name: str, onboarding_link: str, role: str = "") -> dict:
    html = _onboarding_html(name, onboarding_link, role)
    return await send_email(to_email, "Complete Your Onboarding — Action Required", html)


async def send_welcome_email(to_email: str, name: str, role: str, tools: list = None) -> dict:
    tools = tools or ["GitHub repositories", "Slack channels", "Notion pages"]
    html = _welcome_html(name, role, tools)
    return await send_email(to_email, "Welcome aboard! Your access is ready.", html)
