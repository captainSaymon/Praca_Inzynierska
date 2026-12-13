import hmac

from fastapi import Header, HTTPException
from config import AUTOMATION_KEY


def verification_key(automation_key: str | None = Header(default=None, convert_underscores=False)):
    if not AUTOMATION_KEY and not automation_key:
        raise HTTPException(status_code=404, detail="Brak klucza")

    check_key = hmac.compare_digest(automation_key, AUTOMATION_KEY)

    if not check_key:
        raise HTTPException(status_code=401, detail="Niepoprawny klucz")