import re
from typing import Optional, Dict, Any

def normalize_phone(phone_str: Optional[str]) -> Optional[str]:
    """
    Transforms messy phone strings into E.164 formatting (e.g., '+14155552671').
    If the format cannot be deduced, returns None instead of crashing.
    """
    if not phone_str:
        return None
    
    # Strip away common formatting characters: spaces, dashes, parentheses
    cleaned = re.sub(r'[\s\-\(\)]', '', str(phone_str))
    
    if not cleaned:
        return None

    # Handle standard US/Indian number inferences if country prefix is omitted
    # Check if it already looks like a valid E.164 string
    if cleaned.startswith('+'):
        return cleaned
    
    # Simple heuristic: if 10 digits, assume standard formatting (add default prefix or keep clean)
    if len(cleaned) == 10:
        # Defaulting to an arbitrary code or keeping it as a standard clean string
        return f"+1{cleaned}" # Adjust based on your preferred default market target
        
    return f"+{cleaned}"

def normalize_location(raw_location: Any) -> Optional[Dict[str, Any]]:
    """
    Normalizes location strings or maps into a consistent dict: {city, region, country}
    Ensures country defaults to an ISO-3166 alpha-2 code if identifiable.
    """
    if not raw_location:
        return None
        
    # If it's already a dictionary, extract cleanly
    if isinstance(raw_location, dict):
        return {
            "city": raw_location.get("city"),
            "region": raw_location.get("region"),
            "country": str(raw_location.get("country", "US")).upper()[:2]
        }
        
    # If it's a string like "San Francisco, CA, USA" or "New Delhi, India"
    if isinstance(raw_location, str):
        parts = [p.strip() for p in raw_location.split(',')]
        if len(parts) >= 3:
            return {"city": parts[0], "region": parts[1], "country": "US" if "USA" in parts[2].upper() else "IN"}
        elif len(parts) == 2:
            return {"city": parts[0], "region": None, "country": "IN" if "INDIA" in parts[1].upper() else "US"}
            
    return {"city": None, "region": None, "country": "US"}

def normalize_skill(skill_str: str) -> str:
    """Standardizes skill names to eliminate duplicates (e.g., 'Python3' or 'python' -> 'python')."""
    cleaned = skill_str.strip().lower()
    if cleaned in ['python3', 'python 3', 'py']:
        return 'python'
    if cleaned in ['js', 'javascript (es6)']:
        return 'javascript'
    return cleaned
