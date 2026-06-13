import re
from typing import Optional, Tuple


ROLE_ALIASES = {
    "frontend intern": "frontend_intern",
    "frontend-intern": "frontend_intern",
    "frontend_intern": "frontend_intern",
    "intern": "frontend_intern",
    "fe intern": "frontend_intern",
    "backend engineer": "backend_engineer",
    "backend-engineer": "backend_engineer",
    "backend_engineer": "backend_engineer",
    "backend dev": "backend_engineer",
    "backend developer": "backend_engineer",
    "engineer": "backend_engineer",
    "be engineer": "backend_engineer",
    "hr manager": "hr_manager",
    "hr-manager": "hr_manager",
    "hr_manager": "hr_manager",
    "hr": "hr_manager",
    "human resources": "hr_manager",
}

ADD_PATTERNS = [
    r"(?:add|onboard|hire|create)\s+(\w+)\s+as\s+(.+)",
    r"(?:add|onboard|hire|create)\s+(\w+)\s+(?:to|for)\s+(.+)",
    r"new\s+(\w+)\s+as\s+(.+)",
    r"(\w+)\s+is\s+(?:a\s+)?new\s+(.+)",
]

REMOVE_PATTERNS = [
    r"(?:remove|offboard|fire|delete|terminate)\s+(\w+)",
    r"(\w+)\s+(?:is\s+)?(?:leaving|left|terminated|fired)",
    r"revoke\s+(?:access\s+for\s+)?(\w+)",
]

CONFIRM_PATTERNS = [r"^yes$", r"^confirm$", r"^ok$", r"^sure$", r"^proceed$", r"^y$"]
CANCEL_PATTERNS = [r"^no$", r"^cancel$", r"^abort$", r"^stop$", r"^n$"]


def normalize_role(role_str: str) -> Optional[str]:
    normalized = role_str.strip().lower()
    return ROLE_ALIASES.get(normalized)


def parse_add_intent(command: str) -> Optional[Tuple[str, Optional[str]]]:
    for pattern in ADD_PATTERNS:
        match = re.search(pattern, command, re.IGNORECASE)
        if match:
            name = match.group(1).strip().capitalize()
            role_str = match.group(2).strip()
            role = normalize_role(role_str)
            return name, role
    return None


def parse_remove_intent(command: str) -> Optional[str]:
    for pattern in REMOVE_PATTERNS:
        match = re.search(pattern, command, re.IGNORECASE)
        if match:
            return match.group(1).strip().capitalize()
    return None


def is_confirmation(text: str) -> bool:
    text = text.strip().lower()
    return any(re.match(p, text) for p in CONFIRM_PATTERNS)


def is_cancellation(text: str) -> bool:
    text = text.strip().lower()
    return any(re.match(p, text) for p in CANCEL_PATTERNS)


def is_email(text: str) -> bool:
    return bool(re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", text.strip()))


def parse_intent(command: str) -> dict:
    cmd = command.strip().lower()

    add_result = parse_add_intent(command)
    if add_result:
        name, role = add_result
        return {"intent": "add", "name": name, "role": role}

    remove_result = parse_remove_intent(command)
    if remove_result:
        return {"intent": "remove", "name": remove_result}

    if is_confirmation(cmd):
        return {"intent": "confirm"}

    if is_cancellation(cmd):
        return {"intent": "cancel"}

    if is_email(cmd):
        return {"intent": "email", "email": cmd}

    if cmd in ["help", "?", "commands"]:
        return {"intent": "help"}

    if cmd in ["list", "show employees", "show all"]:
        return {"intent": "list"}

    return {"intent": "unknown"}
