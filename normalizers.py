import re
from typing import Optional, Dict, Any

def normalize_phone(phone_str: Optional[str]) -> Optional[str]:
    if not phone_str:
        return None
    

    cleaned = re.sub(r'[\s\-\(\)]', '', str(phone_str))
    
    if not cleaned:
        return None

    if cleaned.startswith('+'):
        return cleaned
    

    if len(cleaned) == 10:

        return f"+1{cleaned}" 
        
    return f"+{cleaned}"

def normalize_location(raw_location: Any) -> Optional[Dict[str, Any]]:

    if not raw_location:
        return None
        

    if isinstance(raw_location, dict):
        return {
            "city": raw_location.get("city"),
            "region": raw_location.get("region"),
            "country": str(raw_location.get("country", "US")).upper()[:2]
        }
        

    if isinstance(raw_location, str):
        parts = [p.strip() for p in raw_location.split(',')]
        if len(parts) >= 3:
            return {"city": parts[0], "region": parts[1], "country": "US" if "USA" in parts[2].upper() else "IN"}
        elif len(parts) == 2:
            return {"city": parts[0], "region": None, "country": "IN" if "INDIA" in parts[1].upper() else "US"}
            
    return {"city": None, "region": None, "country": "US"}

def normalize_skill(skill_str: str) -> str:
    cleaned = skill_str.strip().lower()
    if cleaned in ['python3', 'python 3', 'py']:
        return 'python'
    if cleaned in ['js', 'javascript (es6)']:
        return 'javascript'
    return cleaned
