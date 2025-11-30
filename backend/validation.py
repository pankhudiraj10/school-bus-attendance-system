import re
from fastapi import HTTPException

def validate_indian_phone(phone: str) -> bool:
    """Validate Indian phone number (10 digits, starting 6-9)"""
    if not phone:
        return True  # Optional field
    pattern = r'^[6-9]\d{9}$'
    return bool(re.match(pattern, phone))

def validate_phone_or_raise(phone: str):
    """Validate phone and raise exception if invalid"""
    if phone and not validate_indian_phone(phone):
        raise HTTPException(
            status_code=400, 
            detail="Invalid phone number. Must be 10 digits starting with 6-9"
        )